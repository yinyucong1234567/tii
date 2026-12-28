#!/usr/bin/env python3
"""Baseline + candidate dual-observer entry for O1/D1 freeze-prefix verification.

Runs both the frozen baseline observer (lidar_collector.collect -> blind_selection.json)
and the frozen candidate observer (candidate_observer.observe -> native occupy/depart/reject)
on the same collected prefix. Blind outputs are written and locked BEFORE any truth file
is read. A paired_blind_lock.json manifest records all four output hashes and the lock
event before scoring proceeds.

Usage:
  python3 score_pair_candidate.py <o1_run_dir> <d1_run_dir> <output_dir>

Each run dir must contain: manifest.json, result.json, frames.jsonl, model_states.jsonl
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

OBSERVER = Path(__file__).resolve().parent.parent / 'prereg_three_car_C_conditions_20261222' / 'v3_observer_fixed'
CANDIDATE = Path(__file__).resolve().parent.parent / 'v3_truth_attribution_fix_20261227T0745Z'
sys.path.insert(0, str(OBSERVER))
sys.path.insert(0, str(CANDIDATE))

import lidar_collector  # noqa: E402
import lidar_scorer_fixed as scorer  # noqa: E402
import candidate_observer as cand  # noqa: E402


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def save_json(path, data):
    with Path(path).open('x') as stream:
        json.dump(data, stream, indent=2, allow_nan=False)
        stream.write('\n')


def code_versions():
    """Record SHA-256 of all code involved in this batch."""
    return {
        'live_prefix.py': digest(Path(__file__).resolve().parent / 'live_prefix.py'),
        'v3_core.py': digest(OBSERVER.parent.parent / 'v3_tf_reset_fix_20261223' / 'lib' / 'v3_core.py'),
        'prereg_config.json': digest(OBSERVER / 'prereg_config.json'),
        'lidar_collector.py': digest(OBSERVER / 'lidar_collector.py'),
        'lidar_scorer_fixed.py': digest(OBSERVER / 'lidar_scorer_fixed.py'),
        'candidate_observer.py': digest(CANDIDATE / 'candidate_observer.py'),
        'score_pair_candidate.py': digest(Path(__file__).resolve()),
    }


def run_baseline(run_dir, mode, dest):
    """Run baseline observer on a collected prefix. Returns blind lock record."""
    manifest, result = read(run_dir / 'manifest.json'), read(run_dir / 'result.json')
    if manifest['mode'] != mode or result['status'] != 'prefix_collected':
        raise ValueError(f'{run_dir}: expected a collected {mode} prefix')
    for name in ('prereg_config.json', 'lidar_collector.py', 'lidar_scorer_fixed.py'):
        if manifest['sha256'][name] != digest(OBSERVER / name):
            raise ValueError(f'{name} differs from pre-motion hash')

    cutoff = result['cutoff']
    frames = run_dir / 'frames.jsonl'
    rows = [json.loads(line) for line in frames.read_text().splitlines()]
    if (not rows or len(rows) != result['prefix_frames']
            or rows[-1]['recv_seq'] != cutoff['seq']
            or rows[-1]['recv_monotonic'] != cutoff['recv_monotonic']
            or any(a['recv_seq'] + 1 != b['recv_seq'] or a['recv_monotonic'] > b['recv_monotonic']
                   for a, b in zip(rows, rows[1:]))
            or any(r['A_odom'] is None for r in rows)):
        raise ValueError(f'{run_dir}: raw frame or cutoff mismatch')

    dest.mkdir(parents=True, exist_ok=True)
    coll, selected, collection, blind = lidar_collector.collect(
        str(frames), str(dest), cutoff['seq'], cutoff['recv_monotonic'])

    ok, recorded, recomputed, file_bytes = scorer.verify_blind_hash(selected)
    if not ok:
        raise ValueError(f'{selected}: internal hash verification failed')

    # Save baseline native output (already in blind_selection.json from collect)
    baseline_out = {
        'output': blind['selection']['output'],
        'rejection_reason': blind['selection']['rejection_reason'],
        'raw_output': blind['selection']['raw_output'],
        'candidate_id': blind['selection']['candidate_id'],
        'trend': blind['selection']['trend'],
        'reasons': blind['selection']['reasons'],
        'n_frames_used': blind['selection']['n_frames_used'],
        'accepted_track': blind['selection']['candidate_id']
        if blind['selection']['output'] not in ('no_target', 'indistinguishable', None)
        else None,
    }
    save_json(dest / 'baseline_native.json', baseline_out)

    return dict(
        input_run_id=manifest['run_id'],
        frames_sha256=digest(frames),
        collection_sha256=digest(Path(coll)),
        blind_file_sha256=digest(Path(selected)),
        baseline_native_sha256=digest(dest / 'baseline_native.json'),
        cutoff_seq=cutoff['seq'],
        cutoff_mono=cutoff['recv_monotonic'],
        n_frames_before=cutoff.get('n_frames_before_cutoff'),
        n_frames_after=cutoff.get('n_frames_after_cutoff'),
    )


def run_candidate(run_dir, mode, dest, collection_path):
    """Run candidate observer on the baseline collection.json. Returns candidate lock record."""
    dest.mkdir(parents=True, exist_ok=True)
    res = cand.run_from_collection(str(collection_path))
    candidate_out = {
        'status': res['status'],
        'reason': res['reason'],
        'selected_track': res['selected_track'],
        'competing_tracks': res['competing_tracks'],
        'n_tracks': res['n_tracks'],
        'thresholds': res['thresholds'],
        'config_source': res.get('config_source'),
    }
    save_json(dest / 'candidate_native.json', candidate_out)
    return dict(
        candidate_native_sha256=digest(dest / 'candidate_native.json'),
        candidate_status=res['status'],
        candidate_selected_track=res['selected_track'],
        candidate_reason=res['reason'],
        candidate_competing_tracks=res['competing_tracks'],
    )


def build_truth(run_dir, dest, cutoff_mono):
    """Build truth.json from model_states.jsonl up to cutoff. Truth is read AFTER blind lock."""
    truth = []
    with (run_dir / 'model_states.jsonl').open() as stream:
        for line in stream:
            row = json.loads(line)
            stamp = row.get('latest_received_clock')
            if stamp is None or row['recv_monotonic'] > cutoff_mono:
                continue
            t = stamp['sec'] + stamp['nanosec'] / 1e9
            for model in row['models']:
                p = model['pose']['position']
                truth.append(dict(
                    t=t, entity=model['entity'], x=p['x'], y=p['y'],
                    recv_monotonic=row['recv_monotonic']))
    save_json(dest / 'truth.json', truth)
    return truth


def score_run(dest, mode):
    """Score baseline blind against truth. Candidate is scored separately against its own native output."""
    blind = dest / 'blind_selection.json'
    truth = dest / 'truth.json'
    coll = dest / 'collection.json'
    out = dest / 'score_result.json'
    res_path, result = scorer.score(str(blind), str(truth), str(dest), collection_path=str(coll))
    return result


def score_pair(o1, d1, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)

    # Register code versions BEFORE any observation
    versions = code_versions()
    save_json(output / 'code_versions.json', versions)

    # Phase 1: Run both observers on each condition (blind, no truth read yet)
    locks = {}
    for mode, run_dir in (('o1', Path(o1)), ('d1', Path(d1))):
        run_dest = output / mode
        # Baseline: produces collection.json + blind_selection.json
        base_lock = run_baseline(run_dir, mode, run_dest)
        # Candidate: runs on the baseline collection.json
        cand_lock = run_candidate(run_dir, mode, run_dest, run_dest / 'collection.json')
        locks[mode] = {**base_lock, **cand_lock}

    if locks['o1']['input_run_id'] == locks['d1']['input_run_id']:
        raise ValueError('identical source run IDs')

    # Phase 2: Write paired blind lock manifest (BEFORE truth is read)
    lock_event = {
        'locked_at': datetime.now(timezone.utc).isoformat(),
        'batch': str(output),
        'code_versions': versions,
        'o1': locks['o1'],
        'd1': locks['d1'],
    }
    save_json(output / 'paired_blind_lock.json', lock_event)

    # Phase 3: Now read truth and score
    for mode, run_dir in (('o1', Path(o1)), ('d1', Path(d1))):
        run_dest = output / mode
        cutoff_mono = locks[mode]['cutoff_mono']
        truth = build_truth(run_dir, run_dest, cutoff_mono)
        result = score_run(run_dest, mode)
        save_json(run_dest / 'score_result_with_candidate.json', result)

    return output, lock_event


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('o1', 'd1', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    out, lock = score_pair(args.o1, args.d1, args.output)
    print(f'Batch output: {out}')
    print(f'Paired blind lock written: {out / "paired_blind_lock.json"}')
    for mode in ('o1', 'd1'):
        l = lock[mode]
        print(f'  {mode}: run={l["input_run_id"][:8]}... baseline={l["baseline_native_sha256"][:12]}... '
              f'candidate={l["candidate_status"]}/track={l["candidate_selected_track"]}')

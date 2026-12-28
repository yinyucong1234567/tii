"""Recompute the four receiving-clock gate rows from the three original captures."""
import argparse
import csv
import json
import sys
from dataclasses import asdict
from math import isclose
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
DERIVED = HERE.parent
ENTRY = DERIVED / 'dual_innovation_offline_20261224T111300Z'
LONG = DERIVED / 'c_state_longwindow_20261225T0746Z'
HOLD = DERIVED / 'c_state_depart_holdout_20261225T0921Z'
CAL = DERIVED / 'c_state_calibration_20261224T123000Z'
DEV = CAL / 'runs/c_state_dev_20261224T1515Z'
OCC = LONG / 'runs/c_state_occupy_20261225T0746Z'
DEP = HOLD / 'runs' / HOLD.name
RAW = Path('raw_callbacks/realtime_callbacks.json')
MANIFEST = DERIVED / 'v3_four_cell_trial_package_20261224/four_cell_manifest.json'
sys.path[:0] = [str(ENTRY), str(LONG / 'continuous_event_audit')]
from audit import digest, evaluate, read
from c_state import Calibration, Rules, analyse
from replay import replay_condition


def require(condition, message):
    if not condition:
        raise ValueError(message)


def c_streams(raw):
    return ([p for p in raw['model_states'] if p['C_entity'] == 'tb3_1' and p['C_pose']],
            [o for o in raw['odom'] if o['entity'] == 'tb3_1'])


def receive_data(poses, odom, origin, lo, hi):
    return {'model_states': [dict(p, source_sim_t=p['recv_monotonic'] - origin)
                             for p in poses if lo <= p['recv_monotonic'] <= hi],
            'odom': [dict(o, source_stamp_float=o['recv_monotonic'] - origin)
                     for o in odom if lo <= o['recv_monotonic'] <= hi]}


def development_record(rules):
    poses, odom = c_streams(read(DEV / RAW))
    events = {e['phase']: e for e in read(DEV / 'collection_meta.json')['events']}
    # Use the time base and named development windows of analyze_dev.py.
    origin = poses[0]['recv_monotonic']
    parts = {}
    for phase in ('seg1_still_done', 'seg2_south_done'):
        lo, hi = events[phase]['start_t'], events[phase]['end_t']
        data = receive_data(poses, odom, origin, origin + lo, origin + hi)
        parts[phase] = analyse(data, lo, hi, rules)
    still, south = parts['seg1_still_done'], parts['seg2_south_done']
    require((still['pose_label'], still['odom_validation']) == ('translation_still', 'pass')
            and isclose(still['cover_s'], 34.928, abs_tol=.001), 'Development still segment changed')
    require(south['pose_label'] == 'unclassified' and 'short_pose_coverage' in south['pose_reasons']
            and isclose(south['cover_s'], 9.954, abs_tol=.001), 'Development south segment changed')
    return Calibration(DEV.name, False, rules, still, south)


def gate_replay(work, requested, data, window, rules, calibration, preflight, capture_id):
    # The entry already profiles actual LiveRuntime.run_branch calls. A separate
    # return hook records whether each gate ran and the value it actually returned.
    returns = {}
    def trace(frame, event, value):
        code = frame.f_code
        if code.co_filename == replay_condition.__code__.co_filename and code.co_name in ('run_gate1', 'run_gate2'):
            if event == 'return':
                returns.setdefault(code.co_name, []).append(value)
            return trace
        return None
    previous = sys.gettrace()
    sys.settrace(trace)
    try:
        result = replay_condition(work, requested, data, window, rules, calibration,
                                  preflight, 'unknown', 'unknown', fixture=False, capture_id=capture_id)
    finally:
        sys.settrace(previous)
    require([r['status'] for r in returns.get('run_gate1', [])] == ['fail'] and
            [r['status'] for r in returns.get('run_gate2', [])] == ['unknown'], 'Unexpected gate trace')
    return result, returns


def build(out, work):
    rules_path = LONG / 'evidence/pre_collection_rules.json'
    pre = read(rules_path)
    rules = Rules(**pre['rules'], lateral_tol_m=pre['lateral_tol_candidate'])
    calibration = development_record(rules)
    cells = read(MANIFEST)['cells']
    inputs = [MANIFEST, rules_path, DEV / RAW, DEV / 'collection_meta.json',
              ENTRY/'c_state.py', ENTRY/'replay.py', LONG/'continuous_event_audit/audit.py',
              DERIVED/'paired_frozen_three_template_20261221_192000/gated_paired_runner.py']
    rows, cases = [], {}
    for requested, run, batch in [('occupy', OCC, LONG), ('depart', DEP, HOLD)]:
        raw = read(run / RAW)
        poses, odom = c_streams(raw)
        meta = read(run / 'collection_meta.json')
        pf_path = batch / 'preflight/preflight_report.json'
        pf = read(pf_path)
        inputs.extend([run / RAW, run / 'collection_meta.json', pf_path])
        if requested == 'occupy':
            lo = origin = poses[0]['recv_monotonic']
            hi = poses[-1]['recv_monotonic']
            description = 'first_C_pose_to_last_C_pose'
        else:
            events = {e['phase']: e for e in meta['events']}
            origin = events['cross_plus2']['t_abs'] - events['cross_plus2']['t']
            lo, hi = (origin + t for t in meta['preregistered_windows']['full_condition_prefix'])
            description = 'settle_end_to_stop_deadline'
        # Pass a C-only preflight result only when it predates this capture and
        # the applicable report explicitly records a pass. It supplies no A-freeze evidence.
        pf_before = pf['t0_recv_monotonic'] + pf.get('dur_s', pf.get('duration_s', 0)) <= poses[0]['recv_monotonic']
        pf_status = 'pass' if pf_before and pf.get('preflight_pass') is True else 'unknown'
        data = receive_data(poses, odom, origin, lo, hi)
        window = [lo-origin, hi-origin]
        result, gates = gate_replay(work / requested, requested, data, window, rules,
                                    calibration, pf_status, run.name)
        checks = result['gates']
        calls = result['executor_calls']
        require(result['observed'] == requested and checks['observed_at_y2'] == 'pass',
                f'{requested} receive-axis condition mismatch')
        require(checks['independent_calibration'] == 'unverified_calibration_values', 'Calibration status changed')
        require(checks['frozen_ab_start'] == checks['prefix_repeatability'] == checks['contact_instrument'] == 'unknown',
                'Unexpected four-cell evidence')
        require(result['dispatch']['status'] == 'skipped' and result['dispatch']['branch_call_count'] == len(calls) == 0,
                'Unexpected branch call')
        axes = evaluate(lo, hi, origin, poses, odom, raw['clock'], rules)
        require(axes['receive'] == result['condition_evidence'], 'Window disagrees with event audit')
        # Keep the true capture identity separately from the archived adapter's
        # historical default source label for all non-fixture inputs.
        case = dict(capture_id=run.name, raw_input=str((run/RAW).relative_to(DERIVED)),
                    window=description, receive_bounds_absolute=[lo, hi], receive_origin=origin,
                    capture_preflight=pf_status, report_precedes_capture=pf_before,
                    gate_returns=gates, dispatch=result['dispatch'], executor_calls=calls,
                    formal_samples_added=result['formal_samples_added'], axes=axes,
                    archived_adapter_source_label=result['source'])
        if requested == 'depart':
            left = axes['source_clock_bounds_s'][0]
            first = next(o for o in odom if o['recv_monotonic'] >= lo)
            gap = first['source_stamp_float'] - left
            sim = axes['sim_first_per_stamp']
            require(isclose(gap, .120, abs_tol=1e-8) and sim['observed_condition'] == 'unknown'
                    and 'window_edge_gap' in sim['odom_reasons'], 'Sim-axis left edge changed')
            case['sim_left_odom_gap_s'] = gap
        cases[requested] = case
        for cell in cells:
            if cell['c_condition'] == requested:
                rows.append(dict(cell_id=cell['id'], capture_id=run.name, axis='receive_monotonic',
                                 observed_condition=result['observed'], observed_at_y2=checks['observed_at_y2'],
                                 independent_calibration=checks['independent_calibration'], preflight=pf_status,
                                 prefix_repeatability=checks['prefix_repeatability'], frozen_ab_start=checks['frozen_ab_start'],
                                 contact_instrument=checks['contact_instrument'], gate1=gates['run_gate1'][0]['status'],
                                 gate2_reached=bool(gates['run_gate2']), gate2=gates['run_gate2'][0]['status'],
                                 dispatch=result['dispatch']['status'],
                                 executor_calls=sum(c['template'] == cell['template'] for c in calls)))
    expected_ids = {f'{c}/{t}' for c in ('occupy','depart') for t in ('proceed','slow_yield')}
    require(len(rows) == 4 and {r['cell_id'] for r in rows} == expected_ids, 'Expected four unique manifest cells')
    require(len({digest(run / RAW) for run in (OCC, DEP)}) == 2, 'The condition captures must be distinct')
    report = dict(calibration=asdict(calibration), cases=cases, matrix=rows,
                  inputs_sha256={str(p.relative_to(DERIVED)): digest(p) for p in inputs},
                  offline_executor_calls=sum(len(c['executor_calls']) for c in cases.values()),
                  formal_samples_added=sum(c['formal_samples_added'] for c in cases.values()))
    with (out/'gate_matrix.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (out/'machine_results.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='write results to a new directory instead of comparing the archive')
    args = parser.parse_args()
    with TemporaryDirectory() as temp:
        scratch = Path(temp)
        build(scratch, scratch/'runner')
        names = ('gate_matrix.csv', 'machine_results.json')
        if args.output:
            args.output.mkdir(parents=True, exist_ok=False)
            for name in names:
                (args.output/name).write_bytes((scratch/name).read_bytes())
        else:
            for name in names:
                require((HERE/'results'/name).read_bytes() == (scratch/name).read_bytes(), f'Archive differs: {name}')
        print((scratch/'gate_matrix.csv').read_text(), end='')
        print('PASS')


if __name__ == '__main__':
    main()

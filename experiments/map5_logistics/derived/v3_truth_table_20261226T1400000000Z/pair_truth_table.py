#!/usr/bin/env python3
"""Build the 12-row truth table (4 cells x 3 pairs) from the v3 single-pause archive.

Reconstruction: branch_entered.json (start_sim_ns, entered_monotonic_ns) +
result.json (end_sim_ns) + bumper_events.jsonl (non-empty collision_pairs),
dual-filtered by receive_monotonic_ns >= entered_monotonic_ns AND
sim_time_ns in (start_sim_ns, end_sim_ns].

Geometric coverage: circular, centre distance <= 0.22 m, from steps.jsonl
before/after world-frame step-boundary readbacks (NOT odom). First step where
min(before, after) <= 0.22; geom_cover_s is the step-end time when first observed.

Bumper: first non-empty collision_pairs per pair; bumper_step is the 0-indexed
control step containing sim_time_ns. cutoff_s = end_sim_ns - start_sim_ns.
"""
import csv
import glob
import json
import math
import os
from pathlib import Path

RADIUS = 0.22
AGENT_MODEL = {"A": "tb3_0", "B": "tb3_2", "C": "tb3_1"}
MODEL_AGENT = {v: k for k, v in AGENT_MODEL.items()}
BASE = Path("experiments/map5_logistics/derived/v3_per_cell_single_pause_20261226T130718757639498Z/attempts")
CELLS = ["occupy_proceed", "occupy_slow_yield", "depart_proceed", "depart_slow_yield"]
PAIRS = [("A", "B", "A/B"), ("A", "C", "A/C"), ("B", "C", "B/C")]


def d(pos, a, b):
    return math.hypot(pos[a]["x"] - pos[b]["x"], pos[a]["y"] - pos[b]["y"])


def build():
    rows = []
    ab_close = {}
    for cell in CELLS:
        be = BASE / cell / "bumper_events.jsonl"
        stepdir = BASE / cell
        sf = glob.glob(str(stepdir / "*" / "*" / "steps.jsonl"))[0]
        bf = glob.glob(str(stepdir / "*" / "*" / "branch_entered.json"))[0]
        rf = glob.glob(str(stepdir / "*" / "*" / "result.json"))[0]
        be_entry = json.load(open(bf))
        result = json.load(open(rf))
        entered = be_entry["entered_monotonic_ns"]
        start_ns = be_entry["start_sim_ns"]
        end_ns = result["end_sim_ns"]
        duration = (end_ns - start_ns) / 1e9

        bumper_first = {}
        with open(be) as f:
            for line in f:
                e = json.loads(line)
                if e.get("receive_monotonic_ns", 0) < entered:
                    continue
                st = e.get("sim_time_ns", 0)
                if not (start_ns < st <= end_ns):
                    continue
                for cp in e.get("collision_pairs", []):
                    if isinstance(cp[0], list):
                        cp = cp[0]
                    m1, m2 = cp[0].split("::")[0], cp[1].split("::")[0]
                    pair = tuple(sorted([MODEL_AGENT[m1], MODEL_AGENT[m2]]))
                    if pair not in bumper_first:
                        rel_s = (st - start_ns) / 1e9
                        si = int((st - start_ns - 1) // 100_000_000)
                        bumper_first[pair] = (rel_s, si, st)

        steps = [json.loads(l) for l in open(sf)]
        geom_first = {}
        for si, step in enumerate(steps):
            rel0 = (step["sim_start_ns"] - start_ns) / 1e9
            rel1 = (step["sim_end_ns"] - start_ns) / 1e9
            for a1, a2, _ in PAIRS:
                db, da = d(step["before"], a1, a2), d(step["after"], a1, a2)
                if min(db, da) <= RADIUS and (a1, a2) not in geom_first:
                    geom_first[(a1, a2)] = (si, rel1 if da <= RADIUS else rel0, db, da, rel0, rel1)

        if cell == "occupy_slow_yield":
            for si, step in enumerate(steps):
                da = d(step["after"], "A", "B")
                if da <= RADIUS:
                    ab_close[si] = (da, (step["sim_end_ns"] - start_ns) / 1e9)

        for a1, a2, label in PAIRS:
            g = geom_first.get((a1, a2))
            b = bumper_first.get((a1, a2))
            rows.append({
                "cell": cell, "pair": label,
                "models": f"{AGENT_MODEL[a1]}-{AGENT_MODEL[a2]}",
                "duration_s": round(duration, 3), "n_steps": len(steps),
                "geom_cover_step": g[0] if g else None,
                "geom_cover_s": round(g[1], 3) if g else None,
                "geom_before_m": round(g[2], 5) if g else None,
                "geom_after_m": round(g[3], 5) if g else None,
                "geom_window_s": f"[{g[4]:.3f},{g[5]:.3f}]" if g else None,
                "bumper_first_s": round(b[0], 3) if b else None,
                "bumper_step": b[1] if b else None,
                "bumper_abs_ns": b[2] if b else None,
                "cutoff_s": round(duration, 3),
                "has_bumper": b is not None,
            })
    return rows, ab_close


def main():
    outdir = Path("experiments/map5_logistics/derived/v3_truth_table_20261226T1400000000Z")
    outdir.mkdir(parents=True, exist_ok=True)
    rows, ab_close = build()
    with open(outdir / "pair_truth_table.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {outdir/'pair_truth_table.csv'} ({len(rows)} rows)")
    for r in rows:
        print(f"  {r['cell']:20s} {r['pair']:4s} geom_step={r['geom_cover_step']} "
              f"geom_s={r['geom_cover_s']} bumper_s={r['bumper_first_s']} "
              f"bumper_step={r['bumper_step']} cutoff={r['cutoff_s']} has_bumper={r['has_bumper']}")
    if ab_close:
        print(f"\noccupy/slow_yield A-B step-ends <= 0.22m: {len(ab_close)}")
        for si, (da, rs) in sorted(ab_close.items()):
            print(f"  step {si}: after={da:.5f}m rel_s={rs:.3f}s")
        mn = min(ab_close.items(), key=lambda x: x[1][0])
        print(f"  min={mn[1][0]:.5f}m at {mn[1][1]:.3f}s (step {mn[0]})")


if __name__ == "__main__":
    main()

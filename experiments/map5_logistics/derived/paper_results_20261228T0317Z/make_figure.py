#!/usr/bin/env python3
"""Generate the two-panel figure for TII major revision results."""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

OUT = Path('/home/yyc/TII-RADIUS/experiments/map5_logistics/derived/paper_results_20261228T0317Z')
SCORED = Path('/home/yyc/TII-RADIUS/experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/observation_candidate_blind_lock_20261227T1219Z/scored')

fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))

# ---------------- Left panel: occupy/slow_yield coverage vs contact ----------------
ax = axes[0]
steps = np.array([25, 26, 27, 28, 29])
rel_s = np.array([2.5, 2.6, 2.7, 2.8, 2.9]) + 0.1  # step-end times
after_m = np.array([0.21809, 0.21378, 0.21226, 0.21360, 0.21772])
ax.plot(rel_s, after_m, 'o-', color='tab:blue', label='Step-end centre distance (freeze-time circular query)')
ax.axhline(0.22, color='gray', linestyle='--', label='0.22 m coverage threshold')
ax.axvspan(2.6, 15.6, color='tab:red', alpha=0.08, label='No bumper for A-B through 15.6 s')
ax.axvline(2.6, color='tab:red', linestyle=':', label='First predicted cover 2.6 s')
ax.scatter([2.8], [0.21226], color='tab:red', zorder=5, label='Min gap 0.21226 m at 2.8 s')
ax.set_xlabel('Simulation time (s)')
ax.set_ylabel('Centre distance (m)')
ax.set_title('(a) occupy/slow_yield: geometry covers, no bumper')
ax.legend(fontsize=7, loc='lower left')
ax.set_ylim(0.18, 0.26)
ax.grid(alpha=0.3)

# ---------------- Right panel: prospective O1/D1 trajectories ----------------
ax = axes[1]

def load(p):
    return json.loads(Path(p).read_text())

def truth_series(truth, entity):
    return sorted([r for r in truth if r['entity'] == entity], key=lambda r: r['t'])

# O1: track 11 (C static) and C truth
o1_coll = load(SCORED / 'o1/collection.json')
o1_truth = load(SCORED / 'o1/truth.json')
t11 = [t for t in o1_coll['tracks'] if t['id'] == 11][0]
o1_c = truth_series(o1_truth, 'C')
ax.plot([s[0] for s in t11['samples']], [s[2] for s in t11['samples']],
        's-', color='tab:blue', label='O1 track 11 (candidate occupy)')
ax.plot([r['t'] for r in o1_c], [r['y'] for r in o1_c],
        '--', color='tab:blue', alpha=0.5, label='O1 C truth')

# D1: track 9 (C departing) and C truth, plus A first track
d1_coll = load(SCORED / 'd1/collection.json')
d1_truth = load(SCORED / 'd1/truth.json')
t9 = [t for t in d1_coll['tracks'] if t['id'] == 9][0]
t2 = [t for t in d1_coll['tracks'] if t['id'] == 2][0]
d1_c = truth_series(d1_truth, 'C')
ax.plot([s[0] for s in t9['samples']], [s[2] for s in t9['samples']],
        '^-', color='tab:orange', label='D1 track 9 (candidate depart)')
ax.plot([r['t'] for r in d1_c], [r['y'] for r in d1_c],
        '--', color='tab:orange', alpha=0.5, label='D1 C truth')
ax.plot([s[0] for s in t2['samples']], [s[2] for s in t2['samples']],
        'v-', color='tab:green', label='D1 track 2 (A first anonymous)')

# Mark C truth start vs A first track in D1
c_start = d1_c[0]
a_first = t2['samples'][0]
ax.scatter([c_start['t']], [c_start['y']], marker='*', color='tab:orange', s=120, zorder=6,
           label='C truth start (0, 3.5) at 368.8 s')
ax.scatter([a_first[0]], [a_first[2]], marker='^', color='tab:green', s=60, zorder=6,
           label='A first anonymous track at 372.5 s')

ax.axvline(378.115, color='gray', linestyle=':', alpha=0.7, label='C first track at 378.1 s')
ax.set_xlabel('Simulation time (s)')
ax.set_ylabel('y position (m)')
ax.set_title('(b) Prospective blind lock: O1/D1 freeze-time tracks')
ax.legend(fontsize=6, loc='upper right')
ax.grid(alpha=0.3)

fig.suptitle('TII Major Revision — Innovation A coverage vs contact, and Innovation B prospective tracks', fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.95])
fig.savefig(OUT / 'figure_results.png', dpi=150)
fig.savefig(OUT / 'figure_results.pdf')
print(f'Figure saved to {OUT / "figure_results.png"}')

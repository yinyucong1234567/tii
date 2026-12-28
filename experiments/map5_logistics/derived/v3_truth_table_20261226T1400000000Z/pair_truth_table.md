# 12-Row Truth Table: 4 Cells × 3 Robot Pairs

**Source**: `v3_per_cell_single_pause_20261226T130718757639498Z/attempts/`

**Reconstruction**: `branch_entered.json` (start_sim_ns, entered_monotonic_ns) + `result.json` (end_sim_ns) + `bumper_events.jsonl` (non-empty `collision_pairs`, dual-filtered by `receive_monotonic_ns >= entered_monotonic_ns` AND `sim_time_ns ∈ (start_sim_ns, end_sim_ns]`).

**Geometric coverage**: circular, centre distance ≤ 0.22 m, from `steps.jsonl` `before`/`after` world-frame step-boundary readbacks (NOT odom; no independent odom source stamp). First step where `min(before,after) ≤ 0.22`; `geom_cover_s` is the step-end time when the crossing is first observed.

**Bumper**: first non-empty `collision_pairs` per pair; `bumper_step` is the 0-indexed control step containing `sim_time_ns`.

**Cutoff**: end of observation window (`end_sim_ns - start_sim_ns`). Bumper safety stop or route completion.

| cell | pair | models | duration_s | n_steps | geom_cover_step | geom_cover_s | geom_before_m | geom_after_m | geom_window_s | bumper_first_s | bumper_step | bumper_abs_ns | cutoff_s | has_bumper |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| occupy_proceed | A/B | tb3_0-tb3_2 | 1.9 | 19 | 16 | 1.7 | 0.23584 | 0.20475 | [1.600,1.700] | 1.886 | 18 | 30799000000 | 1.9 | True |
| occupy_proceed | A/C | tb3_0-tb3_1 | 1.9 | 19 | None | None | None | None | None | None | None | None | 1.9 | False |
| occupy_proceed | B/C | tb3_2-tb3_1 | 1.9 | 19 | None | None | None | None | None | None | None | None | 1.9 | False |
| occupy_slow_yield | A/B | tb3_0-tb3_2 | 15.6 | 156 | 25 | 2.6 | 0.22501 | 0.21809 | [2.500,2.600] | None | None | None | 15.6 | False |
| occupy_slow_yield | A/C | tb3_0-tb3_1 | 15.6 | 156 | None | None | None | None | None | None | None | None | 15.6 | False |
| occupy_slow_yield | B/C | tb3_2-tb3_1 | 15.6 | 156 | None | None | None | None | None | None | None | None | 15.6 | False |
| depart_proceed | A/B | tb3_0-tb3_2 | 2.0 | 20 | 16 | 1.7 | 0.24452 | 0.21342 | [1.600,1.700] | 1.926 | 19 | 30836000000 | 2.0 | True |
| depart_proceed | A/C | tb3_0-tb3_1 | 2.0 | 20 | 18 | 1.9 | 0.25861 | 0.21667 | [1.800,1.900] | None | None | None | 2.0 | False |
| depart_proceed | B/C | tb3_2-tb3_1 | 2.0 | 20 | 16 | 1.7 | 0.24935 | 0.21825 | [1.600,1.700] | 1.946 | 19 | 30856000000 | 2.0 | True |
| depart_slow_yield | A/B | tb3_0-tb3_2 | 2.0 | 20 | None | None | None | None | None | None | None | None | 2.0 | False |
| depart_slow_yield | A/C | tb3_0-tb3_1 | 2.0 | 20 | None | None | None | None | None | None | None | None | 2.0 | False |
| depart_slow_yield | B/C | tb3_2-tb3_1 | 2.0 | 20 | 17 | 1.8 | 0.22108 | 0.18998 | [1.700,1.800] | 1.939 | 19 | 30548000000 | 2.0 | True |

## occupy/slow_yield A-B: 5 step-ends ≤ 0.22 m (no bumper)

| step | after_m | rel_s |
|---|---|---|
| 25 | 0.21809 | 2.600 |
| 26 | 0.21378 | 2.700 |
| 27 | 0.21226 | 2.800 |
| 28 | 0.21360 | 2.900 |
| 29 | 0.21772 | 3.000 |

Minimum step-end distance: 0.21226 m at 2.800 s (step 27).
No non-empty bumper events for A-B in this cell. Circular coverage and bumper observation diverge.

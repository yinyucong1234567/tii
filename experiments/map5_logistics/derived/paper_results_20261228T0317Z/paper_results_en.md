# TII Major Revision — Results (Innovation A and B)

All results in this section are offline; no re-collection, re-tuning, or re-run of the
four-cell simulation was performed. Archive paths and hashes are listed in
`claim_evidence.csv`. The formal field four-cell remains blocked; only the offline
per-cell single-pause archive is used for Innovation A. The prospective blind-lock
batch is used only for Innovation B.

---

## 1. Innovation A — Freeze-time candidate spatiotemporal coverage query

### 1.1 Formal four-cell table

Source: `v3_per_cell_single_pause_20261226T130718757639498Z/` (formal field four-cell
blocked; offline per-cell archive). Reconstruction: `branch_entered.json` +
`result.json` + `bumper_events.jsonl`; geometric coverage from `steps.jsonl`
circular centre distance ≤ 0.22 m at step boundaries (not odom).

| Cell | Condition | Template | Freeze-time query input | First predicted cover (pair, time) | Measured bumper (pair, time) | Actual termination |
|---|---|---|---|---|---|---|
| occupy/proceed | occupy | proceed | C pose + odom prefix (observed_at_y2 pass) | A/B 1.7 s (no bumper) | A/B 1.886 s (step 18) | target-pair bumper safety stop |
| occupy/slow_yield | occupy | slow_yield | C pose + odom prefix (observed_at_y2 pass) | A/B 2.6 s (no bumper) | none (to 15.6 s) | branch limit reached |
| depart/proceed | depart | proceed | C pose + odom prefix (preflight pass) | A/B 1.7 s, B/C 1.7 s (no bumper) | A/B 1.926 s, B/C 1.946 s (step 19) | target-pair bumper safety stop |
| depart/slow_yield | depart | slow_yield | C pose + odom prefix (preflight pass) | B/C 1.8 s (no bumper) | B/C 1.939 s (step 19) | target-pair bumper safety stop |

Distinction: the "first predicted cover" is the **freeze-time** circular-coverage
query from `steps.jsonl` (geometry only). The "measured bumper" is the **post-hoc
trajectory reconstruction** from `bumper_events.jsonl` (physical contact). These are
different evidence types and must not be conflated.

### 1.2 Example 1 — `occupy/slow_yield`

At 2.6 s the A–B circular coverage first appears (step 25, centre distance 0.21809 m;
step-end values: 0.21809, 0.21378, 0.21226, 0.21360, 0.21772 m for steps 25–29).
The minimum computed component gap over the five sampled step-ends is **0.21226 m**
at 2.800 s (step 27). Sampling range: steps 25–29 (2.5–3.0 s), i.e. the first five
sampled step-ends after coverage onset. The run continued to 15.6 s with **no
bumper** for A–B; `target_pairs` is empty and `termination_reason` is
`branch_limit_reached`.

Correction: the earlier collision geometry is superseded. The freeze-time circular
query (centre distance ≤ 0.22 m) and the bumper (physical contact) diverge here:
geometry covers at 2.6 s, but no physical contact occurs in 15.6 s.

### 1.3 Example 2 — `depart/proceed`

Within the same 2.0 s window the freeze-time query reports A–B first cover at
1.926 s and B–C first cover at 1.946 s; both pairs are retained. The original
**dual-car query** could only cover pairs involving two cars (A–B and B–C), not the
A–C pair; A–C geometry appears at 1.9 s with no bumper. If parking yielding
(`slow_yield`) is only executed in a separate three-template batch, it must be listed
as a separate batch and denominator, not folded into this two-template row.

---

## 2. Innovation B — Freeze-time local C observation

### 2.1 Three-row registration

| Row | Batch / run | Candidate execution | Result |
|---|---|---|---|
| Development set | `c_state_dev_*` runs | Not applicable (dev calibration) | Development evidence only |
| Frozen version post-hoc replay | `observation_holdout_20261227T1040Z/` O1 `bf9d77af-7a06-439a-86d9-c6c7ec41f895`, D1 `802ee734-434c-4772-8556-008b973ce1cc` | Post-hoc replay on frozen `candidate_observer.py` (not original live execution) | O1 occupy/track 10 (24/24), D1 depart/track 9 (29/29) |
| Prospective blind lock | `observation_candidate_blind_lock_20261227T1219Z/` O1 `be09f26b-ebfb-4e59-a2a5-fb6ad4f7ee76`, D1 `f29e2e4f-010a-40bc-8f71-82b9948c9fab` | Original live execution before truth read; paired blind lock before scoring | O1 occupy/track 11, D1 depart/track 9 |

The main result in the text cites only the prospective blind-lock pair.

### 2.2 Prospective blind-lock pair (main result)

Candidate code SHA-256: `dd5d71c278d0b34aaab420a0661dac63ef23397990e0f92369659a7ef41b825c`
(matches pre-collection manifest). Paired blind lock written before truth read;
offline recalc exit code 0 with all outputs identical.

| Condition | Candidate output | Accepted track | Frames | B within 0.80 m | C within 0.80 m | Mean dist to C | Longest C hit | Status | Truth |
|---|---|---|---|---|---|---|---|---|---|
| O1 | occupy | track 11 | 24 | 0/24 (mean 2.2146 m) | 24/24 (mean 0.0320 m) | 0.0320 m | 24 | occupy | C static at y≈2.0 |
| D1 | depart | track 9 | 30 | 3/30 (mean 1.5384 m) | 30/30 (mean 0.0319 m) | 0.0319 m | 30 | depart | C moving south y 3.5→0.464 |

Baseline both rows: `indistinguishable` / `active_rejection`, accepted track null.

#### D1 motion start vs A first anonymous track (explicit separation)

- **C truth motion start**: (0, 3.5) at t=368.8 s (first C truth sample).
- **C first anonymous track**: track 9 first sample (0.006, 1.714) at t=378.115 s.
- **A first anonymous track**: track 2 first sample (−0.329, −2.806) at t=372.515 s.
- **C last anonymous track**: track 9 last sample (0.002, 0.437) at t=383.915 s.

A did not see C at y=3.5 from the start; C's truth start at y=3.5 is not an
observation start. The first C track forms at y≈1.7 at 378.1 s, after A has moved
north past y≈−2.8.

Unknown / no archive basis: none required for the above; the only `unknown` fields in
the four-cell table are `preflight` (occupy) and `calibration` (both conditions),
which are documented in `c_state_four_cell_gate_corrected_20261225T102635Z/README.md`.

---

## 3. Verification boundary between Innovation A and B

- **What the formal four-cell execution entry actually consumed**: condition input
  (`observed_condition`), C pose/odom prefix, and preflight. It did **not** consume
  prospective candidate-observer output. The branch execution function was called
  0 times in the corrected offline replay (`executor_calls=0`).
- **Did the prospective candidate observer output ever reach the controller and
  trigger template selection?** No evidence in archive. The candidate observer is an
  offline scoring/selection tool; no controller read it and no template selection
  was triggered.
- **Innovation A answer**: freeze-time coverage can be computed (circular centre
  distance from step-boundary readbacks).
- **Innovation B answer**: A can attribute C and judge status in this pair of runs
  (2 correct attributions, 2 correct status judgments after correct attribution).
- **Closed-loop local-observation-driven template selection**: no direct evidence in
  archive. Marked as the claim lacking direct evidence.

Formal preference-label original decisions are preserved in
`c_state_four_cell_gate_corrected_20261225T102635Z/results/gate_matrix.csv`
(Gate1 fail for all four; Gate2 unknown; dispatch skipped; executor_calls 0).

**Headline**: 1 pair of runs, 2 correct attributions, 2 correct status judgments
after correct attribution, baseline 2 rejections. Dev replay listed separately.

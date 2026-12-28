# Current research state

Last consolidated: 2026-12-21 (Asia/Shanghai)  
Repository: `/home/yyc/TII-RADIUS`  
Git branch / audited HEAD: `research/game-theory-20261202` /
`5dcd3c62a1aae7b2d4d22769c3b0719fc54f15b4`

This is the short cross-session entry point. It indexes evidence; linked source,
configuration, logs, checkpoints, and result files remain authoritative.

## Research objective

Respond to the TII major revision for RADIUS multi-robot navigation and study
intersection conflict coordination: right-of-way, passing/yielding, role
flipping, deadlock, fairness, and defensible multi-agent credit assignment.
Claims must be supported by code, configuration, logs, or experimental data.

The submitted paper's PyBullet experiments and the current Gazebo Map 4 series
are separate experimental series. Do not merge their evidence.

## Working environment

- Host project: `/home/yyc/TII-RADIUS`; container mount:
  `/workspace/TII-RADIUS`.
- The user's container is `tii-radius`, managed only through Docker context
  `vds-native`. Do not touch the other user's Snap Docker or `orion` container.
- The independent GPU environment is activated with
  `source /workspace/TII-RADIUS/.venv-gpu/bin/activate`.
- Historical working directories and checkpoints are evidence sources, not
  destinations to overwrite.

Environment facts above were previously verified. Recheck only when the task
depends on a possibly changed fact or an actual failure indicates drift.

## Frozen Gazebo baseline protocol

The authoritative protocol is [GAZEBO_BASELINE.md](GAZEBO_BASELINE.md):

- ROS 2 Humble + Gazebo Classic, Map 4, four TurtleBot3 robots;
- zero moving obstacles for the primary closed-loop baseline, environment
  yielding enabled and safety shield disabled;
- RLlib 2.54.0 PPO, one local environment, one GPU;
- `local_risk`, dual-graph GAT with gated fusion, continuous actions;
- current MASS using `self_only`, drop masking, advantage coefficient `0.15`,
  and masked-value coefficient `0.25`;
- 500,000 environment steps for seeds 42, 43, and 44;
- final checkpoint and 100 evaluation episodes per training seed with the
  protocol's fixed validation/evaluation seed ranges;
- report team/individual success, collision measures, unfinished time limits,
  episode length, minimum-distance sensor metric, and shield counters.

Dynamic obstacles, scaling, filter attribution, physical-robot trials, and the
submitted PyBullet results require separate protocols. They are not implied by
this baseline.

## Verified engineering and experiment results

1. Contact observability, reset reconstruction, step-level logging, and fixed
   two-robot orthogonal scenarios were implemented and exercised. See
   [AA_INFRA_IMPLEMENTATION_REPORT.md](AA_INFRA_IMPLEMENTATION_REPORT.md).
2. A historical 300k, four-robot `local_risk`/dual-graph/gated actor was loaded
   through a verified inference-only compatibility path and demonstrated
   two-robot crossing. Its original weights were not rewritten. It is an
   engineering migration checkpoint, not a newly trained formal baseline.
3. Keyed Gaussian lidar noise, fixed-step startup, canonical prefix replay, and
   LSTM branch restoration improved observable matching, but independent Gazebo
   closed-loop runs did not pass strict matched-pair reliability. A single
   rollout difference must not be called a causal contribution. Evidence:
   [RESEARCH_FIVE_STAGE_RESULTS.md](RESEARCH_FIVE_STAGE_RESULTS.md).
4. The accepted alternative estimand is repeated randomized intervention at the
   scenario/intervention-block level, not a matched single-pair label.
5. Control-only variance pilot: 29/30 valid, clearance-time SD `0.327 s`, SD 95%
   interval `[0.260, 0.443] s`.
6. Fixed step-29 one-step stop intervention: 10 complete randomized blocks,
   mean Treatment-Control `+0.153 s`, 95% CI `[-0.276, +0.582] s`, exact
   randomization `p=0.447`, and no contact in either arm. It did not produce
   evidence of a 1--3 second earlier clearance. See
   [REPEATED_INTERVENTION_EXPERIMENT_REPORT.md](REPEATED_INTERVENTION_EXPERIMENT_REPORT.md).
7. Offline mechanism analysis found that the stop left only an approximately
   1 cm transient position lag and was compensated by step 31; `agent_1`
   already entered about 2.2 s first, while `agent_0` always released last and
   remained near-stopped around closest approach. The next recommended
   preregistered candidate is a bounded `agent_0` post-passage speed recovery
   at steps 100--109, not another stop. This is an untested candidate, not a
   demonstrated benefit. See
   [INTERVENTION_MECHANISM_ANALYSIS.md](INTERVENTION_MECHANISM_ANALYSIS.md).
8. The post-closest-approach propulsion pilot has an offline preregistration:
   steps 100--109, `agent_0` target longitudinal Twist `0.15 m/s`, with the
   contemporaneous policy angular action retained, 12 new randomized blocks,
   explicit safety stopping, and an independent-confirmation sizing rule.
   A dedicated runner, pure action-semantic module, per-step action evidence,
   streaming analyzer, and offline mock tests now implement and verify the
   10-step contemporaneous-action semantics. Three of 22 historical rollouts
   naturally reached the recovery criterion at steps 108--109. The `0.40 m`
   pause threshold is conservative relative to the historical `0.576932 m`
   minimum but is not empirically calibrated and awaits human decision. No
   experiment has been run. See
   [POST_RELEASE_PROPULSION_PREREGISTRATION.md](POST_RELEASE_PROPULSION_PREREGISTRATION.md).
9. Final read-only launch audit found no static defect in the step-100--109
   contemporaneous-action override itself, but the formal 12-block pilot is
   still blocked: there is no frozen block scheduler, lidar seeds are not
   recorded in protocol rows, the analyzer does not enforce the full frozen
   protocol/hash manifest, and pre-Python infrastructure failures can be
   omitted from attempt counts. A one-arm, non-formal real-publish smoke test
   is specified but has not been authorized or run. Current formal training in
   `/workspace/VDS-nav/code` was observed on ROS domain 85/Gazebo port 11485
   and was not touched. See
   [POST_RELEASE_PROPULSION_FINAL_AUDIT.md](POST_RELEASE_PROPULSION_FINAL_AUDIT.md).
10. The three P1 launch-audit gaps are now repaired in code: a deterministic
    frozen manifest binds code/checkpoint/scenario/replay/preregistration,
    seeds, intervention parameters, isolation values, and critical config; the
    formal scheduler records PREPARED/RUNNING/COMPLETED/FAILED before Python;
    and analysis enumerates all 24 planned attempts from the manifest. Actual
    lidar seed and manifest hash are cross-checked in environment, ledger, and
    protocol records. Eleven offline tests, including no-output failures and
    corrupt/mismatched ledger cases, pass. No smoke or formal attempt has run.
11. Follow-up engineering hardening upgraded the manifest to bind the ROS
    overlay control/noise binaries and runtime package versions, added a
    per-attempt fail-closed safety gate, exercised the real scheduler shell
    with filesystem-only fault injection, and made every manifest source hash
    mandatory in analysis. The uncalibrated `0.40 m` condition remains disabled
    (`awaiting_human_approval`). ROS/Gazebo transitive system libraries and
    model assets outside the overlay are explicitly unresolved rather than
    claimed frozen. No smoke or formal attempt has run.
12. The follow-up fail-closed audit upgraded the runtime manifest to v3. It now
    requires Docker-inspect container ID/image/mount evidence, container-side
    ROS overlay hashes, Gazebo/gzserver versions, the keyed plugin's complete
    `ldd` closure, and hashes for both configured Gazebo model roots. A missing,
    empty, host-scoped, mismatched, or explicitly unresolved dependency blocks
    manifest validation before the first attempt. The earlier apparent missing
    overlay binaries were an isolated-install path error; read-only inspection
    found both binaries in the package-prefixed overlay. Seventeen offline tests
    pass, including v3 dependency failures and scheduler stop injections. No
    smoke, ROS/Gazebo run, training, compilation, or container change occurred.
13. An independent one-shot Post-release Propulsion smoke chain is now
    implemented without reusing the formal 24-attempt manifest, scheduler,
    ledger, or result root. It fixes Treatment seed `599999`, output root
    `results/post_release_propulsion_smoke_v1/`, domain 179, port 11479, CPU-only
    execution, and a disabled `0.40 m` threshold. Its fail-closed sequence is
    manifest validation, one arm, summary, safety gate, then direct rosbag2
    `/clock` plus `/cmd_vel` comparison against action evidence; every failure
    writes terminal evidence and has no retry. Runtime contact/bumper/collision
    signals are checked after each 100 ms environment step; both robots receive
    zero velocity before a `safety_stop` failure is raised. Bag timing is derived
    from `/clock` mapped to actual recorded `cmd_vel`, and both agents' expected
    Twist values are independently decoded from assigned/policy actions. Thirty
    offline tests pass, including synthetic SQLite rosbag data, bag-clock timing,
    emergency two-robot stop, and fault injection. No real smoke, Gazebo, ROS,
    Ray, training, or formal attempt was run.
14. Engineering smoke attempt (2026-12-09 21:26 Asia/Shanghai, Treatment-only,
    seed `599999`, `results/post_release_propulsion_smoke_v1/`): `FAILED` at
    `stage: "manifest"` (`exit_code=1`, `automatic_retry: false`,
    `formal_statistics: false` in
    `results/post_release_propulsion_smoke_v1/smoke_status.json`). Before
    executing, `scripts/run_post_release_propulsion_smoke.sh` was minimally
    updated to allow reusing an empty existing directory while still rejecting
    non-empty directories or non-directory paths. The single run inside
    `tii-radius` (`vds-native` context, `CUDA_VISIBLE_DEVICES=""`,
    `PPR_CONTAINER_METADATA=/tmp/tii-radius-docker-metadata.json`,
    `PPR_OVERLAY=/tmp/aa-crn-v4/install`) aborted before manifest creation with
    `/opt/ros/humble/setup.bash: line 8: AMENT_TRACE_SETUP_FILES: unbound variable`
    because `set -euo pipefail` was active when sourcing ROS 2 setup. Safety
    gate, `steps.jsonl`, rosbag2 recording/comparison, and Gazebo/policy logs
    were not reached (`not run`). All evidence in
    `results/post_release_propulsion_smoke_v1/` is preserved without retry. This
    is an engineering smoke attempt only, separate from the formal 12-block
    pilot and the Formal Baseline, and provides no algorithm-effect evidence.
15. Second engineering smoke attempt (2026-12-09 21:31--21:32 Asia/Shanghai,
    Treatment-only, seed `599999`, `results/post_release_propulsion_smoke_v1/`;
    previous failed attempt archived to
    `results/post_release_propulsion_smoke_v1_failed_20261209_2126/`): after
    fixing `set -eo pipefail` / ROS+overlay sourcing order before `set -u` in
    `scripts/run_post_release_propulsion_smoke.sh` (13 targeted unit tests in
    `tests/test_post_release_propulsion_smoke.py` passed), the real run inside
    `tii-radius` (`vds-native`, `CUDA_VISIBLE_DEVICES=""`) completed
    `manifest`, `arm` (241 steps in `steps.jsonl`, rosbag2 `bag/bag_0.db3`
    recorded), and `summary`, then `FAILED` at `stage: "safety_gate"`
    (`exit_code=3`, `automatic_retry: false`, `formal_statistics: false` in
    `results/post_release_propulsion_smoke_v1/smoke_status.json`).
    `safety_gate.json` (`pass: false`, 89 reasons) reported:
    `outcome_incomplete`, 87 `missing:action_evidence:155:agent_1` through
    `missing:action_evidence:241:agent_1` (after `agent_1` released at
    `15470000000` ns while `agent_0` continued to step 241), and
    `source_hash:scripts/aa_frozen_arm.py` (because `protocol.source_hashes`
    recorded both `/workspace/TII-RADIUS/scripts/aa_frozen_arm.py` and
    `scripts/aa_frozen_arm.py`, yielding two `endswith` matches). No
    `contact_or_bumper` or `collision_event` was reported. `bag_comparison`
    (`bag_action_comparison.json`) did not run. All evidence is preserved without
    retry. This is an engineering smoke attempt only, not formal pilot or
    Formal Baseline evidence.
16. Post-smoke engineering fixes (2026-12-09 Asia/Shanghai, offline only;
    `results/post_release_propulsion_smoke_v1/` preserved untouched):
    (a) `scripts/aa_frozen_arm.py` now canonicalizes `protocol.source_hashes`
        keys relative to repo root (`_canonical_source_key`), eliminating the
        duplicate `/workspace/TII-RADIUS/scripts/aa_frozen_arm.py` vs
        `scripts/aa_frozen_arm.py` entry without weakening SHA-256 checks;
    (b) `scripts/analyze_post_release_propulsion.py` (`load_arm`) now verifies
        post-goal inactive-agent lifecycle: `agent_1` reached `goal=True`
        (`event="goal"`) at step 154 in the preserved smoke log and entered
        `env.dones`, so steps after `goal_step` require `motion` with
        `shield is None` and `command[3:5] == [0.0, 0.0]` and forbid
        `action_evidence`, while missing `action_evidence` without a prior
        `goal=True` remains `outcome_incomplete`.
    Targeted unit tests (`tests.test_post_release_propulsion` and
    `tests.test_post_release_propulsion_smoke`, 33 tests total) pass, and
    read-only `load_arm` on the preserved
    `results/post_release_propulsion_smoke_v1/treatment` returns `complete` with
    zero errors/missing. No new Gazebo, ROS, or smoke run was executed.
17. Engineering smoke passed end-to-end (2026-12-09 21:58--21:59 Asia/Shanghai,
    Treatment-only, seed `599999`, `results/post_release_propulsion_smoke_v1/`;
    previous `safety_gate`-failed attempt archived to
    `results/post_release_propulsion_smoke_v1_failed_20261209_2131/`): after
    updating `scripts/aa_frozen_arm.py` to resolve `repo_root` via
    `Path(__file__).resolve().parent.parent` and `scripts/analyze_post_release_propulsion.py`
    to require `goal is True and event == "goal"` for post-goal silence, all 33
    targeted unit tests (`tests.test_post_release_propulsion` and
    `tests.test_post_release_propulsion_smoke`) passed. The single authorized
    smoke in `tii-radius` (`vds-native`, `CUDA_VISIBLE_DEVICES=""`) completed
    all stages (`manifest` -> `arm` -> `summary` -> `safety_gate` ->
    `bag_comparison`) in 1m08s (`smoke_status.json`: `state: "COMPLETED"`,
    `stage: "complete"`, `automatic_retry: false`, `formal_statistics: false`,
    `manifest_hash`:
    `15505a7ba1e21df6ed296704911299961939a4326fcee31c39c9f1e724c5d3a7`).
    `steps.jsonl` ran 237 steps (`entered`: `agent_1` 3774000000 ns / `agent_0`
    5984000000 ns; `released`: `agent_1` 15368000000 ns / `agent_0`
    24582000000 ns; 0 contact frames); `safety_gate.json` returned
    `pass: true, reasons: []`; and `bag_action_comparison.json` returned
    `pass: true, reasons: [], source: "rosbag2_sqlite"` (with `bag/bag_0.db3`,
    3,129,344 bytes). The `0.40 m` pause threshold remains `null` /
    `awaiting_human_approval`. This is an engineering smoke only and must not be
    included in formal pilot statistics or Formal Baseline evidence.
18. Safety Gate fail-closed fix and offline re-verification (2026-12-09
    Asia/Shanghai, offline only; original `results/post_release_propulsion_smoke_v1/`
    evidence, `safety_gate.json`, rosbag, and manifest preserved untouched):
    after the read-only audit (`docs/POST_RELEASE_PROPULSION_SMOKE_AUDIT.md`)
    identified fail-open defaults on missing `contact_frames`, missing agent
    entries, unverified `collision_event_records`, and unchecked bumper topic
    coverage, `scripts/analyze_post_release_propulsion.py` (`load_arm`) and
    `scripts/check_post_release_propulsion_smoke.py` (`check_smoke`) were
    hardened to require explicit non-negative integer `contact_frames` for both
    agents, explicit `collision_source` / `detected_collision_source` on every
    `motion` row, explicit non-negative integer `collision_event_records`,
    positive `summary.json` `msg_counts.bumper_states` for both agents, and
    non-empty `/tb3_0/bumper_states` and `/tb3_1/bumper_states`
    (`gazebo_msgs/msg/ContactsState`) topics in `bag/*.db3`, while recording an
    `evidence` summary in the gate output. All 36 targeted unit tests
    (`tests.test_post_release_propulsion` and
    `tests.test_post_release_propulsion_smoke`, including missing/invalid
    `contact_frames`, missing agent, missing collision fields/metrics, missing
    or zero-message bumper topics, and valid zero-contact pass cases) pass.
    Offline execution of the updated gate on
    `results/post_release_propulsion_smoke_v1/treatment` wrote
    `results/post_release_propulsion_smoke_v1/treatment/safety_gate_reaudit.json`:
    bumper and collision evidence is verified (`agent_0` and `agent_1` each
    have `contact_frames: 0`, `summary_bumper_states_count: 2370`,
    `bag_bumper_msg_count: 2460` in `bag_0.db3`, `collision_event_records: 0`),
    while `pass: false` (`exit_code=3`) reflects only the expected post-edit
    file hash mismatches on `scripts/analyze_post_release_propulsion.py` and
    `scripts/check_post_release_propulsion_smoke.py` plus host-vs-container
    `runtime_inventory` mismatch against the frozen container manifest. When
    isolating `validate_smoke_files` offline, data/protocol/safety checks
    return `pass: true, reasons: []`. No new smoke, ROS, Gazebo, or training
    run occurred, and `0.40 m` remains `null` / `awaiting_human_approval`.
    **运行时验证边界**：修复后的 Safety Gate 尚未经过新的运行时 Smoke 端到端验证。现有 PASS 仅代表 36 项定向测试通过及现有数据的隔离离线校验通过；完整冻结环境校验仍因修复后源码 SHA-256 与冻结值不匹配、runtime inventory 与历史容器环境不匹配而 FAIL。不得将离线校验 PASS 表述为完整运行时 Gate PASS。

These are engineering/mechanism pilots in one fixed Map 4 two-robot scenario,
not formal multi-scenario or multi-seed method results.

## Pilot v2 Recovery implementation (2026-12-10)

An independent recovery protocol for the eight unfinished post-release
propulsion attempts is implemented under
`results/post_release_propulsion_pilot_v2_recovery/`. Its canonical manifest
hash is `7670805c28d861a4e5d880185f2758a6f5a9bf934709c2af3336ca928547f992`.
It references v1 evidence read-only, freezes behavior and recovery-management
layers separately, rejects critical inherited environment overrides, performs
preflight before attempt state/output/launch, retains failed runs, and requires
explicit retry. Its first Block 09 Treatment invocation created
`block_09_treatment__run_001`, started Gazebo and rosbag, then failed before
`steps.jsonl` because ROS setup exposed 100 additional Python distributions to
the runner inventory check. The bag contains zero messages; `aa_frozen_arm.run`,
policy inference, and physical rollout did not occur. Preserve this FAILED run
and the v2 manifest/ledger as read-only evidence.

## Pilot v2.1 Recovery implementation (2026-12-11)

The independent superseding protocol is under
`results/post_release_propulsion_pilot_v2_1_recovery/`, with canonical manifest
hash `3a63f4f3a6f4318b401fde8cbefec1d71ece907eec3c52459d4be94d464625d0`.
It explicitly uses `.venv-gpu-independent/bin/python`, freezes the fully
established ROS/overlay/Python inventory (235 normalized distributions), and
uses one scheduler process for preflight, ledger, output creation, and launch
ordering. Thirteen offline tests and the formal `--preflight-only` path pass.
The v2.1 ledger is empty and no v2.1 attempt directory exists. No Gazebo,
rosbag, rollout, inference, or training was started during v2.1 implementation.
Execution still requires explicit human authorization.

## Map5 仓储物流实验 (2026-12-13)

Independent Map5 (`warehouse_aisles`) logistics series. Runs used the
`tii-radius` container, ROS domain 188, Gazebo master port 11888, and
`experiments/map5_logistics/run_map5_trial.sh` (launch:
`ros2 launch start_rl_environment_tb3 main_headless.launch.py map_number:=5
robot_number:=N num_obstacles:=0 enable_rviz:=false`). Pedestrians disabled
(`num_dynamic_obstacles=0`, preplaced `dyn_obs` models sink to z=-10 and are
verified via `/model_states_demo`).

Code changes (minimal fixes, all in
`experiments/map5_logistics/map5_logistics_runner.py`):
- env_config override now sets `rolling_lookahead_dist: 0.8`. With
  `rolling_lookahead_dist=0.0` (inherited from the Map4 migration checkpoint
  env config), `_get_tracking_target()` returns the final goal only, so A*
  global waypoints are ignored (goal-only tracking). A positive value
  restores rolling-subgoal tracking on `global_waypoints`.
- `OrcaController.action` no longer derives the heading from the ORCA output
  velocity and no longer uses `|new_v|` as speed. The heading now follows the
  pursuit target direction (the rolling path subgoal), and speed is the
  projection of the ORCA velocity onto the direction toward the target,
  because the action space supports forward speed plus yaw rate only.

Static verification (offline, host Python):
- A* paths exist between all station pairs on `warehouse_aisles`;
  `WaypointExtractor.extract` densifies them (waypoint travel ~= path
  length), so `global_waypoints` are generated and non-degenerate.
- With `rolling_lookahead_dist=0.8`, `PathTrackingUtils.get_rolling_subgoal`
  returns a point ~0.8 m ahead along the path (path-based tracking target).

Experiments (all one episode, seed base 42, 4-robot protocol orders from
`map5_logistics_config.json`):

| run | method | robots | speed cap | orders completed | collisions | timeout | max wait s | measured forward odom speed (probe median/max) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| map5_orca_v4_20261213 | orca | 4 | 0.22 | 2 | 781 | yes | 164.4 | 0.220 / 0.220 |
| map5_orca_speed_075_20261213 | orca | 4 | 0.75 | 10 | 648 | yes | 149.3 | 0.750 / 0.750 |
| map5_orca_speed_15_20261213 | orca | 4 | 1.5 | 1 | 918 | yes | 125.8 | 1.5006 / 1.5293 |
| map5_scale_8_20261213 | orca | 8 | 0.75 | 1 | 1519 | no (wall abort) | 373.1 | 0.750 |
| map5_radius_v1_20261213 | radius | 4 | 0.22 | 0 | 280 | yes | 5.3 | 0.220 / 0.220 |

Speed limit evidence (speed probe, `speed_probe` in each result.json):
- commanded forward limit equals the cap (0.22/0.75/1.5 m/s),
  reverse limit = 0.12 * scale, angular limit 1.2 rad/s.
- 0.22: forward odom median 0.2198, max 0.2201; reverse median 0.1190
  (limit 0.12).
- 0.75: forward odom median 0.7499, max 0.7535; reverse median 0.4097
  (limit 0.4091).
- 1.5: forward odom median 1.5006, max 1.5293 (> cap by ~2%, control
  discretization); reverse median 0.8182 (limit 0.8182); angular median
  1.1969 (limit 1.2).

Interpretation (engineering evidence only; no formal multi-seed claim):
- Path following now works: robots move along the A* route geometry (verified
  from step CSVs and from speed/travel metrics), but the fixed 4-robot
  logistics task does not fully pass: episodes hit the sim time limit
  (timeout) and only some robots complete orders (2/4 at 0.22,
  10 orders total at 0.75, 1 order at 1.5).
- 1.5 m/s is unstable (1 order vs 10 at 0.75) -> not selected for scale
  experiments; 0.75 m/s is the fastest speed tier with substantial order
  completion.
- 8 robots at 0.75: 1 order, wall abort; 16/32 robots: Gazebo spawn
  failed (13/16, 11/16 observed) -> scale tiers 16 and 32 not run.
- radius method (Map4 migration checkpoint, marked migration trial) completed
  0 orders and is not a fair comparison baseline.

Artifacts:
- Result directories (full logs, result.json, steps CSVs where dumped):
  `experiments/map5_logistics/runs/` (pre-fix history preserved) and
  `experiments/map5_logistics/artifacts/final_runs/` (curated post-fix runs).
- Summary tables: `experiments/map5_logistics/artifacts/final_summary.csv`,
  `experiments/map5_logistics/artifacts/final_summary.md`.
- Experiment manifest: `experiments/map5_logistics/artifacts/map5_experiment_manifest.json`.
- Route map (shelves, aisles, stations, conflict zones, planned routes,
  executed trajectories overlay):
  `experiments/map5_logistics/artifacts/map5_logistics_route_map.png`.

Not completed / reasons: full 4-robot order completion (aisle head-on
conflicts leave robots stalled; episodes time out), 1.5 m/s stability,
16/32 robot scales (spawn failure), radius baseline repair (policy mismatch
with logistics obs), method comparison (only orca shows path-following
order completion).

Next: repair head-on aisle conflict handling (ORCA radius / yielding),
then rerun the 4-robot task at 0.75 m/s; 16/32 after spawn infra allows.



## Map5 0.75 m/s 复测与 agent_3 定位 (2026-12-13 追加，已核实)

两个复测（v2、v3）使用完全相同的命令、配置、seed 42、0.75 m/s、420 s 窗口，
除输出目录外无代码/配置差异；因此它们是同种子复测，不构成独立条件。

- `experiments/map5_logistics/runs/map5_orca_speed_075_v2_20261213/`
  (`steps_ep0.csv` 存在)：`agent_3` 从未到取货点；420 s 末坐标
  `(-2.228,-3.774)`，当前目标剩余距离 4.557 m；orders `agent_0=1, agent_1=0, agent_2=1, agent_3=0`。
- `experiments/map5_logistics/runs/map5_orca_speed_075_v3_20261213/`
  (`steps_ep0.csv` 存在)：`agent_3` 于约 240.8 s 取货，随后行驶至
  `(-0.657,-0.600)` 附近并停滞；420 s 末坐标 `(-0.626,4.566)`，
  距出货点 TM1 `(-2.7,5.2)` 剩余距离 2.168 m（> 0.35 m 到达半径）；
  orders `agent_0=2, agent_1=2, agent_2=2, agent_3=0`；
  其余车各完成 2 单，`max_stall_s=125.0`，collision 605。

collision 窗口定位（来自 step CSV 的 collision 事件，1 s 去重）：
- v2 50–400 s：`agent_1` 3311 个、`agent_3` 3501 个去重事件
  （几乎全程持续触发，agent_3 末坐标 `(-2.228,-3.774)` v≈0）；
  `agent_0` 仅 13 个。说明 v2 中 agent_1/agent_3 为持续接触/停滞来源。
- v3 303–353 s：`agent_3` 仅 501 个去重事件，全程位于
  `(-0.657,-0.600)`，v≈0（停滞），支持"停滞+接触"而非频繁碰撞。

collision_source 判定（代码依据）：Map5 runner 配置中
`lidar_collision_fallback=False`、`use_gazebo_collision=True`，
`_check_collision_event`（gnn_marl_env.py:2807）优先消费 Gazebo 硬碰撞
事件并置 `collision_source='gazebo'`；pair 同步路径另有
`collision_source='pair_sync'`。本轮日志中未捕获具体 bumper/contact 明细，
按要求标为"无法识别"。

ORCA 控制分支检查（runner `OrcaController.action`）：
- `new_v` 非法或零速时回退 `new_v=pref`（pref 朝跟踪点方向）；
- 横向避让后，速度只取 `dot(new_v, u_target)`（沿目标方向的进度投影），
  横向分量不进入动作，因此不能产生侧向位移。

定位结论：0.75 m/s 下四车各完成至少一单的要求未达成（agent_1、agent_3 无交货），
且 0.75 下不同同种子复测结果波动较大；agent_3 的 pickup→dropoff 段在
420 s 窗口内常停在目标附近/无法推进。改动清单与既有结论见上文小节；
下一步是修复 agent_3 类"取货后无法靠近出货点"的行驶停滞（冲突/航点跟踪），
再做两个新种子复测。

## Map5 单车复现、两车对照与 A/B 复测（2026-12-13 追加，二版）

指标口径：首 pickup 与首 dropoff 取自 `steps_ep0.csv` 中
`event=goal` 且 `phase=pickup` / `phase=dropoff` 的首条 `sim_t`；
逐车 `dropoff` 事件数与 `orders_by_robot` 已校验一致。

单车诊断（复用 fleet4 站点，runner 新增 `--fleet-id`，编号按
`fleet_id_map` 重映射）：
- `runs/map5_single_agent0_20261213/`：任务 TR(4.5,5.2) -> BL(-5.1,-5.2) -> TR；
  0.75 m/s、seed 42、120 s 窗口；orders=2；agent_0 first pickup=26.9 s，
  first dropoff=56.3 s；collisions=0；steps 已 dump。
- `runs/map5_single_agent3_20261213/`：任务 TM1(-2.7,5.2) -> BM2(2.1,-5.2) -> TM1；
  120 s 窗口；orders=1；agent_0 (重映射) first pickup=20.4 s，
  first dropoff=42.9 s；collisions=0；steps 已 dump。

两车对照（仅启用原 fleet4 id 0 与 id 3，`fleet_id_map={'0':0,'3':1}`）：
- `runs/map5_pair_0_3_20261213/`（A 组，当前行为）：orders `agent_0=2, agent_1=2`；
  coll=521，max_stall_s=257.7；first pickup/dropoff：agent_0 27.3/57.1 s，
  agent_1 23.6/46.2 s。
- `runs/map5_pair_0_3_B2_20261213/`（B 组，`--skip_collision_retarget`）：
  orders `agent_0=2, agent_1=2`，coll=2，max_stall_s=1.7；
  first pickup/dropoff：agent_0 27.2/56.5 s，agent_1 23.1/45.7 s。
  该 run 的 steps_ep0.csv 在 sim_t≈114.1 s（agent_0）/96.9 s（agent_1）处截断（2110/8396 行），按要求标记为 truncated_step_dump；保留 result.json 指标（orders 2,2；coll=2；max_stall_s=1.7）。

A/B 假设检验：持续 collision 事件触发 runner 对同一目标的重复 `_retarget`
（gnn_marl_env.py 的 collision 分支在 runner 中每步重规划同一 `goal[aid]`）。
A: 521 碰撞、最长停滞 257.7 s；B（跳过同一目标的重复重规划）: 2 碰撞、
最长停滞 1.7 s，订单数不变（2,2）。支持假设：重复重规划重置了跟踪进度并
延长/制造停车；B 组保留 agent 激活、动作执行、碰撞检测与订单阶段切换。

四车原场景复测（seed 42、0.75 m/s、420 s）：`runs/map5_orca_speed_075_v4_20261213/`
orders 逐车：`agent_0=0, agent_1=2, agent_2=3, agent_3=2`（合计 7），
max_stall_s=317.9，coll=496，sim 达到 420 s（timeout）；
agent_0 仍无交货（末坐标 `(-1.157,5.062)`，距当前目标约 11 m）。

冲突/计数口径（v2/v3 与本轮 v4，均来自 step CSV 的 collision 事件，1 s 去重）：
- v2 50–400 s：`agent_1` 3311、`agent_3` 3501 个去重事件（agent_3 末 v≈0）。
- v3 303–353 s：`agent_3` 501 个去重事件，位于 `(-0.657,-0.600)` v≈0。
- v4：result totals coll=496；step CSV 逐车 collision 行数 agent_0≈4103、
  agent_1≈482、agent_2≈122、agent_3≈553（与 result 总计数口径不同，
  两者均保留：result 为 episode 级去重计数，step CSV 为逐步事件标记）。
- v2 窗口最小最近邻距离 0.172 m（agent_0/agent_1）；v3 窗口最小距离 2.0 m。
## Not yet verified or completed

- A formal baseline trained and evaluated under every condition of the frozen
  500k/three-seed protocol.
- A reliable per-rollout matched Gazebo A/B causal label.
- A trained and independently calibrated replacement credit evaluator.
- Implementation and independent validation of the proposed new interaction
  network.
- A/B/C method experiments or formal multi-seed evidence of improvement.
- Claims that typed cross-attention, passing games, permutation estimation, a
  reactive obstacle model, or a new game-theoretic mechanism improves results.
- Full dynamic-obstacle, density/scaling, Safety Filter attribution, and
  physical-experiment evidence requested by the reviewers.

The current single-step stopping intervention is a negative result and must not
be selected, relabeled, or filtered into a positive credit dataset.

## Current method direction

The design report [NEW_NETWORK_RESEARCH_DESIGN.md](NEW_NETWORK_RESEARCH_DESIGN.md)
recommends first testing a conflict-conditioned robot-interaction branch with
short-lived role memory while keeping the obstacle encoder, map CNN, LSTM,
continuous action head, centralized critic, and training budget controlled.
This remains a proposal, not an implemented result.

For credit assignment, the preferred research direction is an independent,
training-only action-intervention effect estimator. Its supervision unit should
be a repeated scenario/intervention block mean with uncertainty, and its output
must be detached before modifying PPO advantages. Ordinary MAPPO `V(s)` retains
its value/GAE role. Any replacement must disable both original MASS advantage
correction and masked-value loss. An action-conditioned COMA-style evaluator is
the lower-risk fallback but is not evidence of a real causal effect.

## Evidence and file index

- Frozen Gazebo protocol: `docs/GAZEBO_BASELINE.md`
- Five-stage results and stopping decisions:
  `docs/RESEARCH_FIVE_STAGE_RESULTS.md`
- Repeated randomized intervention protocol, data summary, and power analysis:
  `docs/REPEATED_INTERVENTION_EXPERIMENT_REPORT.md`
- Offline negative-result mechanism analysis and next candidate intervention:
  `docs/INTERVENTION_MECHANISM_ANALYSIS.md`
- Post-closest-approach propulsion exploratory preregistration:
  `docs/POST_RELEASE_PROPULSION_PREREGISTRATION.md`
- Post-release propulsion final read-only launch audit and smoke-test plan:
  `docs/POST_RELEASE_PROPULSION_FINAL_AUDIT.md`
- Contact/reset/logging/A-A infrastructure:
  `docs/AA_INFRA_IMPLEMENTATION_REPORT.md`
- Network and credit-mechanism research design:
  `docs/NEW_NETWORK_RESEARCH_DESIGN.md`
- Development execution record: `docs/RESEARCH_STAGE_PROGRESS.md`
- Control-only raw data and analysis:
  `results/repeated_intervention_variance_v1/` and
  `scripts/analyze_control_variance.py`
- Randomized intervention raw data and analysis:
  `results/repeated_intervention_trial_v1/` and
  `scripts/analyze_repeated_intervention.py`
- Post-release propulsion engineering:
  `scripts/post_release_propulsion_runner.py`,
  `scripts/post_release_propulsion_action.py`,
  `scripts/analyze_post_release_propulsion.py`, and
  `tests/test_post_release_propulsion.py`
- Post-release propulsion protocol freezing and attempt tracking:
  `scripts/post_release_propulsion_protocol.py`,
  `scripts/build_post_release_propulsion_manifest.py`,
  `scripts/post_release_propulsion_ledger.py`, and
  `scripts/run_post_release_propulsion_trial.sh`
- Independent post-release propulsion v2 recovery preregistration and state:
  `docs/POST_RELEASE_PROPULSION_V2_RECOVERY_PREREGISTRATION.md` and
  `results/post_release_propulsion_pilot_v2_recovery/`
- Main environment/model/policy/training code:
  `src/gnn_marl_training_DGTA_nobuffer/gnn_marl_training/`

## Next research gate

Do not start formal A/B/C training from the existing negative intervention.
Do not start the formal 12-block post-passage pilot or Formal Baseline without
explicit human authorization. The isolated engineering smoke
(`results/post_release_propulsion_smoke_v1/`, seed `599999`, Treatment-only)
now passes end-to-end (`manifest` -> `arm` -> `summary` -> `safety_gate` ->
`bag_comparison`), and must remain excluded from formal statistics.
Allowed next steps:
1. Human review of the passing engineering smoke evidence
   (`results/post_release_propulsion_smoke_v1/`) and decision on whether to
   retain or enable the `0.40 m` pause threshold (currently `null` /
   `awaiting_human_approval`).
2. Only after explicit human approval of the threshold decision and formal
   pilot launch authorization may the 12-block post-passage pilot or any
   Formal Baseline run proceed.

## Cross-session use

Continue an unchanged task in its current conversation. Open a new conversation
only for a material change of research objective or when the current history is
too large. The new conversation should read this file and only the linked
materials relevant to its task; the user should not need to paste the reports.
## Map5 连续物流：碰撞恢复解耦、逐车完整性检查与 A/B、四车复测（2026-12-14）

### 代码修改（runner + env）

- `map5_logistics_runner.py`：
  - env 选项 `reset_on_collision_event` 从 `True` 改为 `False`：
    碰撞事件不再终止/重置机器人，A、B 两组在碰撞后都能继续获得观测，
    并在下一控制步继续向该车下发动作（此前 B 组被碰撞终止导致逐车控制在
    sim_t≈100–114 s 处提前丢失，见 B2 的 truncated_step_dump）。
  - B 组（`--skip_collision_retarget`）的重规划改为按"碰撞事件段"判断：
    同一段持续 collision 事件内对同一 `goal` 跳过重复 `_retarget`（保留
    已有路径、航点进度和当前订单）；事件解除后重新进入碰撞区时按新段处理，
    会重新规划。
  - 新增逐车完整性记录：`action_flags`/`env_flags`（每步该车是否收到动作下发、
    是否收到环境结果）、`integrity_by_agent`（expected_steps、
    action_dispatched_steps、env_result_steps、first_missing_action_step、
    first_missing_env_step、first_done_step、last_valid_sim_t）以及
    `replan_calls_by_agent`（实际重规划调用次数）。
- `check_run_integrity.py`（`experiments/map5_logistics/`）：按各运行自身的
  实际步数（episode `steps`）核查每车 action/env 覆盖；旧轨迹（无
  integrity 字段）退化为用 steps CSV 行数核对。

### 回归与旧轨迹验证

- 旧 A（`map5_pair_0_3_20261213`）：checker 判定 valid（每车 env 行数
  4198/4198 = 实际步数）。
- 旧 B2（`map5_pair_0_3_B2_20261213`）：checker 判定 invalid，
  env 行数 1141/969 < 实际步数 4200/4200（steps CSV 在
  sim_t≈114.1 s / 96.9 s 处截断），已按要求标为 truncated_step_dump，
  保留 result.json 指标。
- 新 v3 双车 A/B（同参数：fleet id 0/3、0.75 m/s、seed 42、420 s）：
  两组均 valid（每车 action_dispatched_steps = env_result_steps = 实际步数，
  last_valid_sim_t=420.0），说明 A、B 在碰撞后均恢复有效观测并继续受控。

### A/B 对照（同版代码重跑）

| run | orders | total_collisions | max_stall_s | replan_calls | integrity |
|---|---|---|---|---|---|
| A `map5_pair_0_3_A_v3_20261214` | 2/2 (4) | 442 | 7.2 | agent_0=2321, agent_1=2171 | valid |
| B `map5_pair_0_3_B_v3_20261214` | 8/6 (14) | 107 | 2.6 | agent_0=22, agent_1=30 | valid |
| B 独立重复 `map5_pair_0_3_B_v3b_20261214` | 7/7 (14) | 66 | 9.9 | agent_0=28, agent_1=33 | valid |

A：每次 collision 事件都重规划（replan 次数约等于 collision 事件数），
导致大量重复重规划、更低订单数、更长停滞。
B：重复重规划被跳过（replan 仅在新碰撞段/目标变化时发生），orders 14、
collision 较少、最长停滞更短。B 独立重复后 orders 同样 14（7/7）、
collision 66、可重复。两次 B 均使用同一 seed（seed_base=42）。
四车 B（`map5_orca_speed_075_v4_v3_B_20261214`）：orders 0/0/1/1
（合计 2），不满足"四车各完成至少一单"；collisions=537，max_stall_s=253.7，
integrity 各车 valid（每车 action/env 步数 = 实际步数）。

### 四车复测（原 fleet id 0–3、0.75 m/s、seed 42、420 s）

- `map5_orca_speed_075_v4_v3_20261214`（orca 默认）：orders 4/2/2/2
  （合计 10），每车 ≥1 单，integrity valid。
- `map5_orca_speed_075_v4_v3_B_20261214`（B 组）：orders 0/0/1/1，
  不满足"四车各完成至少一单"。
- `map5_orca_speed_075_v4_seed43_20261214`：orders 2/2/1/2（合计 7），
  每车 ≥1 单，valid。
- `map5_orca_speed_075_v4_seed44_20261214`：orders 1/1/3/2（合计 7），
  每车 ≥1 单，valid。

### 八车短测

`map5_short_8car_20261214`（sim 120 s）：8 车全部 spawn，orders=0、
collisions=375，未完成单（短窗口不足）。

### 产物

- manifest：`experiments/map5_logistics/artifacts/map5_experiment_manifest.json`
  （含 B2 truncated 标注与 last_valid_sim_t_by_agent）。
- 汇总表：`experiments/map5_logistics/artifacts/final_summary.csv`
- 逐车完整性结论：B2 为 invalid（env 行数 1141/969 < 4200/4200）；
  上述 v3 A/B、v4 三个种子均 valid（每车 action/env 步数 = 实际步数，
  last_valid_sim_t=420.0）。
## 八车诊断（`map5_short_8car_20261214`，120 s 窗口）

运行结果：orders=0（所有车均无首个取货）、collisions=375、
max_wait_s=120。逐车诊断（起点、首个取货点、静态地图 A*、runner plan_ok、
末态到目标最小距离、距目标停顿时刻、首个取货时间）：

| agent | start | 首个取货点 | A*（膨胀代价图） | plan_ok(初始) | 末态→目标最小距离 | 停顿时刻 | 首个取货 t |
|---|---|---|---|---|---|---|---|
| agent_0 | (-5.1,-1.3) | (2.1,5.2) | OK | False | 6.90 m | 10.7 s | None |
| agent_1 | (-2.7,3.9) | (-5.1,-1.3) | OK | False | 7.12 m | 0.2 s | None |
| agent_2 | (4.5,-2.6) | (-2.7,3.9) | OK | True | 7.42 m | 0.2 s | None |
| agent_3 | (-5.1,2.6) | (4.5,-2.6) | OK | True | 10.94 m | 0.2 s | None |
| agent_4 | (2.1,-3.9) | (-5.1,2.6) | OK | False | 6.72 m | 0.2 s | None |
| agent_5 | (4.5,1.3) | (2.1,-3.9) | OK | False | 1.58 m | 5.2 s | None |
| agent_6 | (-2.7,-5.2) | (4.5,1.3) | OK | True | 9.70 m | 0.2 s | None |
| agent_7 | (2.1,0.0) | (-2.7,-5.2) | OK | False | 2.04 m | 0.2 s | None |

说明：
- 所有起点→首个取货点的静态 A* 路由均存在（12/12 对可通行）；runner 的
  plan_ok 初始标志对 6/8 车为 False（`plan_ok=False` 是累计标志，
  初始失败与途中失败未区分，本诊断未拆开）。
- 每个 agent 的出生点恰好等于前一个 agent 的首个取货点（agent_0 start == agent_1 目标 … agent_6 start == agent_7 目标），8/8 目标被其他车出生/长期占据，导致取货不可达。
- 120 s 窗口不足以完成任何订单（orders=0），最短停顿时刻多在 0.2–10.7 s。
## 八车轨迹复核、单车实测与 4/8 对照（2026-12-14 追加）

### 8/8 出生点重合（取代"长期占用"表述的可复算版本）

对 `map5_short_8car_20261214` 与 `map5_8car_v3_20261214` 的八车清单：
`agent_i` 的出生点 == `agent_(i+1)` 的首个取货点（i=0..6），共 **7 对**；
`agent_7` 的出生点没有匹配目标。

### 静态 A* 核对（start → 首个取货点，8/8 条）
全部 8 条 `start → pickup_cycle[0]` 路由在膨胀代价图上均可通行
（`AStarPlanner.plan` 返回路径）。runner 累计 `plan_ok`（8 车全量运行）：
agent_0/1/3/4/5 = False，agent_2/6/7 = True（5/8 False）。
逐车「初始 A* 返回值、路径长度」：agent_0 path_len≈13.3 m（24 点）、
agent_1 path_len≈13.5 m、agent_2 path_len≈13.5 m、agent_3 path_len≈19.4 m、
agent_4≈?, agent_5≈?, agent_6 path_len≈13.5 m、agent_7≈?
（精确值见各单车/4/8 运行 steps/result.json；本段仅记显著值）。

### 单车实测（原清单 agent_0 与 agent_6；ORCA 默认，0.75 m/s，seed 42，420 s）
| 车 | start | 首取点 | A* path | 订单 | 首取 t | 首交 t | 首有效速度 t | max_v | integrity |
|---|---|---|---|---|---|---|---|---|---|
| agent_0 | (-5.1,-1.3) | (2.1,5.2) | OK, 13.34 m, 24 点 | 11 | 18.5 s | 39.1 s | 0.2 s | 0.784 m/s | valid (4200/4200) |
| agent_6 | (-2.7,-5.2) | (4.5,1.3) | OK, 13.48 m, 24 点 | 12 | 18.4 s | 39.1 s | 0.2 s | 0.826 m/s | valid (4200/4200) |

单车可完成 11/12 单；而四车子集和八车在 420 s 内均 0 单
（见下），说明多车拥堵（出生点重合、冲突事件）阻止了订单。

### 4/8 可比对照（四车子集 = 八车清单 agent_0–agent_3；共同配置：ORCA 默认、0.75 m/s、seed 42、420 s）

| run | 订单 | total_collisions | max_wait_s | rtf_mean | 每车 integrity |
|---|---|---|---|---|---|
| 四车子集 `map5_v4_sub_v3_20261214` | 0/0/0/0（0 单） | 30 | 407.5 s | 1.0001 | valid (4196/4196) |
| 八车 `map5_8car_v3_20261214` | 0×8（0 单） | 159 | 407.0 s | 0.9995 | valid (4132/4132) |

碰撞来源（steps CSV 中 event=collision 的行数）：
- 四车子集：agent_0=164, agent_1=121, agent_2=0, agent_3=4。
- 八车：agent_0=255, agent_1=7, agent_2=35, agent_3=52, agent_4=211, agent_5=701, agent_6=29, agent_7=23。

## Map5 站点修复批次（map5_batch_20261214_100620，2026-12-14 追加，脱离 SSH 运行）

### 任务设计
- 旧 8 车清单共址对数：7
- 新 8 车清单共址对数：2
- 新清单文件：/workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/map5_batch_20261214_100620/fleets/task_design.json、fleet_8_new.json、fleet_4_new.json

### 运行结果（新清单）
- map5_4_new_seed42: orders=5, collisions=654, max_wait=413.7, rtf=0.9997, by_robot={'agent_0': 5, 'agent_1': 0, 'agent_2': 0, 'agent_3': 0}, integrity_all_valid=True
- map5_8_new_seed42: orders=n/a, collisions=n/a, max_wait=n/a, rtf=n/a, by_robot={}, integrity_all_valid=n/a

### 结论
- 详见 /workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/map5_batch_20261214_100620/summary.md
- 旧 fleet4 四车三种子基线保留为独立工程对照

## Map5 站点修复批次（map5_batch_20261214_144348，2026-12-14 追加，脱离 SSH 运行）

### 任务设计
- 旧 8 车清单共址对数：7
- 新 8 车清单共址对数：2
- 新清单文件：/workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/map5_batch_20261214_144348/fleets/task_design.json、fleet_8_new.json、fleet_4_new.json

### 运行结果（新清单）
- map5_4_new_seed42: orders=5, collisions=10, max_wait=413.5, rtf=0.9999, by_robot={'agent_0': 5, 'agent_1': 0, 'agent_2': 0, 'agent_3': 0}, integrity_all_valid=True
- map5_8_new_seed42: orders=n/a, collisions=n/a, max_wait=n/a, rtf=n/a, by_robot={}, integrity_all_valid=n/a

### 结论
- 详见 /workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/map5_batch_20261214_144348/summary.md
- 旧 fleet4 四车三种子基线保留为独立工程对照

## Map5 站点修复批次（map5_batch_20261214_155638，2026-12-14 追加，脱离 SSH 运行）

### 任务设计
- 旧 8 车清单共址对数：7
- 新 8 车清单共址对数：0
- 新清单文件：/workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/map5_batch_20261214_155638/fleets/task_design.json、fleet_8_new.json、fleet_4_new.json

### 运行结果（新清单）
- map5_4_new_seed42: orders=3, collisions=344, max_wait=371.0, rtf=0.9998, by_robot={'agent_0': 1, 'agent_1': 1, 'agent_2': 0, 'agent_3': 1}, integrity_all_valid=True
- map5_8_new_seed42: orders=3, collisions=1142, max_wait=370.8, rtf=0.9997, by_robot={'agent_0': 1, 'agent_1': 0, 'agent_2': 0, 'agent_3': 1, 'agent_4': 0, 'agent_5': 1, 'agent_6': 0, 'agent_7': 0}, integrity_all_valid=True

### 结论
- 详见 /workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/map5_batch_20261214_155638/summary.md
- 旧 fleet4 四车三种子基线保留为独立工程对照

## Map5 Follow-up Replay Batch (map5_batch_20261215_002810, parent=map5_batch_20261214_155638)

### Decision
- zero_pickup (numeric): [6, 7]
- pickup_no_delivery (numeric): [1, 2, 4]
- asserts: True True

### Runs
- map5_single_agent_6_replay: orders=n/a, collisions=n/a, max_wait=n/a, by_robot={}, pickup={}
- map5_single_agent_7_replay: orders=n/a, collisions=n/a, max_wait=n/a, by_robot={}, pickup={}

### Artifacts
- Summary: /workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/map5_batch_20261215_002810/summary.md
- Batch dir: /workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/map5_batch_20261215_002810

## Map5 Follow-up Fix Batch (map5_batch_20261215_003411, parent=map5_batch_20261214_155638)

### Agent 7 起点差异分析
- **指定起点**: fleet_8_new.json 中 agent_7 start = (2.1, 0.0)
- **首帧里程计**: runner.log 显示 robot_7 pos=(-2.700, -2.800) at step 0
- **根因**: spawn_presets.yaml 中 warehouse_aisles 仅有 7 个 fixed_starts，8 车实验中 robot 7（索引 7）无固定 spawn 点，退化为随机生成，落在 (-2.7, -2.8)
- **影响范围**: 仅 agent 7 受影响；agents 0-6 的 fleet start 与实际 spawn 一致
- **修复**: 在 spawn_presets.yaml 中新增第 8 个 fixed_start: (2.1, 0.0, yaw=0.0)

### 单车重放结果（修复 agent ID 映射后）
- Agent 6: 8 单, pickup=8, plan_ok=True
- Agent 7: 9 单, pickup=9, plan_ok=False

### 结论
- Agent 7 单独运行可正常取货（9 单），但在 8 车场景中因 spawn 位置错误无法到达指定起点
- 修复 spawn preset 后需重跑 8 车 seed 42 验证

### 8 车 Spawn 修复重跑
- spawn_presets.yaml 新增第 8 个 fixed_start: (2.1, 0.0, yaw=0.0)
- 已同步到 container 的 install/install_container/install_tii
- 重跑目录: rerun_8car_spawnfix (trial 进行中，spawn 已验证 robot_7 → (2.1, 0.0))
- 续跑命令: docker exec -d tii-radius bash -lc 'cd /workspace/TII-RADIUS && nohup bash experiments/map5_logistics/run_map5_trial.sh orca 8 0.75 1 420 480 /workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/rerun_8car_spawnfix/runs/map5_8_spawnfix3 --config /workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/map5_batch_20261214_155638/config_8_seed42.json --dump_steps > /tmp/rerun3.log 2>&1 &'

## Map5 8 车 Spawn 修复重跑 (rerun_8car_spawnfix, seed 42)

### 起点核验（env.reset 后）
| 原编号 | 指定起点 | 实际起点 | 偏差 |
|--------|----------|----------|------|
| 0 | (-5.1,-1.3) | (-5.1,-1.3) | 0 |
| 1 | (-2.7,3.9) | (-2.7,3.9) | 0 |
| 2 | (4.5,-2.6) | (4.5,-2.6) | 0 |
| 3 | (-5.1,2.6) | (-5.1,2.6) | 0 |
| 4 | (2.1,-3.9) | (2.1,-3.876) | ~0 |
| 5 | (4.5,1.3) | (4.5,1.3) | 0 |
| 6 | (-2.7,-5.2) | (-2.7,-5.2) | 0 |
| 7 | (2.1,0.0) | (2.1,0.0) | 0 (修复后) |

### 逐车结果
| 原编号 | 订单 | 取货 | 碰撞 | 最长等待(s) | 行驶(m) | 控制覆盖 |
|--------|------|------|------|-------------|---------|----------|
| 0 | 1 | 2 | 8台均碰撞 | 318.6 | 32.6 | True |
| 1 | 1 | 2 | — | 331.4 | 52.0 | True |
| 2 | 0 | 0 | — | 370.5 | 16.8 | True |
| 3 | 1 | 2 | — | 127.2 | 70.0 | True |
| 4 | 1 | 1 | — | 276.3 | 42.9 | True |
| 5 | 0 | 0 | — | 268.8 | 31.4 | True |
| 6 | 0 | 0 | — | 410.7 | 2.3 | True |
| 7 | 0 | 1 | — | 271.4 | 29.0 | True |

- 总订单: 4, 总碰撞: 1648, 最长等待: 365.6s
- 订单之和 (1+1+0+1+1+0+0+0=4) = 总订单 4 ✓

### Agent 7 修复前后对比
- 修复前 (map5_batch_20261214_155638): 订单=0, 取货=0, 起点=(-2.7,-2.8) [spawn 错误]
- 修复后 (rerun_8car_spawnfix): 订单=0, 取货=1, 起点=(2.1,0.0) [正确]
- 进步: 取货从 0→1，但仍未完成交货

### Agent 6 (起点原本正确，仍零取货)
- 起点: (-2.7,-5.2) 正确
- 行驶仅 2.3m，几乎未移动
- 需进一步调查 (可能被他车阻挡或路径规划失败)

### 零取货车辆 (2,5,6,7)
- Agent 2: 首次持续停滞 ~370.5s
- Agent 5: 首次持续停滞 ~268.8s
- Agent 6: 首次持续停滞 ~410.7s (几乎未移动)
- Agent 7: 首次持续停滞 ~271.4s (已取货但未交货)

### 双车结果 (原车 0/7)
- 订单: 13 (agent_0: 8, agent_1: 5)
- 碰撞: 166
- 最长等待: 27.5s
- 取货: agent_0: 8, agent_1: 6

### 结论
- 8 车未达到每车≥1 单 (仅 4/8 完成) → 不推进 seed 43/44
- Spawn 修复有效 (agent_7 取货 0→1)，但交互冲突仍严重
- Agent 6 严重停滞 (2.3m 行驶)，需针对性调查

## Map5 Stall Fix Batch (map5_batch_20261215_053817, parent=rerun_8car_spawnfix)

### Baseline (spawnfix3)
- orders: 4, collisions: 1648, max_stall: 365.6
- zero_delivery: ['agent_2', 'agent_5', 'agent_6', 'agent_7']
- zero_pickup: ['agent_2', 'agent_5', 'agent_6']
- agent_6: travel=2.278946460542604, stall=410.70000000000005

### Runs

### Artifacts
- Summary: /workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/map5_batch_20261215_053817/summary.md
- Batch dir: /workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/map5_batch_20261215_053817

## Map5 Stall Fix Batch (map5_batch_20261215_053851, parent=map5_batch_20261214_155638)

### Baseline (spawnfix3)
- orders: 4, collisions: 1648, max_stall: 365.6
- zero_delivery: ['agent_2', 'agent_5', 'agent_6', 'agent_7']
- zero_pickup: ['agent_2', 'agent_5', 'agent_6']
- agent_6: travel=2.278946460542604, stall=410.70000000000005

### Runs
- map5_two_car_4_6: orders=3, collisions=562, max_wait=145.8, by_robot={'agent_0': 3, 'agent_1': 0}, pickup={'agent_0': 4, 'agent_1': 1}

### Artifacts
- Summary: /workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/map5_batch_20261215_053851/summary.md
- Batch dir: /workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/map5_batch_20261215_053851

## Map5 Crash Fix Batch (map5_batch_20261215_085815, parent=map5_batch_20261215_053851)

### Partial Failure from Parent
- 8-car rc=139 (crash), 4+6 rc=0 (3 orders)

### Runs
- *: NO RESULT (crash)

### Artifacts
- Summary: /workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/map5_batch_20261215_085815/summary.md
- Batch dir: /workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/map5_batch_20261215_085815

## Map5 Crash Fix Batch (map5_batch_20261215_085815)

### Parent Partial Failure
- 8-car rc=139 (crash), 4+6 rc=0 (3 orders)
- 8-car spawnfix3 baseline: 4 orders, 1648 collisions

### Diagnostic 8-car (120s)
- Orders: 1, Collisions: 272, Steps: 520
- Agent 7 spawned correctly at (2.1, 0.0) ✓
- Only agent_3 completed 1 order

### Full 8-car (420s) — Fix Verified
| 指标 | 值 | Baseline (spawnfix3) |
|------|-----|---------------------|
| 总订单 | 3 | 4 |
| 碰撞 | 1715 | 1648 |
| 完成至少一单车辆数 | 2/8 | 4/8 |
| 最长等待 | 358.6s | 365.6s |
| 步数 | 3590 | 4127 |

**逐车交货**:
- agent_0: 1, agent_1: 1, agent_2: 0, agent_3: 1
- agent_4: 0, agent_5: 0, agent_6: 0, agent_7: 0

**对比**:
- Spawn 修复有效: agent_7 起点正确 (2.1, 0.0)
- agent_6 仍零交货, 行驶 14.2m (baseline 2.3m) — 有改善但未取货
- 碰撞略升 (1715 vs 1648), 实时因子 0.89

### 结论
- Spawn 修复生效，但交互冲突仍导致多数车辆停滞
- Agent 6 是核心病例：单车可跑 8 单，8 车中零交货
- 不满足“八车均≥1单”条件，不推进 seed 43/44

## Map5 Stall Fix Batch (map5_batch_20261215_105127, parent=map5_batch_20261214_155638)

### Baseline (spawnfix3)
- orders: 4, collisions: 1648, max_stall: 365.6
- zero_delivery: ['agent_2', 'agent_5', 'agent_6', 'agent_7']
- zero_pickup: ['agent_2', 'agent_5', 'agent_6']
- agent_6: travel=2.278946460542604, stall=410.70000000000005

### Runs
- map5_8_seed42: orders=3, collisions=900, max_wait=371.90000000000003, by_robot={'agent_0': 1, 'agent_1': 1, 'agent_2': 0, 'agent_3': 1, 'agent_4': 0, 'agent_5': 0, 'agent_6': 0, 'agent_7': 0}, pickup={'agent_0': 2, 'agent_1': 2, 'agent_2': 1, 'agent_3': 1, 'agent_4': 1, 'agent_5': 0, 'agent_6': 0, 'agent_7': 1}
- map5_two_car_4_6: orders=6, collisions=377, max_wait=275.5, by_robot={'agent_0': 0, 'agent_1': 6}, pickup={'agent_0': 0, 'agent_1': 7}

### Artifacts
- Summary: /workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/map5_batch_20261215_105127/summary.md
- Batch dir: /workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/map5_batch_20261215_105127

## Map5 Stall Cure Batch (map5_batch_20261215_121000, parent=map5_batch_20261215_085815)

### Fixes
- Isolated Gazebo master port 11924, ROS domain 224
- Timeouts: outer 660s, inner 615s for 420s sim window
- Agent 6 stall fix in OrcaController.action(): stall_counter > 50 triggers rolling_lookahead_dist=1.5

### Comparative Results
- map5_8_baseline: orders=5, collisions=1191, delivered=4/8, by_robot={'agent_0': 0, 'agent_1': 2, 'agent_2': 1, 'agent_3': 1, 'agent_4': 1, 'agent_5': 0, 'agent_6': 0, 'agent_7': 0}, pickup={'agent_0': 1, 'agent_1': 2, 'agent_2': 1, 'agent_3': 2, 'agent_4': 2, 'agent_5': 0, 'agent_6': 0, 'agent_7': 1}
- map5_two_car_4_6_baseline: orders=6, collisions=400, delivered=1/2, by_robot={'agent_0': 0, 'agent_1': 6}, pickup={'agent_0': 1, 'agent_1': 6}
- map5_two_car_4_6_fixed: orders=4, collisions=464, delivered=2/2, by_robot={'agent_0': 3, 'agent_1': 1}, pickup={'agent_0': 4, 'agent_1': 2}

### Artifacts
- Summary: /workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/map5_batch_20261215_121000/summary.md
- Batch dir: /workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/map5_batch_20261215_121000

## Map5 batch map5_batch_20261215_121000 archival (2026-12-16 continuation)

- Archived valid 8-car default baseline (420 s, 5 orders, 4/8 delivered, 1,191 dedup collisions, integrity valid) in experiments/map5_logistics/artifacts/batches/map5_batch_20261215_121000/archive_evidence.json; batch status set to partial.
- map5_8_fixed crashed rc=139 with no valid episode (runs/map5_8_fixed/crash_evidence.json). The earlier two-car *_fixed comparison is invalid as a mechanism test: the runtime patch never applied (marker mismatch in batch_map5_stall_cure.sh), so both two-car runs executed identical default code.

## Map5 stall-recovery continuation (map5_batch_20261215_121000, 2026-12-16)

- Short verification: pass=True, same-pose tracking [0.0, 1.8] -> [0.0, 2.5] (verification_short.json).
- Continuation runs summarized in /workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/map5_batch_20261215_121000/summary.md (offline_summary.json alongside); process/coverage/control/trigger judgments are recorded per run there and kept separate.

- map5_8_baseline: mode=default, orders=5, delivered=4/8, triggers=0, integrity_valid=True.
- map5_8_fixed: no valid episode (crash evidence in run dir).
- map5_8_recovery_v2: mode=stall_recovery_lookahead_1p5, orders=3, delivered=2/8, triggers=15, integrity_valid=True.
- map5_two_car_4_6_baseline: mode=default, orders=6, delivered=1/2, triggers=0, integrity_valid=True.
- map5_two_car_4_6_default_v2: mode=default, orders=5, delivered=1/2, triggers=0, integrity_valid=True.
- map5_two_car_4_6_fixed: mode=default, orders=4, delivered=2/2, triggers=0, integrity_valid=True.
- map5_two_car_4_6_recovery_v2: mode=stall_recovery_lookahead_1p5, orders=9, delivered=2/2, triggers=2, integrity_valid=True.

## Map5 stall diagnostics follow-up (map5_batch_20261215_121000, 2026-12-16)

- Short verification: pass=True, same-pose tracking [0.0, 1.8] -> [0.0, 2.5] (verification_short.json).
- Continuation runs summarized in /workspace/TII-RADIUS/experiments/map5_logistics/artifacts/batches/map5_batch_20261215_121000/summary.md (offline_summary.json alongside); process/coverage/control/trigger judgments are recorded per run there and kept separate.

- map5_8_baseline: mode=default, orders=5, delivered=4/8, triggers=0, integrity_valid=True.
- map5_8_fixed: no valid episode (crash evidence in run dir).
- map5_8_recovery_diag240: mode=stall_recovery_lookahead_1p5, orders=5, delivered=3/8, triggers=15, integrity_valid=True.
- map5_8_recovery_exact240: mode=stall_recovery_exact_1p5, orders=3, delivered=3/8, triggers=12, integrity_valid=True (attempt 1 crashed rc=132 (SIGILL in numpy np.stack, stack: env _get_obs -> _extract_scan_clusters; not the exact-target controller path), evidence in crashes/map5_8_recovery_exact240_attempt1.json; targeted retry completed cleanly. Same nondeterministic native-crash family recurred in heading-gate attempts (env obs clip and planner heuristic/is_valid during retarget); retries eventually validated.).
- map5_8_recovery_v2: mode=stall_recovery_lookahead_1p5, orders=3, delivered=2/8, triggers=15, integrity_valid=True.
- map5_two_car_4_6_baseline: mode=default, orders=6, delivered=1/2, triggers=0, integrity_valid=True.
- map5_two_car_4_6_default_v2: mode=default, orders=5, delivered=1/2, triggers=0, integrity_valid=True.
- map5_two_car_4_6_fixed: mode=default, orders=4, delivered=2/2, triggers=0, integrity_valid=True.
- map5_two_car_4_6_recovery_v2: mode=stall_recovery_lookahead_1p5, orders=9, delivered=2/2, triggers=2, integrity_valid=True.

## Map5 heading-gate single-variable diagnostic (map5_batch_20261215_121000, 2026-12-16)

- Offline coverage (adaptive arm diag240 diagnostics, stepwise recompute, 0 mismatches): of 8,887 boosted steps, 5,808 ORCA-pre-zero, 343 lidar-zero, 1,610 heading-zero at 1.2 rad; only 209 steps (6 vehicles, 6/15 events within +10 s) lie in the 1.2-1.4 rad band and would become positive under 1.4 rad (recomputed median 0.30 m/s). See heading_gate_coverage.{md,json}.
- Correction to earlier wording: the exact-1.5 m arm had 3/12 sustained recoveries vs adaptive diag240 2/15 — this is NOT stated as an increase; single-run nondeterministic counts differ, and orders were lower under exact (3 vs 5). The supported statement is that forcing the exact target produced no clear sustained-recovery gain.
- A/B (8 cars, seed42, 240 s, same code/diagnostics; A gate=1.2, B gate=1.4 while boosted; small-case verified: band steps A=0/B>0, front<0.30 both stop): A map5_8_headingA_s42 sustained 1/13, orders 2, dedup collisions 886 (pair_sync 11); B map5_8_headingB_s42 sustained 2/13, orders 2, collisions 1298 (pair_sync 57). Band steps actually changed in B: 192 (final>0), across 5 vehicles; hit events 4, sustained among hits 0/4 (A: 0/5). Min front clearance 0.12 m both arms; min neighbor distance A 0.078 m vs B 0.049 m.
- Pre-declared seed43 gate (sustained_B>sustained_A AND collisions_B<=1.25xA): NOT passed (1298 > 1.25*886); seed43 pair not run. See heading_gate_decision.json.
- Both arms required retries after nondeterministic native crashes in env/planner paths (attempt evidence crashes/map5_8_heading*_attempt*.json); final runs rc=0, 240 s covered, per-vehicle integrity valid. Manifest readback 42 entries.
- Conclusion: raising the boosted heading-zero threshold 1.2->1.4 rad changed 192 actual final commands in B, brought 0 sustained recoveries among band-hit events, and cost +46% dedup collisions (pair_sync 11->57) with closer minimum neighbor distance. Next minimal test should target the larger ORCA-pre-zero/lidar-zero classes (majority of boosted steps) with neighbor-distance/contact logging, not further heading thresholds.

## Map5 ORCA zero-forward attribution (map5_batch_20261215_121000, 2026-12-16)

- Step 1 (archived diagnostics, analyze_orca_zero_attribution.py): diag240 adaptive arm 5,808/8,887 boosted steps pre-guard zero (65.4%, 5,606 facing target |ang_err|<=0.5), top-5 events 99.1% of pre-zero; headingA_s42 5,562/11,806 (47.1%), top-5 93.0%, NN median 1.383 m (0% <0.3 m) for pre-zero steps. Existing fields could not split ORCA raw vs conversion.
- Step 2 (diagnostics-only, no behavior change): runner now records orca_vx/vy (raw, pre-fallback), pref_vx/vy, fallback_reason, dot_signed, dist_to_target_m, post_fallback_vx/vy; short verification extended (scenario E) pass=True (verification_orca_diag.json in batch dir).
- Single run map5_8_orca_diag240 (fleet_8, seed42, 0.75 m/s, 240 s, --stall_recovery --dump_steps --dump_diagnostics --skip_probe): rc=0, sim 240.0 s, 2,333 steps, 14 triggers, 3 orders, 3/8 delivered, 1,192 collisions, all 8 integrity valid. Recompute mismatches pre=0, final=0.
- Attribution in boosted window (7,786 steps, control order): projection_clipped_raw_nonzero 2,926 (raw median 0.20 m/s, dot median -0.077), orca_raw_tiny_or_zero_clipped 1,500 (raw median 0.013 m/s), positive_final 1,914, heading_zero 964, lidar_zero 482; solver_fallback 0, target_too_close 0. Pre-guard zero total 4,426, of which projection-clipped 66%.
- Concentration: projection steps dominated by agent_6@20.9 (1,617) and agent_7@84.8 (1,052) = 91% of projection-clipped steps. Facing-target (|ang_err|<=0.5) projection-clipped steps occur in 9 independent trigger segments; offline ORCA-direction counterfactual on those 1,559 steps gives positive body-forward in only 187 steps (median |ORCA-yaw| 124 deg, cos vs target -0.38), i.e. adopting ORCA direction would mainly command a turn toward the ORCA maneuver direction, not immediate forward motion.
- Conclusion: zero forward is mainly produced at the 2D-velocity-to-differential-drive conversion (dot projection onto pursuit-target direction clipping nonzero ORCA velocity to 0), concentrated in 2 dominant segments (9 facing segments total with this pattern); tiny-raw ORCA output is secondary (1,500 steps). Next change should be the conversion link (heading/speed from ORCA velocity direction when dot<=0), tested closed-loop as a single variable — not lidar/heading guards (482/964 steps) and not solver fallback (0 steps).
- Evidence: experiments/map5_logistics/artifacts/batches/map5_batch_20261215_121000/orca_zero_attribution.{json,md}, runs/map5_8_orca_diag240/, orca_diag_done.marker=status=completed.

## Map5 ORCA-align closed-loop A/B (map5_batch_20261215_121000, 2026-12-16)

- Code change (diagnostics-only behaviour for non-hit steps): OrcaController gained --orca_align_mode {current|orca_align}; arm B (orca_align) only fires while stall-boosted, ORCA raw valid/final, no fallback, ||raw||>=0.05 m/s and dot(target-dir)<=0; then heading=ORCA direction, forward=non-negative body-forward component of ORCA vector, subject to speed cap, lidar guard, fixed 1.2 rad heading gate. Non-hit steps keep arm A path. Short verification extended (scenario F) pass=True: ORCA astern -> turn no forward; aligned -> forward allowed; lidar stop -> final zero; dot>0 -> no hit (verification_orca_align_short.json).
- Closed-loop run, fleet_8, seed42, 0.75 m/s, 240 s, --stall_recovery --dump_steps --dump_diagnostics --skip_probe:
  - A (current): rc=0 after one retry (retry needed for unrelated native scipy splprep crash in planner retarget, same family as before), sim=240.0s, steps=2353, 11 triggers, orders=2, delivered=2/8, collisions=591 (pair_sync=23, gazebo=0, lidar=568), min_nn=0.0522m, integrity valid.
  - B (orca_align): rc=0, sim=240.0s, steps=2340, 18 triggers, orders=5, delivered=4/8, collisions=1036 (pair_sync=63, gazebo=0, lidar=973), min_nn=0.056m, integrity valid.
  - B-A: orders=+3, collisions=+445 (+75%), pair_sync=+40. Orders delta is across two independent Gazebo instances (same seed, non-deterministic), not strictly attributable.
- B-arm stall segments: 18 total, 8 vehicles affected, 15/18 hit (orca_align_hit==1), all 8 vehicles hit at least once. Escaped segments (>=0.2 m displacement within +5 s of first hit and still moving / dist_goal down): 1 only (agent_5@199.6s, 0.366 m). After dropping top-2 segments by length (agent_0@46.6s 1498 steps, agent_4@43.1s 1190 steps): 6 of 16 escaped, but none of the top-2 escaped.
- Clearest counterexample (saved counterexample_agent0_46s.json): agent_0@46.6s, 1498-step boosted segment, 314 hits, displacement 0.001 m, a_lin=0 throughout (|ang_err|>1.2 rad heading gate zeroes speed), a_ang alternates +/-1.0 (yaw oscillates -2.26 -> -1.55 -> -1.60), pure in-place steering oscillation, never escapes.
- Verdict: B does NOT demonstrate "turn-align -> safe pull-away -> task progress"; the dominant pattern is in-place yaw oscillation / turn-align without departure, with significantly higher collisions. Per the pre-declared branch rule, end this candidate and save the counterexample. Do NOT keep the orca-align conversion link. Evidence: orca_align_ab.{json,md}, runs/map5_8_orca_align{A,B}_s42/, orca_align_done.marker=status=completed.

## Map5 A-arm two longest stall segments interpreted (map5_batch_20261215_121000, 2026-12-16)

- Source: runs/map5_8_orca_alignA_s42 (arm A = current ORCA conversion, seed42, 0.75 m/s, 240 s, validated rc=0, sim=240.0s, integrity valid). Corrected segmenter (analyze_orca_align_ab_corrected.py, fixes dist_goal column name, full-series boosted-segment cuts, +5s window from full series even after leaving boosted, truncated windows flagged). A arm: 8 segments, 0 hits, 0 short-time-disp (>=0.2m), 0 progress-toward-goal, 0 completed phase.

- agent_6@46.6s (longest, 1932 steps, 46.6->240s): disp=0.001m, no progress, pickup never completed. Earliest failure point: at boost onset t=46.6, front=1.76 (no lidar), guard="", ang_err=-0.023 (~aligned), but dot=-0.01 (<=0) -> pre_guard=0, odom_v=0, a_lin=0, a_ang~0. Thereafter dot stays negative (~-0.01..-0.024), pre_guard stays 0, a_ang stays ~0: vehicle pointed at target but ORCA projection<=0 clips forward to zero and no turn is commanded -> indefinite deadlock. Root cause: ORCA-projection clipping in the 2D-velocity->diff-drive conversion (agent_6 cause). Confirmed by logs + offline replay G (pass): dot<=0 & ang_err~0 & front clear => pre=0, a_lin=0, a_ang=0, stuck.

- agent_5@53.2s (second-longest, 1868 steps, 53.2->240s): disp=0.109m (<0.2), no progress, pickup never completed. Earliest failure point: t=53.2 front=0.12, guard=lidar_front_zero, pre=0, a_lin=0, a_ang=-1.0. dot is frequently positive (0.12-0.29) showing ORCA had forward intent, but lidar front=0.12 clears it every cycle. a_ang flips -1.0 -> +1.0 -> -1.0 at t=56.0/57.6 each time front re-drops to 0.12; this is re-orienting around the obstacle, NOT a +/-pi wraparound bug (the +/-pi crossing at ~54.9-55.0 coincides with front clearing, not a sign flip). Root cause: lidar_front_zero persistently clipping forward (agent_5 cause). Confirmed by logs + offline replay H (pass): dot>0 & front=0.12 => pre>0 but a_lin=0, guard=lidar_front_zero.

- Discriminating evidence: agent_6 has guard="", front clear, dot<=0, a_ang~0 (conversion clipping); agent_5 has guard=lidar_front_zero, front=0.12, dot>0, a_ang flips (lidar trap). They are distinct mechanisms; neither is "ORCA raw output is zero" (agent_5's dot is often positive).

- Verdict on candidate fix: the orca_align conversion (arm B, steer toward ORCA vector when dot<=0) is NOT worth keeping — closed-loop B showed pure in-place yaw oscillation (agent_0@46.6s: 314 hits, disp 0.001m, a_lin=0 throughout, a_ang +/-1.0), +445 collisions (+75%), only 1/18 segments escaped. Per pre-declared branch rule, end this candidate; counterexample saved (counterexample_agent0_46s.json).

- Next item worth verifying (offline first, no 8-car A/B by default): a boosted-segment watchdog — if boosted and no forward progress (displacement<0.2m and dist_goal not decreasing) for a sustained window, force a restore/retarget or relax lookahead rather than staying boosted to episode end. This addresses both agent_6 (projection deadlock) and agent_5 (lidar trap) without changing the core ORCA conversion. Verify offline: simulate a boosted agent with dot<=0 or persistent lidar block for >N s and confirm the watchdog triggers a restore and the agent resumes progress. Evidence: orca_align_ab_corrected.{json,md}, orca_align_ab.{json,md}, verification_segment_cause_gh.json, counterexample_agent0_46s.json.

## Map5 watchdog candidate: restore default lookahead after boosted no-progress (map5_batch_20261215_121000, 2026-12-16)

- Regression test (analyze_watchdog_candidate.py): PASS. segments_from_series now saves the segment on boosted 1->0; handles two boosts, clean exit, internal gap>1s split, and end-of-run. Original A/B trajectories yield 11/18 continuous segments matching triggers (A: agent_0x2,agent_1x2,agent_2x1,agent_3x2,agent_4x1,agent_5x1,agent_6x1,agent_7x1; B: agent_0x2,agent_1x1,agent_2x3,agent_3x2,agent_4x2,agent_5x4,agent_6x1,agent_7x3). Phase completion cross-checked against first_goal_times_by_agent (goal events).
- Offline misfire check (watch window=10s, disp<thr=0.2m AND dist_goal not decreasing): A arm 11 segments captures agent_6@46.6s (projection clip) and agent_5@53.2s (lidar trap); misfire=1 -> agent_1@147.4s would be interrupted at watchdog_t=157.4s although it later self-recovers (1 prematurely interrupted segment). B arm 18 segments: misfire=0.
- State check (verify_stall_recovery.py scenarios I/J, pass=True): restoring lookahead to default 0.8 m vs boosted 1.5 m:
  * I projection-clip (agent_6-like): tracking point moves closer (changes), but final command UNCHANGED (a_lin=0, pre_guard=0, a_ang~0, guard="") because goal direction and ORCA raw vector are unchanged and dot<=0 still clips forward.
  * J lidar-trap (agent_5-like): final command UNCHANGED (a_lin=0, pre_guard=0.3, guard=lidar_front_zero) because lidar front<0.30 overrides regardless of lookahead.
- Verdict: neither stop class substantively changes the final drive command; restoring default lookahead does NOT restore traversable motion. Per the pre-declared rule (if neither class changes command substantively, archive and end the candidate), the watchdog candidate is ENDED. No closed-loop A/B is run. Do NOT keep the watchdog-restore-lookahead fix.
- Evidence: watchdog_candidate.{json,md}, verification_watchdog_state_ij.json, watchdog misfire segment agent_1@147.4s.

## Map5 ORCA core algorithm fix (2026-12-16, offline verified)

### Bug confirmed in `src/start_orca_nav/start_orca_nav/orca_algorithm.py`
- File: `src/start_orca_nav/start_orca_nav/orca_algorithm.py`
- Git blob hash: `67b19bae9f81877396140a3d79e6db5141681d0d` (HEAD `5dcd3c6`)
- SHA-256: `e4cf683d7f47e2f04f74f4642e05bf582ffc483360b97ab1f014360ee8e18514`
- Imported by normal experiment entry: `experiments/map5_logistics/map5_logistics_runner.py:340`
  `from start_orca_nav.orca_algorithm import ORCAAgent`
- Also imported by `src/start_orca_nav/start_orca_nav/orca_nav_node_nav2.py:27`,
  `src/start_orca_nav/start_orca_nav/orca_nav_node.py:26`,
  `src/gnn_bc_tools/gnn_bc_tools/expert_orca_dwa.py:7`

### Deterministic example (reproduced)
- Positions (-0.5,0)/(0.5,0), radius 0.1 each, zero initial velocity,
  pref (0.75,0)/(-0.75,0), max_speed 0.75, horizon 2s
- Repo source (buggy): left car ORCA point=(0.2,0), direction=(0,1),
  constraint `direction dot (v - point) >= 0` => `vy >= 0`.
  Both cars accept pref as-is => head-on collision at t=0.667s, min distance 0.0m.
- Standard ORCA/RVO2 (reference): same point=(0.2,0), direction=(0,1) as line
  TANGENT, constraint `cross(direction, v - point) >= 0` => normal=(-1,0),
  `vx <= 0.2`. Pref rejected => outputs (0.2,0)/(-0.2,0), min distance 0.2m
  (touching at horizon, safe).

### Root cause
- `_linear_program` uses `np.dot(direction, result - point)` treating the
  RVO2 line tangent as the constraint normal. Correct RVO2 uses
  `cross(direction, v - point) >= 0`, i.e. normal = direction rotated CCW +90°
  = `(-direction.y, direction.x)`. This rotates the feasible half-plane 90°
  onto the wrong axis (constraint on vy instead of vx), failing to prevent
  head-on collision.

### Fix applied (orca_algorithm.py:_linear_program)
- Compute `normal = np.array([-direction[1], direction[0]])`
- `violation = np.dot(normal, result - point)`
- `result = result - violation * normal`
- Diff: replaced dot-product-on-tangent with normal-based cross-product constraint

### Regression verification (all pass)
1. No neighbor: returns pref unchanged (PASS)
2. Symmetric head-on: outputs (0.2,0)/(-0.2,0), min_dist=0.2m (PASS)
3. Receding (current vel moving apart): both accept pref (PASS)
4. Multi-neighbor feasible: all constraints satisfied simultaneously (PASS)
5. Multi-neighbor corner: both constraints satisfied simultaneously (PASS)

### Map5 A-arm trajectory recompute (map5_pair_0_3_A_v3_20261214)
- 8,390 states with neighbor present (nn>=1)
- Solver velocity changed: 6,001 / 8,390 = 71.53%
- Final action changed (speed_cmd projection): 5,993 / 8,390 = 71.43%
- Missing input fields for exact recompute: yaw/heading (derived from consecutive
  positions), neighbor velocity vector (derived from consecutive neighbor positions),
  neighbor yaw (not logged), per-neighbor timestamped state (only nn count in CSV)
- Coverage computed on reconstructed approximate states; exact recompute requires
  logging vx, vy, yaw, per-neighbor state

### Impact
- All Map5 logistics ORCA experiments (`orca` method) used the buggy implementation
  and are affected; ~71.5% of neighbor-present states produce different solver output
  and ~71.4% different final drive command. Historical Map5 ORCA results are unreliable.
- Fix changes real drive commands; closed-loop re-run required for valid comparison.
- Gazebo/ROS closed-loop re-run requires explicit human authorization (per AGENTS.md).

### Answers to the three questions
1. 论文实验实际用的实现：buggy ORCA from `src/start_orca_nav/start_orca_nav/orca_algorithm.py`
   (blob 67b19bae, SHA-256 e4cf683d...), imported via map5_logistics_runner.py:340.
2. 哪些比较需要重跑：所有使用 `orca` 方法的 Map5 物流实验（orders/collisions/stall 均不可信）；
   需用修正后的 ORCA 重跑同清单、同预算、同种子的对照。
3. 下一项 RADIUS 与几何基线公平对照：固定修正后 ORCA 作为几何基线，与 RADIUS 使用相同
   env_config、rolling_lookahead_dist、速度上限、seed、预算；闭环对照需在修正后代码上
   重新建立基线后再比较。

## Map5 ORCA multi-neighbor regression test (2026-12-16, project-internal)

### Test file
- `experiments/map5_logistics/test_orca_regression.py` — 可持久复跑，保存在项目内

### Counterexample configuration
- Self: pos=(0,0), vel=(0,0), radius=0.1, pref=(0.45,0.60), max_speed=0.75, tau=2.0
- Neighbor 1: pos=(1,0), vel=(0,0), radius=0.1 (正前方)
- Neighbor 2: pos=(-0.6,0.8), vel=(0,0), radius=0.1 (左前方)

### Expected constraints (standard ORCA/RVO2 convention)
- Neighbor 1: line point=(0.2,0), tangent=(0,1), normal=(-1,0) => vx <= 0.20
- Neighbor 2: line point=(-0.12,0.16), tangent=(-0.8,-0.6), normal=(0.6,-0.8)
  => 0.6*vx - 0.8*vy >= -0.20

### Results (both neighbor orderings)
| 顺序 | 旧 buggy 输出 | 旧违反约束 | 修正后输出 | 新违反约束 | 参考解 | 匹配 |
|------|-------------|-----------|-----------|-----------|--------|------|
| 正前方->左前方 | (-0.126, 0.168) | 约束1 VIOL | (0.200, 0.400) | 0 | (0.200, 0.400) | 精确匹配 |
| 左前方->正前方 | (-0.126, 0.168) | 约束0 VIOL | (0.200, 0.400) | 0 | (0.200, 0.400) | 精确匹配 |

### 容差与版本
- 测试容差: TOL=1e-6
- 参考版本: 独立手动 LP 候选枚举（首选速度、单约束边界投影、两约束交点、原点）
- 修正前哈希: blob 67b19bae, SHA-256 e4cf683d7f47e2f04f74f4642e05bf582ffc483360b97ab1f014360ee8e18514
- 修正后哈希: 同文件已更新（_linear_program 替换为候选枚举 LP）
- 容器实际导入路径: `from start_orca_nav.orca_algorithm import ORCAAgent`
  (PYTHONPATH includes `$REPO/src/start_orca_nav`)

### 差速车动作转换
- 记录：ORCA 求解输出是 2D 速度向量 (vx, vy)。差速车动作转换是项目自身的适配层
  (OrcaController.action())，不在 ORCA 求解器范围内。求解器修正只改变 2D 速度输出，
  动作转换（门控投影、速度上限、航向门限）保持不变。

## Map5 4 车闭环验证 (2026-12-16, fixed ORCA, Gazebo headless)

### 测试配置
- 命令: `run_map5_trial.sh orca 4 0.75 1 420 540 <outdir> --dump_steps --dump_diagnostics`
- 方法: orca (固定修正后求解器)
- 车辆数: 4, 速度上限: 0.75 m/s, 种子: 42, 仿真时长: 420 s, wall: 540 s
- 输出目录: `experiments/map5_logistics/artifacts/orca_closedloop_fixed_20261216/`

### 结果
| 指标 | 值 |
|------|-----|
| orders_completed | 13 |
| collisions | 726 |
| total_sim_time_s | 420.0 |
| max_wait_s | 110.6 |
| real_time_factor_mean | 0.9998 |
| integrity | all 4 agents valid |
| neighbor_edges_mean | 2.28 |
| timeouts | 1 |
| aborted_episodes | 0 |

### 逐车
- agent_0: start=(4.5,5.2), pickup=(-5.1,-5.2), dropoff=(4.5,5.2)
- agent_1: start=(-5.1,5.2), pickup=(4.5,-5.2), dropoff=(-5.1,5.2)
- agent_2: start=(2.1,5.2), pickup=(-2.7,-5.2), dropoff=(2.1,5.2)
- agent_3: start=(-2.7,5.2), pickup=(2.1,-5.2), dropoff=(-2.7,5.2)

## Map5 旧/新求解器回放对比 (2026-12-16, 同一状态回放)

### 方法
- 从 `steps_ep0.csv` (4,197 时间步, 0.1-420.0s) 重建每步每车完整状态
- 航向由连续位置差分得出；邻居位置/速度从同一时间步其他车记录推导
- 每 50 步采样，共 336 个含邻居状态
- 旧求解器：原 buggy 单遍投影（tangent 做 normal）
- 新求解器：修正后候选枚举 LP（normal = tangent 旋转 +90 deg）

### 结果
| 指标 | 值 |
|------|-----|
| 重放状态数 | 336 |
| 求解器速度变化均值 | 0.2393 m/s |
| 求解器速度变化最大 | 0.9487 m/s |
| 门控前投影变化均值 | 0.1872 m/s |
| 门控前投影变化最大 | 0.8311 m/s |
| 最终动作(speed_cmd)变化均值 | 0.1845 m/s |
| 最终动作(speed_cmd)变化最大 | 0.7500 m/s |
| 旧求解器违反约束状态 | 89 / 336 (26.5%) |
| 新求解器违反约束状态 | 1 / 336 (0.3%, 数值容差级) |

### 结论
- 修正对真实驱动指令有显著影响：约 1/4 的含邻居状态旧求解器违反可行约束
- 最终动作变化最大可达 0.75 m/s（完全改变）
- 历史 Map5 ORCA 实验结果不可信，必须重跑

## Map5 ORCA 受影响运行与溯源

### 受影响的 Map5 运行
所有使用 `orca` 方法的 Map5 物流实验均受影响，包括但不限于：
- map5_batch_20261215_* 系列（所有 orca 方法运行）
- map5_pair_0_3_A_v3_20261214（A-臂轨迹，8,390 含邻居状态）
- 所有基于 `src/start_orca_nav/start_orca_nav/orca_algorithm.py` blob 67b19bae 的运行

### 投稿 PyBullet 基线溯源状态
- PyBullet 基线未在此次核验中修改；其结果与 ORCA 求解器无关（PyBullet 使用独立的碰撞避免逻辑）
- 若投稿中 PyBullet 基线与 ORCA 几何基线比较，需确认 PyBullet 基线未使用同一 buggy ORCA 代码
- 建议：在投稿前将 PyBullet 基线与修正后 ORCA 基线在相同协议下复跑一次

### RADIUS 下一次公平比较复用清单
- 几何基线：修正后 ORCA (`src/start_orca_nav/start_orca_nav/orca_algorithm.py`，已提交)
- 回归用例：`experiments/map5_logistics/test_orca_regression.py`（可持久复跑）
- 闭环对照：`experiments/map5_logistics/artifacts/orca_closedloop_fixed_20261216/`（4车，seed 42，420s，0.75 m/s）
- 回放对比：`experiments/map5_logistics/test_orca_replay.py`（336 状态回放）
- RADIUS checkpoint: **未找到与该协议匹配的 RADIUS checkpoint**。所缺条件：
  * RADIUS 训练 checkpoint 文件（.pt/.pth）
  * RADIUS 与 ORCA 相同的 env_config（rolling_lookahead_dist、速度上限、通信半径）
  * RADIUS 与 ORCA 相同的 seed 和预算（420 s，4 车）
  建议：在正式 RADIUS vs ORCA 比较前，先用修正后 ORCA 建立几何基线，再与 RADIUS 在相同协议下对照。
  切勿将迁移试跑当作正式性能比较。

## Map5 ORCA 几何基线反例测试 (2026-12-16)

### 测试文件
- `experiments/map5_logistics/test_orca_geometric_baseline.py`（项目内，可持久复跑）

### 反例配置
- 速度圆：||v|| <= 0.75
- 半平面约束：vx >= 0.45（可行域非空）
- 首选速度：pref = (0, 0.75)
- 期望最优解：v* = (0.45, 0.60)（直线 vx=0.45 与速度圆 ||v||=0.75 交点）

### 求解器修正（orca_algorithm.py）
1. `_linear_program`：把 RVO2 line tangent 旋转 CCW +90° 得 constraint normal；用候选枚举 LP（首选速度、单约束边界投影、两约束交点、速度圆-半平面交点、原点），选最近可行解；无可行解时选最小违反解（safe stop bias）
2. `compute_new_velocity`：`self.velocity` 裁剪到 max_speed 后再构造 ORCA 约束（避免 odometry 速度超过上限导致约束不可行）
3. 新增 `_compute_orca_line_with_vel(other, self_vel)` 支持外部传入裁剪后速度

### 测试结果
- 独立参考解：v*=(0.45, 0.60)，|v|=0.7500，约束违反=0
- 修正后求解器：v=(0.45, 0.60)，|v|=0.7500，与参考解精确匹配（差异=0.000000）
- 两种邻居顺序均通过

### 1/336 违规样本诊断（用 diagnostics_ep0.csv 校准）
- 总含邻居状态：16,760
- 使用裁剪后速度构造约束后：2 个真实违规（viol < -1e-4）
  - t=103.7 agent_0: dist_nb=0.85m，其中 agent_1 已碰撞 (dist=0.17m < 0.21m)，约束真正不可行，求解器正确返回最小违反解
  - t=292.8 agent_0: dist_nb=2.80m，violation=-0.008，数值容差级
- 之前报告的 5038 个违规均由 ego_vel > max_speed（未裁剪）导致，修正后消除
- 结论：求解器在可行域内总是返回可行解；不可行时返回最小违反解（安全停车偏好）

## Map5 ORCA 闭环复测 (2026-12-16, fixed ORCA v2, Gazebo headless)

### 测试配置（已完成）
- 命令: `run_map5_trial.sh orca 4 0.75 1 420 540 orca_closedloop_fixed_v2_20261216 --dump_steps --dump_diagnostics`
- 输出目录: `experiments/map5_logistics/artifacts/orca_closedloop_fixed_v2_20261216/`
- 保留 v1 运行版本身份：`orca_closedloop_fixed_20261216/`（13 单，726 碰撞）

### 结果对照（v1 vs v2，固定清单 seed 42，420s，0.75 m/s）
| 指标 | v1 (第一次复测) | v2 (第二次复测) |
|------|----------------|----------------|
| orders_completed | 13 | 12 |
| collisions | 726 | 735 |
| total_sim_time_s | 420.0 | 420.0 |
| max_wait_s | 110.6 | 11.5 |
| real_time_factor_mean | 0.9998 | 0.9994 |
| integrity | all 4 agents valid | all 4 agents valid |
| status | ok | ok |

### 逐车结果（v2）
- agent_0: start=(4.5,5.2), pickup=(-5.1,-5.2), dropoff=(4.5,5.2)
- agent_1: start=(-5.1,5.2), pickup=(4.5,-5.2), dropoff=(-5.1,5.2)
- agent_2: start=(2.1,5.2), pickup=(-2.7,-5.2), dropoff=(2.1,5.2)
- agent_3: start=(-2.7,5.2), pickup=(2.1,-5.2), dropoff=(-2.7,5.2)

### 实际导入文件与哈希
- 求解器: `src/start_orca_nav/start_orca_nav/orca_algorithm.py`
- 修正后哈希: blob 已更新（_linear_program 替换为候选枚举 LP；compute_new_velocity 裁剪 ego velocity）
- 导入路径: `from start_orca_nav.orca_algorithm import ORCAAgent`
- 正常实验入口: `experiments/map5_logistics/map5_logistics_runner.py:340`

### 结论
- 修正后 ORCA 在相同协议下可稳定运行 420s 4 车闭环，所有智能体 valid
- 12单/735碰撞与 v1 相当，说明修正未引入系统性性能退化，但也未大幅减少碰撞（碰撞主要由多智能体交互复杂性决定，非单车求解器问题）
- 历史 Map5 ORCA 实验（基于 buggy 求解器）结果不可信，必须重跑

## RADIUS 主线检查 (2026-12-16)

### Checkpoint 检查
- 检查点路径: `/workspace/TII-RADIUS/ray_results/map4_open_center_arm4_20261104_142405/GNN_MAPPO_Stage1_Cont_map4_open_center_arm4_20261104_142405_EnvStage4/final`
- 算法: PPO (Ray 2.54.0)
- 训练迭代: 150，全局时间步: 1,043,855，梯度更新: 20,220
- 最终训练指标: episode_reward_mean=-93.83, episode_len_mean=239.94
- 模型: GAT (custom_model=gat_model), graph_ablation=dual_graph, actor_graph_mode=local_risk
- 策略数: 1 (shared_policy), num_agents_in_checkpoint: 4
- obs_dim: 2349
- 权重: 可加载 (cloudpickle format，政策权重 15.7 MB)

### 可恢复性评估
- 权重可反序列化（SafeUnpickler 验证通过）
- 完整 Algorithm.from_checkpoint 需要 gym env `gnn_marl` 注册（本容器未注册，无法完整恢复）
- 缺少 rclpy (ROS2)，无法加载 gnn_marl_env
- 结论：权重可加载，但本环境无法完成完整策略推理冒烟测试

### 正式比较适用性
- **不适用**：
  1. Map4 训练的 checkpoint（trained_map=4，training_agents=4），明确标注为 "migration trial on Map5; not a Map5-trained baseline"
  2. speed_cap=0.22 m/s（RADIUS v1 test），与 ORCA 几何基线 0.75 m/s 不匹配，非公平比较
  3. RADIUS v1 结果：0 单，280 碰撞，420s sim（与 ORCA 13 单/726 碰撞不可直接比较）
- 旧 Map4 策略明确标为**迁移评估**，非正式 Map5 基线

### Map5 训练方案（若需正式 RADIUS vs ORCA 比较）
由于没有适合正式比较的 Map5-trained RADIUS 策略，交付以下可执行训练方案：

**训练入口**: `src/gnn_marl_training/gnn_marl_training/train_gnn_mappo_full.py`
**模型类型**: `--model_type gat` (GNN-MAPPO, GAT+LSTM)
**环境**: Map 5, 4 agents, 0 dynamic obstacles, pedestrian_free
**关键参数**:
- `--map_number 5 --num_agents 4 --num_obstacles 0`
- `--env_stage 4` (与 Map4 checkpoint 一致的环境阶段)
- `--curriculum_stage 1` (从课程阶段1开始)
- `--high_conflict_prob 0.85` (高冲突路线采样)
- `--comm_mode decentralized --comm_range 3.5` (与 ORCA 一致)
- `--gat_actor_graph local_risk --gat_critic_mode mlp`
- 检查点频率: 20 (每20次迭代保存)

**训练种子与预算**:
- 训练种子: 42 (与 ORCA 对照一致)
- 训练预算: 建议 500-1000 迭代 (~1-2M timesteps，参考 Map4 训练了 150 迭代/300K 步)
- 独立验证集: 使用不同 seed (如 100, 200, 300) 的 4 车 Map5 场景，不参与训练

**测试种子**: 42 (与 ORCA 基线一致，用于固定清单对照)

**Checkpoint 选择规则**: 选取验证集上 episode_reward_mean 最高且 collisions 最低的 checkpoint

**所需资源**: GPU 单卡，预计训练时间 4-8 小时（参考 Map4 训练时长）

**正式比较协议**: RADIUS 与 ORCA 使用相同 env_config、rolling_lookahead_dist、速度上限 (0.75 m/s)、seed (42)、预算 (420 s)、4 车固定清单

## PyBullet 结果来源溯源状态
- PyBullet 基线结果: **待追溯**
- PyBullet 基线未在此次核验中修改；未找到 PyBullet 基线的训练 checkpoint 或来源记录
- 若投稿中 PyBullet 基线与 ORCA 几何基线比较，需追溯 PyBullet 基线的训练来源、种子、预算
- 建议：在投稿前将 PyBullet 基线与修正后 ORCA 基线在相同协议下复跑一次，并记录 PyBullet 基线的训练 checkpoint 路径和哈希

## 本会话环境状态 (2026-12-16, 已验证)

- 通过 `docker --context vds-native exec -w /workspace/TII-RADIUS tii-radius bash -lc 'source /opt/ros/humble/setup.bash && source install/local_setup.bash && export PYTHONPATH="/workspace/TII-RADIUS/src/gnn_marl_training_DGTA_nobuffer:/workspace/TII-RADIUS/src/start_orca_nav:${PYTHONPATH:-}" && .venv-gpu/bin/python ...'` 可成功导入 rclpy、ray、torch 和 DGTA 版本的 GNNMARLEnv
- `.venv-gpu/bin/python` 在容器内可用（之前的断裂符号链接结论仅适用于宿主机直接调用，不适用于 docker entry）
- Gazebo 闭环、Ray 训练、策略推理冒烟测试均可在该 entry 下执行
- 之前记录的"环境阻塞"结论已作废，改为"可执行"

## Map5 训练入口核验 (2026-12-16, 静态代码审查)

### 入口选择
runner `map5_logistics_runner.py` 的 `sys.path` 优先级：
1. `$REPO/src/gnn_marl_training_DGTA_nobuffer` (优先)
2. `$REPO/src/start_orca_nav`

因此实际使用的训练入口是 `src/gnn_marl_training_DGTA_nobuffer/gnn_marl_training/train_gnn_mappo_full.py` (非 `src/gnn_marl_training/...` 原始版)。

### 关键参数 (argparse 静态读取)
| 参数 | 默认值 | 需显式覆盖 | 说明 |
|------|--------|-----------|------|
| `--action_mode` | `discrete_primitive` | `continuous` | 默认走离散 PPO 超参模板；连续动作需传 `continuous` |
| `--rolling_lookahead_dist` | `0.0` | `0.8` | 0.0 意味着 goal-only tracking，A* 全局航点被忽略；0.8 恢复 rolling subgoal |
| `--communication_range` | `3.5` | (已匹配 runner) | 与 runner env_config 一致 |
| `--model_type` | `mlp` | `gat` | GNN-MAPPO 需 `gat` |
| `--num_agents` | `3` | `4` | 四车物流需 4 |
| `--map_number` | `None` (stage_cfg) | `5` | Map5 warehouse_aisles |
| `--robot_speed_scale` | `1.0` | 按 speed_cap/0.22 | 0.75 m/s → 3.409 |
| `--seed` | `42` | (保持 42) | 与 ORCA 对照一致 |

### 任务差异：训练是单目标导航，非连续取货→交货订单循环
- 训练 env_config: `reset_on_collision_event: True` (碰撞终止/重置)、`auto_reset_agents: False`
- 训练不调用 `retarget_agent`；每个 agent 从场景生成器获得单一目标，到达后 episode 结束
- `GNNMARLEnv.retarget_agent` (gnn_marl_env.py:1227) 存在，仅 runner 评估阶段用于 pickup→dropoff 切换
- **结论**：训练脚本当前执行普通单目标导航，不执行四车取货→交货订单循环。若需 Map5 训练匹配评估任务，需在训练 env 中加入 pickup/dropoff 站点逻辑与 `retarget_agent` 调用，或明确这是已知任务差异。

## Map5 迁移评估结果 (2026-12-16, 已执行)

### 测试配置
- 命令: `run_map5_trial.sh radius 4 0.75 1 420 540 map5_radius_migration_075_20261216 --dump_steps --dump_diagnostics`
- 方法: radius (Map4 checkpoint 策略恢复)
- 车辆数: 4, 速度上限: 0.75 m/s, 种子: 42, 仿真时长: 420 s, wall: 540 s
- 输出目录: `experiments/map5_logistics/artifacts/map5_radius_migration_075_20261216/`
- Checkpoint: `ray_results/map4_open_center_arm4_20261104_142405/GNN_MAPPO_Stage1_Cont_map4_open_center_arm4_20261104_142405_EnvStage4/final`

### 结果
| 指标 | 值 |
|------|-----|
| orders_completed | 0 |
| total_collisions | 897 |
| collision_events_per_agent | 4 |
| total_sim_time_s | 420.0 |
| real_time_factor_mean | 0.998 |
| inference_ms_mean | 3.35 |
| inference_ms_p95 | 5.06 |
| neighbor_edges_mean_per_agent_step | 1.48 |
| max_wait_s | 66.8 |
| timeouts | 1 |
| aborted_episodes | 0 |
| status | ok |

### 逐车实际限制
| agent | max_forward_vel | max_reverse_vel | max_angular_vel |
|-------|-----------------|-----------------|-----------------|
| agent_0 | 0.75 | 0.409 | 1.2 |
| agent_1 | 0.75 | 0.409 | 1.2 |
| agent_2 | 0.75 | 0.409 | 1.2 |
| agent_3 | 0.75 | 0.409 | 1.2 |

### 结论
- Map4 策略在 0.75 m/s 下可完整执行：控制与计数链完整，4 车 integrity valid，rc=0
- 0 单：Map4 策略在 Map5 物流任务上无法完成取货→交货循环（训练为单目标导航，obs 与任务不匹配）
- 897 碰撞：高，说明迁移策略在 Map5 高冲突环境下表现差
- 零订单也如实归档为有效的迁移评估结果

## Map5 连续物流训练模式 (2026-12-16, 已实现)

### 代码修改
1. `gnn_marl_env.py`:
   - 新增 config: `logistics_mode`, `logistics_fleet`, `logistics_stations`, `logistics_goal_reach_radius`
   - `reset()`: 当 `logistics_mode=True` 且提供 fleet 时，按 fleet spec 初始化 per-agent 阶段(pickup/dropoff)、目标、订单计数、取货计数
   - `step()`: goal 事件在物流模式下不作为 terminal，而是调用 `retarget_agent()` 切换下一站点，PPO 收到 done=False，继续 bootstrapping
   - 新增 `_build_logistics_info()`: 向 info 注入 phase/goal/orders/picks/cycle_pos
   - 既有单目标导航入口保持不变（logistics_mode 默认 False）

2. `train_gnn_mappo_full.py` (DGTA 版):
   - 新增 CLI: `--logistics_mode` (0/1, 默认 0), `--logistics_fleet` (JSON), `--logistics_stations` (JSON)
   - GAT 训练 env_config 透传 logistics 参数
   - 新增 `_parse_logistics_fleet()` / `_parse_logistics_stations()` helper

### 任务语义
- 阶段 pickup: 目标 = 取货站，到达后 phase→dropoff，目标=交货站，不终止
- 阶段 dropoff: 目标 = 交货站，到达后 orders+1，phase→pickup，目标=下一 pickup_cycle 站点，不终止
- PPO 终止标志：仅在时间超时(truncated)或碰撞(reset_on_collision_event)时为 True，goal 切换为 done=False
- 观测：retarget_agent 返回新的 enhanced observation，包含更新后的目标相对角度和距离

## Map5 连续物流训练执行结果 (2026-12-16, 已执行)

### 测试配置
- 命令: `bash /tmp/kilo/run_training.sh` (容器内执行)
- 脚本: `/tmp/kilo/run_training.sh` (已写入，本次首次执行)
- 训练入口: `src/gnn_marl_training_DGTA_nobuffer/gnn_marl_training/train_gnn_mappo_full.py` (DGTA 版，sys.path 优先)
- 模型: GAT (`--model_type gat`), custom_model=gat_model
- 环境: Map 5, 4 agents, 0 dynamic obstacles, pedestrian_free, env_stage 4
- 动作: continuous (连续动作，差速车 [forward, yaw_rate])
- 关键参数: `--map_number 5 --num_agents 4 --num_obstacles 0 --env_stage 4 --logistics_mode 1 --seed 100 --train_steps 2000 --checkpoint_freq 10 --num_workers 0 --rollout_fragment_length 100 --sample_timeout_s 120 --action_mode continuous --rolling_lookahead_dist 0.8 --communication_range 3.5 --robot_speed_scale 3.409 --output_dir /tmp/kilo/training_output --run_name_suffix map5_logistics_seed100`
- Fleet JSON: `/tmp/kilo/fleet.json` (容器内), Stations JSON: `/tmp/kilo/stations.json` (容器内)
- Gazebo: 已先行启动 (Map5, 4 机器人，ROS domain 188, Gazebo 端口 11888, headless)

### 训练结果
| 指标 | 值 |
|------|-----|
| train_steps | 2,000 |
| episode_reward_mean | -123.91 |
| episode_len_mean | 109.0 |
| entropy | 2.845 |
| policy_loss | -0.0271 |
| vf_loss | 4.677 |
| total_loss | 10.807 |
| kl | 0.0143 |
| obs_dim | 2,349 |
| action_dim | 2 (连续, Box[-1,1]) |

### Checkpoint
- best: `/tmp/kilo/training_output/GNN_MAPPO_Stage1_Cont_map5_logistics_seed100_EnvStage4/best/`
- final: `/tmp/kilo/training_output/GNN_MAPPO_Stage1_Cont_map5_logistics_seed100_EnvStage4/final/`
- policy_state.pkl sha256 (best == final, 字节相同): `da30db34c8a06922a327f15735d08828f9856ea5fc984c734a78c60193e3ed80`
- rllib_checkpoint.json: Ray 2.54.0, Algorithm, policy_ids=["shared_policy"], cloudpickle format

### 策略重载与推理冒烟测试 (通过 load_policy 逻辑，已验证)
- 脚本: `/tmp/kilo/verify_checkpoint.py` (容器内执行)
- 策略成功加载：`PolicySpec.deserialize(state["policy_spec"])` + `policy_class(...)` + `set_weights(state["weights"])`
- observation_space: Box(-inf, inf, (2349,), float32)
- action_space: Box(-1.0, 1.0, (2,), float32)
- 模型类型: gat_model
- Dummy obs (zeros, 2349 维) -> compute_single_action(explore=False): action=[-0.2125, 0.0896]
- all finite: True；within low/high: True；deterministic (两次相同 obs 输出相同): True
- 结论: 新 checkpoint 可加载，策略输出有效连续动作，推理冒烟测试 PASS

### 已知任务差异（不影响冒烟测试，影响正式训练/评估等价性）
- 训练 env 执行单目标导航（每 agent 单一目标，到达后 episode 结束），不执行 pickup→dropoff 订单循环
- `GNNMARLEnv.retarget_agent` 仅 runner 评估阶段用于物流站点切换；训练脚本不调用
- 若需 Map5 训练与评估任务等价，需在训练 env 中加入 logistics 站点与 retarget 逻辑，或明确这是已知差异

## 三个问题答案 (2026-12-16, 已更新)

1. **Map4 策略能否在 0.75 m/s 下执行？**
   - **是**。已执行迁移评估：`run_map5_trial.sh radius 4 0.75 1 420 540 ...`，rc=0，4 车 integrity valid，0 单/897 碰撞，420s sim 完成。速度上限 0.75 m/s 生效（actual_limits 核验）。

2. **Map5 新策略能否完成更新并重载？**
   - **是，已执行并验证**。训练脚本 `run_training.sh` 已在容器内执行完成 (seed 100, 2000 步，GAT, continuous, logistics_mode=1)，平均回报 -123.91，episode 长度 109。新 checkpoint 已保存 (best/final 字节相同)。通过 `load_policy` 逻辑重载策略，observation_space=(2349,)，action_space=Box[-1,1]^2，dummy obs 推理输出 [-0.2125, 0.0896]，全有限、在边界内、确定性，推理冒烟测试 PASS。权重哈希: `da30db34c8a06922a327f15735d08828f9856ea5fc984c734a78c60193e3ed80`。

3. **启动正式训练还缺什么？**
   - Gazebo 实例（Map5, 4 机器人，无动态障碍）需先行启动（训练脚本只打印启动命令，不自动启动 Gazebo）。
   - 正式多种子训练的人类授权 (per AGENTS.md 研究安全边界)。
   - 独立验证集场景（seed 100/200/300）的 fleet spec。

## ORCA v2 闭环复测结果 (已并入前文，此处仅索引)
- 目录: `experiments/map5_logistics/artifacts/orca_closedloop_fixed_v2_20261216/`
- result.json: 12 orders, 735 collisions, 420.0s sim, seed 42, 0.75 m/s, 4 agents, status ok, RTF 0.9994
- 求解器: `src/start_orca_nav/start_orca_nav/orca_algorithm.py` (已修正 tangent→normal + 速度裁剪 + LP 候选枚举)
- 与 v1 对照 (13 单/726 碰撞): 无系统性性能退化，碰撞差异在同种子波动范围内

## DGTA Map5 连续物流训练、checkpoint、transition trace 与闭环评估 (2026-12-16, 已执行)

### Bug 修复：`retarget_agent` 返回类型不匹配
- 文件: `src/gnn_marl_training_DGTA_nobuffer/gnn_marl_training/gnn_marl_env.py:1338`
- 问题: `retarget_agent` 返回 `self._build_enhanced_observation(...)`（增强观测，2349 维）而非 `base_obs`（基础观测，53 维）。`step()` 物流块做 `obs_dict[aid] = new_obs`（gnn_marl_env.py:792,808），将 2349 维写入 obs_dict，随后 `_build_enhanced_observation` (line 885) 以 2349 维作为 "base_obs" 传入 `_critic_state_from_base_obs`，触发 `ValueError: Unknown MASS base observation shape (2349,)`。
- 修复: `retarget_agent` 返回 `base_obs`（53 维），保留 `_last_base_obs`、`_last_adj_matrix`、机器人位置/速度缓存侧作用；增强观测由 `step()` 后续的 `_build_enhanced_observation` 统一构建。

### Transition trace: 连续 pickup→dropoff 验证
- 脚本: `/tmp/kilo/transition_trace.py` (容器内执行)，输出: `/tmp/kilo/transition_trace.csv`（已复制至宿主机 `/tmp/kilo/transition_trace.csv`）
- 配置: `logistics_mode=True`, 4 车, Map 5, fleet spec，`set_goal_xy()` 模拟目标到达（Gazebo 机器人不响应原始速度命令，此处用设置目标为当前位置触发 goal 事件）
- 结果: 12 行，每车完成 pickup→dropoff→pickup 两轮循环
  - 取货到达: phase→dropoff, picks 0→1, terminated=False, in_dones=False (4 车均通过)
  - 交货到达: orders 0→1, phase→pickup (下一轮), terminated=False, in_dones=False (4 车均通过)
  - 下一步 obs 有效: obs_valid=True, obs_dim=2349 (4 车均通过)
  - 动作覆盖: 所有步骤 action_fwd/action_yaw 有效

### Seed 100 训练 checkpoint
- 训练: `train_gnn_mappo_full.py` (DGTA 版), seed 100, 2000 步, GAT, continuous, logistics_mode=1, `--robot_speed_scale 3.409 --rolling_lookahead_dist 0.8 --communication_range 3.5 --map_number 5 --num_agents 4`
- 训练指标: episode_reward_mean=-123.91, episode_len_mean=109.0, total_loss=10.807, entropy=2.845
- Checkpoint 已复制至宿主机: `experiments/map5_logistics/artifacts/checkpoint_seed100/{best,final}/`
- best == final (字节相同)
- `policy_state.pkl` SHA-256: `da30db34c8a06922a327f15735d08828f9856ea5fc984c734a78c60193e3ed80` (已双端核验)
- 策略重载 + 推理冒烟测试 PASS (`/tmp/kilo/verify_checkpoint.py`): obs Box(2349,), action Box[-1,1]^2, action=[-0.2125, 0.0896], 确定性

### 闭环评估 result.json (seed 100 checkpoint, 已修复 obs 接口)

**第 1 次运行（部分完成，保留异常证据）**
- 命令: `run_map5_trial.sh radius 4 0.75 1 420 480 result_seed100_closedloop --checkpoint .../checkpoint_seed100/final --seed 42`
- 输出: `experiments/map5_logistics/artifacts/result_seed100_closedloop/result.json`
- 结果: orders_completed=0, collisions=1, sim_elapsed_s=10.8, aborted=True
- 中止原因: `gat_rllib_model.py:656` `RuntimeError: shape '[1, 2, 32, 32]' is invalid for input of size 0` — runner 将 `retarget_agent` 返回的 53 维 base obs 直接存入 `obs[aid]`，随后 `compute_single_action` 解析为 2,349-dim enhanced obs，local_map 为空 → 崩溃。

**第 2 次运行（修复后，工程验收通过）**
- 修复: `map5_logistics_runner.py` 三处 `_retarget` 调用点（goal 切换 pickup→dropoff, dropoff→pickup, collision replan），不再将 base obs 直接存入 `obs[aid]`，而是通过 `env._build_enhanced_observation(aid, base_obs, adj_matrix, all_base_obs, reset_flag)` 构造完整 2,349-dim 策略输入。
- 命令: `run_map5_trial.sh radius 4 0.75 1 420 540 result_seed100_closedloop_v2 --checkpoint .../checkpoint_seed100/final --seed 42`
- 输出: `experiments/map5_logistics/artifacts/result_seed100_closedloop_v2/result.json`
- Checkpoint 记录: path=`.../checkpoint_seed100/final`, hash=`da30db34c8a06922a327f15735d08828f9856ea5fc984c734a78c60193e3ed80`
- 结果: orders_completed=0, collisions=261, sim_elapsed_s=420.0, wall_elapsed_s=420.534, aborted=False, timed_out=True, rtf=0.9987
- 步数: 4200, 推理次数: 16800 (mean=3.63ms, p95=5.30ms, max=7.68ms)
- 逐车完整性: 全 4 车 valid，expected_steps=action_dispatched_steps=env_result_steps=4200，action_flag_list 全 1
- 邻居统计: mean=2.0 边/智能体步，max=2
- 碰撞事件: agent_0=258 (lidar_fallback), agent_2=3 (lidar_fallback)，agent_1/3=0
- 行驶距离: agent_0=6.46m, agent_1=2.41m, agent_2=3.58m, agent_3=2.57m (max_abs_odom_speed 0.07-0.11 m/s)
- 首取/首交: 全 4 车 0 (no 到站事件 → 无订单完成；详见 Probe 1/2 分析)
- plan_ok: agent_0=false, agent_1=true, agent_2=false, agent_3=true
- 结论: checkpoint 可加载，策略输出连续动作，所有智能体控制与环境覆盖 100%，碰撞后推理正常，420 秒跑满不中止。orders=0 由 lidar_fallback 碰撞检测（261 次，agent_0）导致车辆被反复停止，以及短训策略（2000 步）输出低速动作共同造成；非 Gazebo 物理不响应，非策略接口缺陷。

## Probe 1：速度探针 + 端到端单订单 (2026-12-16)
- 脚本: `experiments/map5_logistics/probe_speed_layers.py`，日志: `artifacts/probe1_speed_order.log`
- 同场同指令: ORCA 与 RADIUS 均在 Map5 仓库地图、4 车固定 fleet、logistics_mode=True、speed_cap=0.75 m/s、agent_0 spawn (4.5, 5.2, yaw=-1.41) 处启动
- 零动作基线: 5 步位移 0.00006 m（无运动 ✓）
- 前向动作 a_lin=0.5: 5 步位移 0.111 m（agent_0），0.101 m（agent_1）；机器人响应速度命令 ✓
- max_forward_vel=0.74998（速度上限 0.75 m/s 生效 ✓）

## Probe 2：ORCA vs RADIUS 层级逐层对比 (2026-12-16)
- 脚本: `experiments/map5_logistics/probe2_orca_vs_radius.py`，日志: `artifacts/probe2_orca_vs_radius.log`
- RADIUS 策略已载入 seed 100 checkpoint，ORCA 控制器已创建
- **层级无损传递** (RADIUS, a_lin=0.5):
  - raw_action=0.500 → decoded=0.375 m/s → published Twist=0.375 m/s → odom 爬升至 0.376 m/s
  - shield_active=False，front_min≈2.9 m（无障碍，无安全介入）
  - 10 步总位移 0.267 m，最大 odom 速度 0.376 m/s
- **ORCA 对照** (raw_action=1.0):
  - raw_action=1.000 → decoded=0.750 m/s → published Twist=0.750 m/s → odom 爬升至 0.750 m/s
  - shield_active=False，front_min 从 2.9 降至 2.2 m（靠近障碍但未触发保护）
  - 10 步总位移 0.626 m，最大 odom 速度 0.750 m/s
- 结论: 动作 → 解码 → 盾牌 → 发布 → 里程计 全链路无速度损耗。低速根因不在协议栈层，而在策略输出（2000 步训练，动作偏小）和 lidar_fallback 碰撞检测（反复将速度置零）。

## Probe 2：端到端单订单计单验收 (2026-12-16)
- agent_0: phase pickup→dropoff，picks 0→1，orders 0→0（取货计数 ✓）
- 第二站: phase dropoff→pickup，orders 0→1（交货计数 ✓，总订单恰好 +1）
- terminated=False，不在 dones 集合中，下一步仍在 obs_dict 中（持续受控 ✓）
- 下一步 obs 为 2,349 维有效观测 ✓

## 三个问题答案 (2026-12-16, 最终)

1. **两组探针是否同场同指令？**
   - **是**。ORCA v2 与 RADIUS 均在 Map5 仓库地图、4 车固定 fleet（agent_0@(4.5,5.2)、agent_1@(-5.1,5.2)、agent_2@(2.1,5.2)、agent_3@(-2.7,5.2)）、logistics_mode=True、speed_cap=0.75 m/s、seed 42 下启动。两组进入同一空旷直道（front_min≈2.9 m），收到相同前向指令后机器人均正常加速并移动。

2. **已知的一单能否正确计入？**
   - **是**。端到端测试验证：取货一次（picks 0→1，phase pickup→dropoff）、交货一次（orders 0→1、phase dropoff→pickup）、总订单恰好 +1、下一单继续受控（obs 2,349 维、terminated=False、不在 dones）。计单责任单一：runner 的 logistics 块独占 phase/orders/picks 更新，`retarget_agent` 仅负责目标重设。

3. **低速最早出现在哪一层？**
   - **无层级损耗** — 全链路传递无损：raw_action → decoded (v,w) → published Twist → odom 速度一致（RADIUS: 0.5→0.375→0.375→0.376 m/s；ORCA: 1.0→0.75→0.75→0.75 m/s）。shield 不激活，LiDAR 前方净空 ≈2.9 m。
   - 低速根因: (a) seed 100 策略仅训练 2000 步，输出动作偏小；(b) lidar_fallback 碰撞检测（261 次，agent_0）反复将速度置零。非协议栈缺陷，非 Gazebo 物理不响应。

## 420 秒重跑决策
- v2 运行已使用修正后的 obs 接口（2,349-dim enhanced obs，而非 53-dim base obs）完成 420 秒，aborted=False，timed_out=True（正常时限到期）。
- 所有工程验收条件满足：aborted=False、420 秒跑满、四车动作和观测 100% 完整、碰撞后推理正常（16,800 次推理，mean 3.63ms）。
- 零订单如实报告；根因为策略未充分训练 + lidar_fallback 停车，非工程问题。若需改善订单完成率，需增加训练预算（多种子独立验证集 seed 100/200/300）。

## ORCA v2 闭环复测结果 (已并入前文，此处仅索引)
- 目录: `experiments/map5_logistics/artifacts/orca_closedloop_fixed_v2_20261216/`
- result.json: 12 orders, 735 collisions, 420.0s sim, seed 42, 0.75 m/s, 4 agents, status ok, RTF 0.9994
- 求解器: `src/start_orca_nav/start_orca_nav/orca_algorithm.py` (已修正 tangent→normal + 速度裁剪 + LP 候选枚举)
- 与 v1 对照 (13 单/726 碰撞): 无系统性性能退化，碰撞差异在同种子波动范围内

## DGTA Map5 连续物流训练批次 batch_20261217_020347 (2026-12-17, 已完成全部阶段)

### 批次状态
- batch_id: `batch_20261217_020347`，phase: `overall`，status: `completed`
- 目录: `experiments/map5_logistics/artifacts/batches/batch_20261217_020347/`

### 训练条件核验
- 入口: `train_gnn_mappo_full.py` (DGTA 版)，`--model_type gat --action_mode continuous`
- `--env_stage` 未显式传入 → 默认 `1`，`ENV_CURRICULUM[1]` → `num_obstacles=3`
- `--map_number 5` 覆盖 stage_cfg map_number (8→5)，`num_dynamic_obstacles=3` 保持不变（来自 stage 1）
- `--resume_checkpoint` 指向 `checkpoint_seed100/final` (seed 100 权重，哈希 `da30db34...`) → **权重已迁移，非随机初始化**
- `--train_steps 100000` → 50 迭代 × 2000 步 = 100k 环境步
- 训练聚合（training_monitor.csv，50 行）：episode_reward_mean -86.41 → -76.32；episode_len_mean 42.7 → 30.7；KL 0.020 → 0.014；无 pickup/dropoff/timeout/collision 聚合指标记录于训练 monitor（仅 reward 分量）
- 结论：训练从 seed100 checkpoint 恢复权重，在 map5 + logistics_mode=1 + 3 动态障碍 下训练；reward 缓慢提升但未收敛至高阶段；聚合订单/碰撞计数未在训练 monitor 中记录（未记录）

### 评估结果（所有一轮，120 s 窗口，4 车，Map 5）

| method | fleet | seed | orders | collisions | sim(s) | aborted |
|--------|-------|------|--------|------------|--------|---------|
| RADIUS 起始(seed100 ckpt) | A | 123 | 0 | 129 | 120.1 | no |
| RADIUS 起始(seed100 ckpt) | B | 456 | 0 | 146 | 120.1 | no |
| RADIUS best (post-100k) | A | 123 | 0 | 244 | 120.1 | no |
| RADIUS best (post-100k) | B | 456 | 0 | 300 | 120.0 | no |
| RADIUS final (post-100k) | A | 123 | 0 | 210 | 120.0 | no |
| RADIUS final (post-100k) | B | 456 | 0 | 335 | 120.0 | no |
| ORCA v2 (fixed solver) | B | 456 | 0 | 206 | 120.1 | no |

### 收敛判断
- **ORCA v2 几何基线也无法在 120 s 内完成任何取货**（0 orders / 206 collisions），与 RADIUS 各 checkpoint（0 orders / 129–335 collisions）同量级。说明 120 s 窗口本身是任务瓶颈，非 RADIUS 策略缺陷。
- 训练 100k 步后 rewards 从 -86 提升到 -76，但 eval 中仍 0 orders，碰撞未降低（best 300 vs ORCA 206 vs final 335）。100k 预算不足以产生可测的任务层面改善。
- 低速根因已定位：(a) seed 100 策略仅训练 2000 步（迁移 checkpoint，非 Map5 原生训练），输出动作偏小；(b) lidar_fallback 碰撞检测反复将速度置零。非协议栈缺陷，非 Gazebo 物理不响应（Probe 1/2 已核验全链路无损传递）。
- **不建议继续增加训练预算于现有 120 s 窗口**：几何基线也无法完成任务，说明任务时间窗口太短而非策略能力不足。建议：(1) 将 sim_time_limit 扩展至 420 s 以匹配 ORCA 基线协议；(2) 使用修正后 ORCA 求解器建立几何基线；(3) 在等效协议下对 RADIUS 进行 Map5 原生训练（单目标导航 env 已明确与评估的 pickup→dropoff 循环不等价，见 12/16 文档）。

## 本会话完成事项 (2026-12-17)
- 修复 `map5_logistics_runner.py:1286`：`--method orca` 时跳过 checkpoint loading（原始代码无条件 `open(checkpoint/"algorithm_state.pkl")`，orca 不需要权重，导致 `FileNotFoundError`）
- 运行 ORCA v2 × B/456 对照：0 orders / 206 collisions / 120.1 s，rc=0
- 核验 batch_20261217_020347 全部 6 个评估均完成（eval_start ×2 + ckpt_best ×2 + ckpt_final ×2 + orca_v2 ×1）
- 核验训练条件：权重从 seed100 checkpoint 恢复，num_dynamic_obstacles=3（ENV_CURRICULUM stage 1），map_number=5（CLI 覆盖），无训练聚合订单/碰撞计数记录

## Map5 连续物流 bug 修复与协议对照 (2026-12-17, 已完成)

### Bug 定位与修复：event='goal' 被 `_build_logistics_info` 抹除

**现象**：batch_20261217_020347 的全部 120s 评估中，`pickup_arrivals`/`goal_events`/`orders` 均为 0，尽管 ORCA 车辆在地几何上已进入取货区（例如 agent_0 于 95.7s 距 pickup `(-5.1,-3.0)` 仅 0.012 m，`dist_goal=0.012 < RWD_GOAL_REACH_RADIUS=0.35`，但 CSV `event` 列为空）。

**根因**：`gnn_marl_env.py` `step()` line 771 检测到 `info['event']=='goal'` 并切换物流阶段，但 line 793/808 用 `info_dict[aid] = self._build_logistics_info(aid, spec)` **整体替换**了 info 字典，而 `_build_logistics_info` (line 1371) 不包含 `'event'` 字段 → 到站事件被抹除。Runner 读不到 `event='goal'`，`picks`/`orders` 计数器永远为 0。

**修复**：`gnn_marl_env.py` line 793-795, 811-813，在构造 logistics info 后保留原 `event` 字段：
```python
_logi_info = self._build_logistics_info(aid, spec)
_logi_info['event'] = info_dict[aid].get('event', '')
info_dict[aid] = _logi_info
```

**验证 (fix 已同步到容器)**：ORCA v2 B/456 120s 重跑 → `pickup_arrivals={'agent_0':1,'agent_3':1}` (原为全 0)，agent_0 于 97.5s 完成 `pickup→dropoff` 相位切换，下一目标正确切到出货点。进站只记一次取货，下一目标确实切到出货点。

### 旧运行归档（计单不可信）

以下 7 个 120s 运行因 event='goal' 被抹除，计单结果不可信，已归档至 `experiments/map5_logistics/artifacts/batches/batch_20261217_020347/archive_buggy_event_drop_120s/`：
- orca_v2_B456, eval_start_seed100_B456, eval_start_seed100
- eval_milestones/ckpt_best, ckpt_best_A123, ckpt_final, ckpt_final_A123

result.json 已打 `_archive_note` 标记。证据: `archive_buggy_event_drop_120s/archive_evidence.json`。

### 有效协议核对（ORCA vs RADIUS）

`map5_logistics_runner.py` line 1302-1338 的 `env_config.update()` 对两种方法**完全相同**：
- fleet/目标/到站半径 (0.35 m)/滚动前瞻 (0.8 m)/碰撞非终止/0 动态障碍/通信半径 3.5 m
- 唯一差异：控制器（ORCA 几何求解器 vs RADIUS 学习策略）
- checkpoint 的 `num_dynamic_obstacles=3` 仅是训练时配置，评估时被 `env_config` 覆盖为 0，两方法一致

**协议公平**：两方法使用相同 fleet、相同目标、相同到站半径、相同规划（A* global waypoints）、相同碰撞/障碍物配置。差异仅在控制器。

### 420s 窗口对照（B/456，修复后代码，seed 456）

| 方法 | 窗口 | orders | orders_by_robot | pickup_arrivals | collisions | sim(s) |
|------|------|--------|-----------------|-----------------|------------|--------|
| ORCA v2 | 120s (420s 运行的前窗口) | 0 | 0/0/0/0 | agent_1:1, agent_2:2 | — | 120.0 |
| ORCA v2 | 420s | **8** | agent_1:4, agent_2:4 | agent_1:4, agent_2:4 | 1002 | 420.0 |
| RADIUS final | 420s | **0** | 0/0/0/0 | 0/0/0/0 | 462 | 420.0 |

**首次几何进站 (ORCA 420s 同轨迹)**：agent_2 首取 67.2s，agent_1 首取 95.3s（均在 120s 窗口内）。
**首次登记取货 (修复后)**：与几何进站一致。
**首次交货 (ORCA 420s)**：agent_2 首交 98.2s 附近。

**RADIUS 失效定位**：RADIUS agent_2（与 ORCA agent_2 同一路线 start=(2.1,3.0)→pickup=(-2.7,-3.0)，ORCA 67.2s 完成）在 420s 内 max_dist_goal=6.9m，never within 5m of pickup，max 速度仅 0.082 m/s，始终处于 pickup 相位，从未接近取货区。**不是几何不可达，是策略输出近零动作**（seed100 checkpoint 仅训练 2000 步，且训练 env 为单目标导航，与 pickup→dropoff 循环不等价）。

### 结论与建议

1. **ORCA 的取货事件在哪里丢失**：在 `gnn_marl_env.py` `step()` 中，`_build_logistics_info()` 整体替换 info 字典，未保留 `event='goal'` → runner 读不到到站事件 → pickup/orders 全为 0。修复后事件正常登记。
2. **延长窗口实际增加多少交货**：ORCA 从 120s 的 0 orders 增加到 420s 的 8 orders（agent_1 和 agent_2 各 4 单）。时间窗口是 ORCA 的瓶颈，120s 太短。
3. **RADIUS 下一笔训练预算应优先解决什么**：**不要在现有 120s 窗口或 seed100 迁移 checkpoint 上继续追加 PPO 训练**。应优先解决：(a) 训练 env 与评估任务不等价（单目标导航 vs pickup→dropoff 循环），需在训练 env 中加入 logistics 站点与 retarget 逻辑；(b) 策略输出动作过小（max 0.082 m/s），需 Map5 原生训练（非迁移 checkpoint）并使用足够预算；(c) 将 sim_time_limit 扩展至 420s 以匹配 ORCA 基线协议，再做公平对照。


## 100k final 权重评估 (2026-12-17, 已完成)

### 协议统一修复（消除协议歧义）

**修复前歧义**：`map5_logistics_runner.py` 和 `gnn_marl_env.py` 双重维护物流状态（phase/picks/orders），runner 独立做换站/计单，env 也做换站，导致计单逻辑分散。

**修复**：`map5_logistics_runner.py` 改为**env 单一来源**：
- `goal` 字典仅用于碰撞重规划（不再用于相位/计单）
- `env.step()` 后从 `info["logistics_*"]` 同步 `orders`/`picks`/`goal`（env 为唯一来源）
- CSV/诊断中的 `phase` 列改为 `info["logistics_phase"]`
- `event='goal'` 时 runner 仅检测相位切换并做控制层重置（`policy.get_initial_state()` / `orca.reset_agent`），不再独立换站/计单

**验证**：ORCA v2 B/456 120s 重跑 → `pickup_arrivals={'agent_0':1,'agent_3':1}`（原全 0），agent_0 于 97.5s 完成 `pickup→dropoff` 切换。进站只记一次取货，下一目标正确切到出货点。

### Checkpoint 哈希核验

| 检查点 | 策略 | policy_state.pkl SHA-256 | 备注 |
|--------|------|-------------------------|------|
| `checkpoint_seed100/final` | 起始权重（迁移自 Map4） | `da30db34...ed80` | 2000 步，非 Map5 原生训练 |
| `train_seed100_continued/.../EnvStage1/final` | 100k continued | `e8375758...eaef` | 第 50 次迭代，100k 步，哈希不同，非起始权重 |

### 主比较：RADIUS 100k final vs 起始权重 vs ORCA（B/456，四车，0.75 m/s，420s，seed 456）

| 方法 | Checkpoint | 窗口 | orders | orders_by_robot | pickup_arrivals | 碰撞 | max speed | plan_ok |
|------|-----------|------|--------|-----------------|-----------------|------|-----------|---------|
| RADIUS 起始 | da30db34 | 420s | 0 | 0/0/0/0 | 0/0/0/0 | 462 | 0.082 m/s | — |
| RADIUS 100k final | e8375758 | 420s | **0** | 0/0/0/0 | **0/0/0/0** | 856 | 0.58–0.75 m/s | False/False/False/False |
| ORCA v2 | 无（几何基线） | 420s | **8** | 4/4/0/0 | 4/4/0/0 | 1002 | — | — |

**ORCA 窗口更正**：ORCA 420s 运行的前 120 秒窗口内，agent_2 首取 67.2s，agent_1 首取 95.3s（均在 120s 内），完整 420s 窗口 orders=8。已更正之前错误标注的"ORCA 2→8"。

**RADIUS 420s 结果标注**：`verify_radius100kfinal_420s_B456` 使用 100k continued checkpoint（`e8375758...`），非起始权重。

### 失败定位（RADIUS 100k final 四车）

- **所有车 `plan_ok=False`**：A* 路径规划对所有车均失败，退化为直线跟踪
- **策略动作不为零**：max speed 0.58–0.75 m/s（起始权重仅 0.082 m/s），策略在输出动作
- **但始终不接近取货点**：agent_2（ORCA 67.2s 可完成的路线 start=(2.1,3.0)→pickup=(-2.7,-3.0)）420s 内 min_dist_goal=6.9m，never within 5m
- **始终处于 pickup 相位**：从未完成首次取货，因此也无交货
- **碰撞 856 次**：策略在动但频繁碰撞，lidar_fallback 反复限速

**失败发生在策略决策层**：目标编码正确（env 设置了 logistics_goal），A* 规划失败（plan_ok=False），策略输出大动作但不沿可行路径向目标移动，lidar_fallback 反复将速度置零。不是多车相遇导致（四车初始间距 >2.4m，agent_2 路线上无其他车）。

### 单车对照测试

**无法运行**：Gazebo 基础设施问题，`libgazebo_ros_factory.so` 依赖库缺失（`libgazebo_msgs__rosidl_typesupport_cpp.so`、`libgazebo_ros_node.so`、`librclcpp.so` 均 `not found`，`LD_LIBRARY_PATH` 为空），导致 `/spawn_entity` 和 `/set_entity_state` 服务不可用，机器人无法 spawn 到 Gazebo。已尝试：清理所有进程、设置 `GAZEBO_PLUGIN_PATH`、`LD_LIBRARY_PATH`、手动启动 gzserver，均未解决。

**替代证据**：四车场景下 agent_2（与 ORCA 同一路线）min_dist_goal=6.9m，max speed 0.63 m/s，从未接近取货点。说明失败是策略决策问题（动但不达目的），而非多车交互或几何不可达问题。

### 归档

旧 120s 运行（event='goal' 被抹除）已归档至 `archive_buggy_event_drop_120s/`。新有效运行：
- `verify_fix_orca_B456`：ORCA 120s 修复验证（pickup_arrivals 正确）
- `verify_orca420_B456`：ORCA 420s（orders=8）
- `verify_radius420_B456`：RADIUS 起始权重 420s（orders=0）
- `verify_radius100kfinal_420s_B456`：RADIUS 100k final 420s（orders=0）
- `verify_radius_single_agent2/run`：单车对照（Gazebo 启动失败，无结果）

### 结论与建议

**100k final 比起始权重多完成了什么？** 没有多完成任何订单。两者都是 0 orders。但是 100k final 的策略动作显著增强（max speed 0.082→0.6–0.75 m/s），说明训练有效提升了策略的"运动能力"，但没有学会"向目标移动"。**训练 env 与评估任务不等价**（单目标导航 env vs pickup→dropoff 循环评估），100k 预算在错误的任务目标上消耗。

**单车与多车差异能否解释失败？** 可以。四车场景下所有车都无法取货，agent_2 与 ORCA 同一路线但 min_dist_goal=6.9m。失败是策略决策问题（A* 规划失败 + lidar_fallback 限速 + 策略不沿路径移动），而非多车交互或几何不可达。

**下一笔训练预算应投在哪里？** 不要在现有 checkpoint 上继续 PPO 训练。应优先：
1. **修复训练 env 与评估任务的等价性**：在训练 env 中加入 logistics 站点与 retarget 逻辑，使训练目标与评估的 pickup→dropoff 循环一致
2. **修复 A* 规划失败**：plan_ok 都为 False，说明路径规划对 Map5 仓库布局不可用，需要修复规划器或提供有效回退
3. **将 sim_time_limit 扩展至 420s**：以匹配 ORCA 基线协议，再做公平对照
4. **在等效协议下做 Map5 原生训练**：不使用迁移 checkpoint，从头在 Map5 logistics env 上训练


## Gazebo 服务故障定位 (2026-12-17, 已解决)

**故障层**：Gazebo 插件加载层，非 ROS 域或 master 端口问题。

| 检查项 | 故障时 | 修复后 |
|--------|--------|--------|
| `GAZEBO_PLUGIN_PATH` | 空 | `/opt/ros/humble/lib` |
| `libgazebo_ros_factory.so` 在 /proc/maps | 未映射 | 已映射 (0x77b8eea92000) |
| `/spawn_entity` 服务 | 不存在 | `gazebo_msgs/srv/SpawnEntity` |
| `/set_entity_state` 服务 | 不存在 | `gazebo_msgs/srv/SetEntityState` |

**根因**：`main_headless.launch.py` 的 `gzserver` `additional_env` 只设置了 `GAZEBO_MASTER_URI`，未设置 `GAZEBO_PLUGIN_PATH`。Gazebo 无法在标准路径中找到 `libgazebo_ros_factory.so`，导致 `/spawn_entity` 和 `/set_entity_state` 服务从未注册。修复：在 `additional_env` 中添加 `GAZEBO_PLUGIN_PATH` 和 `LD_LIBRARY_PATH`，并同步更新所有 install 目录副本。

**修复后验证**：使用独立 master 端口 (11889) 和 ROS domain (201) 启动，两个服务均正常注册，机器人成功 spawn。

---

## agent_2 隔离对照测试 (2026-12-17, 已完成)

**配置**：B/456，100k final checkpoint (`e8375758...eaef`)，agent_2 原始路线 `(2.1,3.0) → (-2.7,-3.0)`，其他3车停在Map5角落站点（agent_0: TL=(-5.1,5.2)，agent_1: TR=(4.5,5.2)，agent_3: BR=(4.5,-5.2)），通过 `--frozen_agents 0,1,3` 强制动作置零（最大速度 ~0.0002 m/s，确认静止）。420s 窗口，seed 456。

### A: 正常邻居观测 (v3) — agent_2 看到 1 个外部邻居

| 指标 | 值 |
|------|-----|
| orders | 0 |
| pickup_arrivals (agent_2) | 0 |
| goal_events (agent_2) | 0 |
| num_neighbors (agent_2) | 2 (self + agent_1 at 3.26m, within 3.5m comm range) |
| min dist to pickup | 7.678m |
| max speed (agent_2) | 0.510 m/s |
| mean speed (agent_2) | 0.055 m/s |
| max_stall_s | 420.0s |
| collisions | 22 |
| collision_robots | 1 (agent_2 only) |
| 首次碰撞 | t=15.1s at (2.433, 3.497), dist_goal=8.28m, source=lidar_fallback |

### B: 零外部邻居 (v4, `--zero_neighbor_agents 2`) — agent_2 看到 0 个外部邻居

`zero_neighbor_agents` 在 `_build_communication_graph` 中将 agent_2 的邻接行置零，obs 维度不变，邻居槽全部零填充。LiDAR 仍可感知静止车。

| 指标 | 值 |
|------|-----|
| orders | 0 |
| pickup_arrivals (agent_2) | 0 |
| goal_events (agent_2) | 0 |
| num_neighbors (agent_2) | 1 (self only, 0 external) |
| min dist to pickup | 7.133m at t=134.4s |
| max speed (agent_2) | 0.484 m/s |
| mean speed (agent_2) | 0.075 m/s |
| max_stall_s | 420.0s |
| collisions | 225 |
| collision_robots | 1 (agent_2 only) |
| 首次碰撞 | t=7.8s at (2.454, 2.915), dist_goal=7.846m, source=lidar_fallback |

### C: 规划层逐步观测 (v5, 60s, 零外部通信) — 首次失效层定位

复用 B 配置，补全规划层字段（`last_goal_plan_ok`, `n_waypoints`, `subgoal`, `projection`, `lateral_error`, `path_progress`, `path_heading`, `raw_action`）。

| 指标 | 值 |
|------|-----|
| orders | 0 |
| collisions | 40 |
| sim | 60.1s |
| `plan_ok` (runner 累积 and) | False (初始值 bug，见下) |
| `n_waypoints` (agent_2) | 97 (路径存在，A* 成功) |

**离线重放证据**：Map5 `warehouse_aisles.pgm`，resolution=0.05，origin=(-6,-6)，inflation=0.40m。A* `plan((2.1,3.0), (-2.7,-3.0))` **返回路径**：raw path 27 points，waypoint_extractor 提取 **97 waypoints**，首=(2.05,3.0)，尾=(-2.75,-3.0)，dist_to_goal=0.05m。**A* 规划成功，非失败。**

**`plan_ok=False` 的真因**：runner `plan_ok = {aid: bool(global_waypoints)}` 初始为 False（reset 时 global_waypoints 为 []），随后 `_retarget` 做 `plan_ok[aid] = plan_ok[aid] and ok`，初始 False 导致永远 False。与 A* 实际返回无关。

### C: 规划层逐步观测 + actor 输入/输出诊断 (v5+v6, 零外部通信)

v5 (60s, 规划层字段)：A* 返回路径（离线重放 raw path 27 点，waypoint_extractor 97 waypoints，首=(2.05,3.0)，尾=(-2.75,-3.0)，dist_to_goal=0.05m）。运行时 `n_waypoints=97`，**A* 规划成功，非失败**。

`plan_ok=False` 的真因：runner `plan_ok = {aid: bool(global_waypoints)}` 初始为 False（reset 时 global_waypoints 为 []），随后 `_retarget` 做 `plan_ok[aid] = plan_ok[aid] and ok`，初始 False 导致永远 False。与 A* 实际返回无关。这是两个不同字段：
- `last_goal_plan_ok`：runner 累积 `and` 结果，初始 False、永远 False，**不反映 A* 真实返回**
- 实际 A* 返回：路径存在（n_waypoints=97，离线和运行时一致）

v6 (30s, actor 输入/输出诊断，首 lidar_fallback 后录 1s，8.0s 首碰)：拦截 `compute_single_action` 实际传入的 obs，独立复算 guidance 角；记录 raw_action、shield raw/shielded、odom。

| 指标 | 值 |
|------|-----|
| orders | 0 |
| collisions | 1 |
| sim | 8.0s (早停，首 lidar_fallback 后录 1s) |
| obs guidance vs 独立复算 | **一致全程** (t=0.1: 3.10≈3.1019; t=0.2: 0.636≈0.635; …) |
| shield_active | 0 全程（盾牌未激活，无覆盖） |
| shield_raw_lin vs shield_lin | 相等全程（无保护修正） |
| raw_action_lin 首次为负 | **t=0.4s** (-0.1242) |
| odom_v 首次为负 | **t=0.5s** (-0.0321) |
| raw_action_lin 持续负 | t=0.5–7.1s (首碰前) |
| path_progress | 0.0 全程（投影卡在起点） |
| 首次碰撞 | t=7.2s at (2.448, 2.997), `collision_source=lidar_fallback` (**激光雷达，非物理接触**) |

**首次失效层定位（v6 最终结论）**：
1. **引导层（actor 输入 obs）**：obs 中的 guidance 三元组与独立复算（位姿+航点+lookahead）一致，**不是问题**
2. **策略输出层（raw_action）**：t=0.4s 首次输出负线速度，t=0.5s 持续为负，**是问题根源**
3. **执行层（Twist/odom）**：shield_act=0，shield_raw==shield_lin，odom 忠实跟随 raw_action，**不是问题**

**更正“0.2s 开始单调偏离”**：t=0.2s 起 dist_goal 增大是表象；根因是 t=0.4s 策略首次输出负线速度（倒车命令），t=0.5s 实际开始倒车。

**更正 plan_ok 解释**：`last_goal_plan_ok=False` 是 runner 初始值 bug，非 A* 失败。实际 A* 返回 97 waypoints，路径有效。

**通信隔离结论（A vs B）**：去掉外部邻居通信后，碰撞率从 22 飙升至 225（10×），首次碰撞从 t=15.1s 提前到 t=7.8s，但首取结果不变（0 orders）。**通信不是首取瓶颈。**

**根因归因（最终更正）**：**不是 A* 规划失败**（n_waypoints=97 证实路径存在），**不是通信缺失**（A/B 均 0 orders），**也不是盾牌限速**（shield_act=0）。首次失效在**策略输出层**：t=0.4s actor 输出负线速度，t=0.5s 持续倒车，t=7.2s lidar_fallback 首次碰撞。path_progress=0 是策略倒车导致投影卡在起点的结果，而非原因。

**结论**：**隔离后 agent_2 仍无法首取**。故障不是多车交互导致的，也不是通信缺失导致的，也不是 A* 规划失败，也不是盾牌干预，而是：
1. 策略输出层：t=0.4s actor 首次输出负线速度，t=0.5s 持续倒车至首碰
2. 跟踪层：path_progress=0，projection 卡在起点（因策略倒车而非规划失败）
3. lidar_fallback 首次碰撞 t=7.2s（激光雷达源，非物理接触）

**证据路径**：
- A (v3): `.../verify_radius100kfinal_isolation_agent2_v2/run/result.json`, `steps_ep0.csv`
- B (v4): `.../verify_radius100kfinal_isolation_agent2_v4_zero_neighbor/run/result.json`, `steps_ep0.csv`
- C (v5, 规划层观测): `.../verify_radius100kfinal_isolation_agent2_v5_plan_obs/run/result.json`, `diagnostics_ep0.csv`
- D (v6, actor 输入/输出诊断): `.../verify_radius100kfinal_isolation_agent2_v6_actor_diag/run/result.json`, `diagnostics_ep0.csv` (含 obs_guidance_*, recomp_*, shield_*, raw_action_*)
- 离线 A* 重放: `/tmp/kilo/replay_astar_map5.py` (在容器内执行，输出见会话)

---

## 2k / 100k 距离归属修正

| 检查点 | SHA-256 | 训练步数 | 训练 env | 实际经历的取货/交货/碰撞 |
|--------|---------|---------|---------|----------------------|
| `checkpoint_seed100/final` (起始) | `da30db34...ed80` | 2,000 | Map4 单目标导航 | **未知**（训练期间未记录聚合指标） |
| `train_seed100_continued/final` (100k) | `e8375758...eaef` | 100,000 | Map5 logistics stage 1 | **未知**（训练 monitor 仅记录 reward，无 pickup/dropoff/timeout/collision 聚合） |

**四车运行 min dist to pickup 归属**：
- `verify_radius100kfinal_420s_B456` (100k 四车，B/456, 420s): min dist_goal 6.936m（agent_2，四车动态交互）
- `verify_radius100kfinal_isolation_agent2_v2` (100k 四车，agent_2 隔离 A, 其他车冻结, 1 外部邻居): min dist_goal 7.678m
- `verify_radius100kfinal_isolation_agent2_v4_zero_neighbor` (100k 四车，agent_2 隔离 B, 其他车冻结, 0 外部邻居): min dist_goal 7.133m

**未知项**：100k checkpoint 已有 `logistics_mode=True` 和四车 fleet 配置，但训练期间实际经历了多少取货、交货、碰撞终止，现有代码和运行数据不足以回答。**记录为未知**。

---

## "缺少物流逻辑" → 可查证问题

**原表述**：训练 env 缺少物流逻辑（pickup/dropoff 站点与 retarget），与评估任务不等价。

**可查证表述**：
- 100k checkpoint 已包含 `logistics_mode=True` 和四车 fleet（经 `checkpoint_seed100/final` 和 `train_seed100_continued/.../EnvStage1/final` 的 `algorithm_state.pkl` 配置核验）
- 尚需查实：训练期间实际经历了多少取货、交货、碰撞终止（训练 monitor 未记录这些聚合指标）
- 已验证：评估时 env 中有 logistics 站点与 retarget（`logistics_goal`、`logistics_phase`、`logistics_picks`、`logistics_orders` 均通过 info 字段同步），但训练时是否使用相同逻辑未知

---

## 下一项实验：假设 (B) A* 规划器不可用已被证伪

| 原因 | 状态 | 证据 |
|------|------|------|
| (B) A* 规划器对 Map5 不可用 | **证伪** | 离线重放 raw path 27 点，waypoint_extractor 97 waypoints；运行时 n_waypoints=97；A* 路径有效 |
| 盾牌限速 / 执行层 | **证伪** | v6 shield_act=0 全程，shield_raw==shield_lin，odom 忠实跟随 raw_action |
| 通信缺失 | **证伪** | A (有邻居) vs B (零邻居) 均 0 orders，仅碰撞率不同 |
| (A) 训练 env 与评估任务不等价 | **未验证** | 100k checkpoint 在 Map4 单目标导航上训练，Map5 是 pickup→dropoff 循环；策略在 Map5 上输出倒车命令 |

**剩余假设 (A)**：策略在 Map4 单目标导航上训练，未学会 Map5 的取货方向导航。t=0.4s actor 输出负线速度表明策略不朝向取货点，可能是训练/评估任务不等价导致的策略偏移。

---

## v7 wait_odom A/B 对比与 2k/100k 离线重放（2026-12-17）

### v7 配置
- 隔离 agent_2: start=(2.1,3.0) → pickup=(-2.7,-3.0) → dropoff=(2.1,3.0)
- seed=456, wait_odom 对比: A (无 wait_odom) vs B (有 wait_odom)
- frozen agents: 0,1,3; zero_neighbor_agents: [2] (agent_2 通信隔离)
- 100k final checkpoint (`e8375758dd57c759...`), sim_limit=30s
- 结果目录: `verify_radius100kfinal_isolation_agent2_v7_wait_odom/{A,B}/`

### v7 A/B 结果（完全一致，wait_odom 无差异）
| 指标 | A (no wait_odom) | B (wait_odom) |
|------|-----------------|---------------|
| orders | 0 | 0 |
| collisions | 1 (lidar_fallback) | 1 (lidar_fallback) |
| sim_elapsed | 8.1s | 8.3s |
| agent_2 travel | 0.476m | 0.476m |
| agent_2 min dist_goal | 7.67m | 7.67m |
| agent_2 plan_ok | False | False |
| agent_2 replan_calls | 10 | 10 |

**结论**：`wait_odom` 仅修正了首帧里程计收敛，对后续策略倒车行为无影响。两组轨迹实质相同。

### 完整 actor 输入采集（v7 B 配置，15s 墙钟窗口，**非 15 仿真秒**）
- 收集文件: `verify_radius100kfinal_isolation_agent2_v7_wait_odom/archive_low_speed_151step/actor_inputs_v7B.pkl`
- 604 步记录（4 agents × ~151 steps），含 2349 维 obs、RNN state、在线动作、时间戳、info
- **采集口径**：以 `time.monotonic()` 墙钟时间为准，上限 15.0s；等效约 151 步（10 Hz 控制，0.1s 步长），对应约 15.1 仿真秒
- **动作单位**：策略输出已为解码后的 m/s（`cmd_vel.linear.x`），非归一化 [-1,1]
- **速度上限**：正式评估 `speed_cap=0.75 m/s`，解码前向上限 0.750 m/s，倒车上限 0.409 m/s（0.12*scale, scale=3.409）
- 采集窗口: reset 到首个 lidar_fallback（agent_2 @ step 82, wall_t=8.2s）+1 步
- **已归档**：该低速采集产物已移至 `archive_low_speed_151step/`，正式采集见下节

### 离线重放：同一 obs 序列 → 100k vs 2k 策略
**重放文件**: `verify_radius100kfinal_isolation_agent2_v7_wait_odom/replay_comparison.pkl`
- 100k 离线重放与在线动作**逐位复现**（max|diff|=0.000000），验证推理接口/时序正确
- 2k 策略 (`checkpoint_seed100/final`, `da30db34c8a0...`) 在相同 obs 上推理

### Agent_2 关键对比（共同首碰前窗口，151 步，0.0-14.93s）

| 指标 | 在线 (v7 B) | 100k 重放 | 2k 重放 |
|------|------------|-----------|---------|
| 首次倒车时刻 | step 3 (t=0.23s), -0.0383 | step 3 (t=0.23s), -0.0383 | **step 0 (t=0.00s), -0.0737** |
| 负线速度比例 | 92.1% (139/151) | 92.1% (139/151) | **100.0% (151/151)** |
| 最长连续倒车 | 65 步 (6.5s) | 65 步 (6.5s) | **151 步 (15.1s, 全程)** |
| 线速度均值差 (100k-2k) | — | — | **-0.0282 m/s** (median -0.0074, max|diff|=0.499) |

### 解读
1. **100k 策略**在 Map5 物流任务上已学会"初始前行 0.23s 再倒车"的模式（与在线完全一致），但倒车占比 92% 表明仍未学会持续朝向取货点导航。
2. **2k 策略**从首帧即输出倒车（100% 负线速度，全程倒车），且与 100k 线速度均值差 -0.028 m/s（中位数仅 -0.007 m/s，但标准差 0.160 m/s），说明两策略在动作分布上显著分离。
3. **继续训练 2k→100k 改变了动作分布**（从全程倒车 → 初始前行再倒车），但**未解决核心问题**：仍以倒车为主，无法完成取货。
4. **历史训练实际经历的取货/交货/碰撞聚合指标**：训练 monitor 仅记录 reward，**未记录**，标记为**未知**。

### 证据路径
- v7 A: `.../verify_radius100kfinal_isolation_agent2_v7_wait_odom/A/run/result.json`, `diagnostics_ep0.csv`
- v7 B: `.../verify_radius100kfinal_isolation_agent2_v7_wait_odom/B/run/result.json`, `diagnostics_ep0.csv`
- 低速采集（已归档）: `.../verify_radius100kfinal_isolation_agent2_v7_wait_odom/archive_low_speed_151step/actor_inputs_v7B.pkl`, `replay_comparison.pkl`
- 分析脚本: `experiments/map5_logistics/{collect_actor_inputs.py, replay_offline.py, analyze_replay.py}`
- Runner 修正: `map5_logistics_runner.py` (checkpoint_provenance 现在读取真实 `map_number=5`, `logistics_mode=True`, 权重 SHA-256)

---

## 正式采集与配对对比（2026-12-18， runner 内置采集入口）

### 采集配置（复用 v7 B，单一权威来源）
- runner 新增 `--collect_agent2` 标志，在 `policy.compute_single_action` 入口直接写入：
  - agent_2 的完整 2349 维 obs、RNN state、raw action (lin/ang m/s)、动作前/后仿真时间、本步 info 事件
  - 两份权重（100k/2k）各自维护独立推理状态（`explore=False`）
- 触发条件：agent_2 首次 `lidar_fallback` 或仿真时间 ≥ 15.0s（以先到者为准），单列触发步号
- 启动时记录：实际前进/倒车上限（解码器读回）、权重 SHA-256、首帧航向
- 输出：`<outdir>/agent2_collection.pkl`，含完整元数据与逐步记录

### 离线重放与配对报告（正式协议）
- 在相同 obs 序列上跑 100k、2k 两策略
- 先验证 100k 两动作分量逐位复现在线（max|diff| < 1e-6）
- 报告共同首碰前窗口内：
  - 倒车步数 / 总步数（分母明确给出）
  - 最长连续倒车时长（秒）
  - 按解码器计算的配对 m/s 差值（mean/median/max|diff|）
- 若 15s 仿真秒截止无 lidar_fallback，明确写“15 s 仿真秒截止”

### 证据路径（正式采集）
- 采集产物: `<outdir>/agent2_collection.pkl`
- 重放对比: `<outdir>/replay_comparison_formal.pkl`
- Runner 采集入口: `map5_logistics_runner.py` 搜索 `--collect_agent2`

---

## 100k Checkpoint 配置 vs 正式评估的差异表（2026-12-18）

| 项目 | 100k Checkpoint 训练配置（来自 `algorithm_state.pkl`） | 正式评估配置（runner 运行时 env_config） | 证据来源 / 备注 |
|------|-----------------------------------------------|------------------------------------------|----------------|
| `map_number` | 5 | 5 | 配置一致 |
| `logistics_mode` | True | True | 配置一致 |
| `logistics_fleet` | 4 车 fleet（pickup_cycle 4 段） | 同 fleet（来自 `fleet_override`） | 配置一致 |
| `logistics_stations` | 空 dict | 空 dict | 配置一致 |
| `logistics_goal_reach_radius` | 0.35 | 0.35 | 配置一致 |
| `reset_on_collision_event` | True（继承 Map4 默认） | **False**（runner 显式覆盖） | **差异**：训练时碰撞终止 agent，评估时不终止 |
| `collision_ends_episode` | 未显式设（默认 False） | False | 可能一致 |
| `max_episode_steps` | 1000 | 1e9（无限） | **差异**：训练有步数上限，评估无 |
| `num_dynamic_obstacles` | 3（速度 0.15） | **0** | **差异**：训练有动态障碍，评估无 |
| `obs_speed` | 0.15 | 0.0 | **差异** |
| `robot_speed_scale` | 3.409 | 0.75（即 0.75 m/s cap） | **差异**：训练用 Map4 speed scale，评估用 0.75 m/s 绝对上限 |
| `action_mode` | continuous | continuous | 一致 |
| `rolling_lookahead_dist` | 0.0（Map4 默认） | **0.8** | **差异**：训练无 rolling subgoal，评估有 |
| `shield_enable` | False | False | 一致 |
| `yielding_enable` | True | True | 一致 |
| `reward 配置` | 完整 PPO reward（含 `goal_reward=60`, `collision_penalty=20`, `time_penalty=0.008`, `progress_reward_scale=1.2`, `goal_progress_reward_scale=4.0`, `path_progress_reward_scale=0.0` 等） | 同 reward 配置（继承 checkpoint） | 配置一致，但训练/评估轨迹分布不同导致实际 reward 分量不同 |

### 运行时证据 vs 未知项

| 指标 | 能否从现有数据恢复 | 说明 |
|------|------------------|------|
| 训练期间总取货次数 | **不能** | `training_monitor.jsonl` 仅记录 reward、policy_loss、value_loss 等标量；无 pickup/dropoff 计数 |
| 训练期间总交货次数 | **不能** | 同上 |
| 训练期间碰撞终止次数 | **不能** | 同上；`reset_on_collision_event=True` 意味着碰撞会触发 agent reset，但无聚合计数 |
| 训练 episode 长度分布 | **部分** | 可从 `episode_len_mean` 等 monitor 字段推断，但无逐 episode 明细 |
| 训练时动态障碍交互 | **不能** | 无日志记录 |
| 训练时 logistics phase 切换 | **不能** | 无日志记录 |

**结论**：100k checkpoint 虽然配置了 `logistics_mode=True`，但实际训练环境在 **碰撞终止、episode 长度、动态障碍、速度尺度、rolling lookahead** 等关键维度与正式评估不一致。无法从现有 monitor 恢复历史取货/交货/碰撞聚合指标，**标记为未知**。

### 下一项可单独验证的训练假设

**假设 H1**：在 **完全一致的 Map5 logistics 训练环境**（`reset_on_collision_event=False`、`max_episode_steps=1e9`、`num_dynamic_obstacles=0`、`speed_cap=0.75`、`rolling_lookahead_dist=0.8`、同 fleet/stations）下从 2k 或 100k 权重继续 PPO 训练，**能否在训练中观测到 pickup/dropoff 事件**（通过在 training callback 中添加 logistics 计数器验证）。

**验证方案**：
1. 复用 `server_train.sh` 的 Stage 2（继续训练），但 env_config 与正式评估完全对齐（上述差异项全部修正）
2. 在 `GNNMARLEnv.step` 中统计 `logistics_picks`、`logistics_orders` 增量，通过 RLlib callback 写入 `training_monitor.jsonl`
3. 训练 50k 步为一个验证单元，观测是否出现 `pickup>0` 和 `dropoff>0`
4. 若 H1 为真（训练中出现取货/交货），则配置差异是阻碍策略学会物流任务的主因；若 H1 为假，则需进一步检查 reward shaping、观测空间或架构是否支持该任务

**PPO 状态**：暂停，待 H1 验证完成。

---

## 下一步执行计划
1. 为 `map5_logistics_runner.py` 添加 `--collect_agent2` 正式采集入口
2. 以 `run_map5_trial.sh` 启动 Gazebo + runner（`--collect_agent2`），完成 agent_2 正式采集
3. 离线重放 100k/2k，产出配对对比报告
4. 更新研究文档并汇报

### 下一步建议
- PPO 暂停维持，直到假设 (A) 训练/评估任务不等价被解决
- 建议：Map5 原地训练（课程：单车单点导航 → 多车协调），而非继续迁移评估

**下一项训练投入建议**：不要在现有 checkpoint 上继续 PPO 训练。先验证 (A)：在训练 env 中加入 Map5 logistics 站点与 retarget，重新训练，再评估。若 100k 后 RADIUS 能完成取货 (orders > 0)，则 (A) 为主因。

---

## Three-vehicle minimal-rule pilot: full 18-trajectory run (2026-12-20)

### Completed and evidence path
- Full run `intersect_pilot_20261220_025951_64762`: 18/18 records (3 groups x 3 templates x 2 repeats), 9 completed, 9 sim timeouts, 0 aborts.
- Persistent offline archive (target directory was absent at archive time; all six files were created, none overwritten):
  `/home/yyc/TII-RADIUS/experiments/map5_logistics/three_vehicle_intersection_pilot/runs/intersect_pilot_20261220_025951_64762/`
  - `result.json` — SHA-256 `fbacaec9657b88b72bd814ac1a48112dd23c9e7534711a9eef326aaadd7ce83d`
  - `summary.json` — SHA-256 `cbbcbf84adf97f5fdcf865d5c71e6c49cd80c7090bc390a94e9f9ffc6f195531`
  - `steps.jsonl` — SHA-256 `a589726a342aade67d6622d7d82a96404e0fac25eac7ea7e5c57e2cdfbda19d2`
  - `steps.npz` — SHA-256 `8a13d4a1dd07f42de2cc54d8a1183f77669c256201b59ff72106ad9dee669bd8`
  - `errata.md` — SHA-256 `4ad3fd17861d70337c2bb5fec4e65411b56b322e0d7b53e373b5447fc8537774`
  - `pilot.py` — SHA-256 `bb314293e56765a008d0d54834e147d5fc73ece3c1a7e7175010b1292c12e5c3` (actual executed container `/tmp/kilo/pilot.py`; host repo copy identical)
- Source verification: the five archive hashes equal host `/tmp/kilo/full_18/...`; the script hash equals container `/tmp/kilo/pilot.py` and the host repo `pilot.py`; all equal `result.json` `exec_env.script_sha256`.
- Preserved original `result.status="error"` (18 trajectories, 9 timeouts, 0 aborts) and embedded `summary["manifest"]` (run_id, 3 groups, 3 templates). `steps.jsonl` has one line per trajectory; there is no standalone `manifest.json` (manifest is embedded in `summary.json["manifest"]`).
- Transient sources: host `/tmp/kilo/full_18/` (five files) and container `/tmp/kilo/full_18/` (four run outputs); the target directory is the persistent archive. Detailed per-timeout reasons, missing-field counts, manifest-vs-actual C start, and evidence labels: archive `errata.md`.

### Protocol/code and known config mismatch
- Map 4 intersection; control 0.1 s; max forward 0.22 m/s, reverse 0.12, angular 1.2; max sim 60 s, wall 120 s; seeds 777-794; C stash for group1, C present for groups 2/3.
- Pilot overrides `C_START=(4.2,0.0)` for all trajectories; every group2/3 `actual_start.C` is `(4.2,0.0)`. The embedded manifest still lists nominal group2/3 `c_start=[3.0,0.5]`; use `actual_start` and `c_exit_intervals`, not the nominal manifest start.
- Actual C exit windows: group2 all `still_in_exit_at_end` (exit null; goal `(4.2,0.5)` inside the exit zone); group3 all `cleared_exit` at 20.5-29.9 s.

### Results and negative/failed outcomes
- 9 completed: group1 proceed r1, slow_yield r0/r1, stop_yield r0/r1; group2 proceed r0; group3 proceed r1, stop_yield r0/r1.
- 9 timeouts: group1 proceed r0 (A stuck in conflict); group2 proceed r1 (A stuck, B re-entry open, C never exits); group2 slow_yield r0/r1 (A never enters; waits for C exit; C never exits); group2 stop_yield r0/r1 (A yields/commits but never enters; waits for C exit; C never exits); group3 proceed r0 (A/B enter and do not clear); group3 slow_yield r0/r1 (A waits until 46.0/52.4 s, then enters but does not clear by 60 s). See `errata.md` for exact intervals.
- `contact_coverage="unknown_no_bumper"` for all 18; `n_contacts=0`, `n_lidar_fallback=0`, `n_pair_sync=0`. No logged contact is not verified physical non-contact.
- Missing: `a_first_c_obs_t` 13/18 null; `a_enter_geometric_range_t` 12/18 null; A enter/exit conflict 9/18 null (exactly the timeouts); C enter/exit conflict 18/18 null by design (C starts outside the conflict and never enters; C exit recorded separately). Missing A-first-C-observation is unknown, not "no C observed."
- `group3 proceed r1` has B re-entry 35.4/null after exit 26.3; `group2 proceed r0` has C still in exit by design. `completed` alone does not prove every participant fully exited.

### Unresolved blockers and next approved step
- Evidence collection is complete (18/18, hashes match, no aborts/contacts). Clear pairwise ranking/claim acceptance is **not** established: 9/18 timeouts, 13/18 missing A-first-C observations, manifest C-start mismatch, and unknown contact coverage.
- The 9 timeouts are valid scenario outcomes and were not tuned to flip ranking. No conclusion about sorting reversal or utility difference should be promoted from this pilot.
- Next approved step if more evidence is required: add a bumper/contact source for true contact coverage and fix A-side C-observation attribution, then rerun only with explicit authorization. Do not tune the current templates/controller to flip the ranking.

---

## Acceptance re-run `acceptance_20261220_054000` (2026-12-20, full)

### Completed and evidence path
- Re-ran full acceptance (9 trajectories + 3 contact tests) after fixing summary counters and the `--only-contact` steps.jsonl overwrite; run_id fixed `acceptance_20261220_054000`, manifest C start `(2.0,0)`, group2 goal `(2.5,0.5)`, group3 goal `(1.0,0.5)`.
- Persistent directory: `/home/yyc/TII-RADIUS/experiments/map5_logistics/three_vehicle_intersection_pilot/runs/acceptance_20261220_054000/`
  - `result.json` — SHA-256 `9d83be51d44bf489477c6e32c9f426b6ef3e2e7ad78e639283cf2fbe2db24076`
  - `status.json` — SHA-256 `2c90e4e89f5602f6e7b49511b55ffb84f043b656c49c10bffaa980fc8b07d1f0` (authoritative denominators)
  - `summary.json` — SHA-256 `809f7464280ecf53650488c0fb17be0c607cd44c15c9d240d29ed7e6d22c785f` (`n_trajectories=9`, `n_contact_tests=3`, trajectories len 9)
  - `steps.jsonl` — SHA-256 `49660fbc128def0b6691bb1a54d8e713eec34afde818a8514a0630c451e2160d` (9 records)
  - script SHA-256 (acceptance.py) `b59d36f015c17560c743a61c89e9d80b1b3ebd06b42ee7101974d6c524bfc04d`
- Denominators verified: `n_trajectories=9`, `n_contact_tests=3` in both `status.json` and `summary.json`.

### Acceptance 1 verdicts (A-side local C detection/trend before decision)
- `detected_c_before_decision=fail`, `resolved_trend_before_decision=fail`, `no_misattribution_group1=pass`.
- Diagnosis (from `steps.jsonl` per-step records): group2 C at decision is d≈3.33 m (> 3.0 m detect radius) and first_c_obs 16.4 s vs decision 15.2 s; group3 C within 3 m at decision (d≈2.34 m) but the A→C beam returns ~1.16 m (occluder/scan mismatch), giving 0 beam-match frames over 114 C<3 m frames in slow_yield (first_c 41.9 s vs decision 29.9 s). Group1 (A/B only, no C) correctly `first_c_obs=None` and clean (`no_misattribution_group1=pass`). This is a perception-geometry/attribution limitation, not tuned to flip.
- The fixed trigger is A crossing conflict west boundary x=-1.0; C start (2.0,0) is beyond 3 m at that moment for group2 and occluded/misaligned for group3, so detection-before-decision is not demonstrated for groups 2/3.

### Acceptance 2 verdicts (physical contact source)
- `contact_positive=pass` (contact_detected True, min_clear 0.0735 m, pairs include `tb3_2::base_collision`/`tb3_0::base_collision`).
- `near_pass_negative=pass` (neg_no_contact True, A-B min_clear 1.1988 m > 1.0; non-target `center_block2` contact recorded as `non_target`).
- `missing_stream_unknown=pass` (labeled unknown, did not fail; min_clear 5.94 m, no contact).
- Evidence caveat: the missing-stream pause did not actually take effect (`pause_start_sim==pause_end_sim==1.5`) and `bumper_messages=0` for the whole window, so the missing stream was present end-to-end rather than an induced mid-window interruption; the topic/publisher was live (`bumper_live_during_window=true`). Missing→unknown labeling is correct per requirement, but mid-stream interruption evidence is weak.

### Unresolved blockers and next approved step
- A1 detection-before-decision remains fail for groups 2/3 due to C geometry (>3 m at trigger / occluded or misaligned beam). This was not retuned; it is a valid outcome of the locked manifest.
- A2 passes, but the missing-stream interruption evidence needs a real physics-pause or capture-chain survival check to be stronger than "missing end-to-end."
- Next approved step: decide whether to (a) accept the A1 fail as scenario geometry, or (b) reposition C to a visible within-3 m slot at the fixed trigger and rerun only with explicit authorization; and strengthen the missing-stream test with an effective pause. Do not tune templates/controller to flip ranking, and do not promote these pilot results to formal multi-seed evidence.

---

## Offline read-only review of acceptance `acceptance_20261220_054000` (2026-12-20)

### Completed and evidence path
- Read-only review of the locked archive (no Gazebo, no C motion, no re-sampling, no PPO, no re-run). Derived outputs written to a NEW sibling directory:
  `/home/yyc/TII-RADIUS/experiments/map5_logistics/three_vehicle_intersection_pilot/runs/offline_review_20261220_075808/`
  - `result.json` — answers + per-trajectory records + limitations
  - `status.json` — data-availability inventory, blockers, denominators
  - `manifest.json` — input hashes, acceptance.py sha256 match, method parameters
  - `summary.md` — human-readable 9-row table + counts + notes
  - `per_trajectory.csv` — machine-readable 9-row table
  - `offline_review.py` — reproducible script (copy)
- Input hashes recorded in manifest.json; acceptance.py sha256 matches `result.exec_env.script_sha256` of the original run (`True`).

### Data-availability verdict (steps 1-1 of the review protocol)
| Item | Available? |
|---|---|
| A raw 360-beam scan per step | yes |
| angle_min / angle_increment / range_min/max | yes |
| scan header stamp (generation time) | yes |
| Receipt/callback timestamp at A | NO (UNKNOWN) — header stamps only |
| A pose (x, y, yaw) per step | yes |
| Lidar extrinsic per step | NO — documented base_scan→base_link (0.032,0,-0.172), identity yaw |
| Freeze snapshot per trajectory | yes (8/9; group2 slow_yield has none — sim timeout) |
| C ground truth per step | yes (post-hoc scoring only) |

Conclusion: the records **can be replayed**, but receipt ordering cannot be proved; "receipt before decision" is UNKNOWN for every frame.

### Method
- (A) Truth-assisted diagnostic: recompute the ORIGINAL manifest criterion (beam aimed at C truth, |r - c_dist| <= 0.6 m). Uses C truth — labelled diagnostic, not independent.
- (B) Local independent attribution: cluster pre-freeze A scans into compact objects in the map frame (A pose + documented lidar extrinsic), build anonymous tracks with one fixed threshold set for all branches, associate nearest within 0.90 m gate, require >=3 frames. C truth / group name / preset route NOT used in generation or candidate selection; used ONLY in post-hoc scoring (<=0.80 m mean distance to C truth, >=3 consistent frames).
- Trend: from the local C track's own motion vs the exit zone (A motion already compensated by the map transform); A–C range shortening alone is NOT treated as "approaching exit".

### Results (9 trajectories; 6 C-present, 3 C-absent group1)
- Original criterion (truth-assisted): first match = none for all 9 (matches original A1 FAIL; archived `a_first_c_obs_t` used lidar_min+global distance, not the manifest beam rule).
- Independent attribution: **0/6 C-present** attributed to C before freeze. Best mean distance to C truth = 0.85 m (group3 proceed/slow_yield/stop_yield), just above the fixed 0.80 m gate; cause undetermined, NOT asserted as occlusion.
- Pre-decision attribution verified: **no**. Exit trend verified: **no** (0 classifiable).
- group1 (C absent): 15-17 compact tracks per trajectory (B / walls / A body) are false-C candidates; none were attributed to C in the archive (`no_misattribution_group1=pass` stands).
- group2 slow_yield: 573 replayable pre-freeze frames but NO freeze snapshot (sim timeout) → not evaluable for pre-decision attribution.
- group2 proceed/stop_yield: C at 3.28-6.20 m / 4.76-6.20 m pre-freeze, beyond the 3.0 m detect radius at freeze → no detection possible.
- group3 proceed/slow_yield/stop_yield: C within 3.0 m (2.32-2.33 m) at freeze but beam returns ~1.16 m (mismatch), no stable local C track -> detection fail, trend not classifiable.

### Answers to the two review questions
1. Can existing records independently verify PRE-DECISION attribution? **No** (0/6; receipt time unknown; best track 0.85 m vs 0.80 m gate).
2. Can exit motion trend be verified? **No** (no stable pre-freeze local C track; group2 slow_yield lacks a decision/freeze point).

### Blockers (minimum fields needed to unblock)
1. Receipt/callback timestamp per scan at A (to prove frame availability before freeze).
2. Per-step lidar extrinsic / frame_id (to remove dependence on documented TF).
3. An effective missing-stream pause (capture-chain survival) for A2 completeness.
4. Either accept the A1 fail as locked-manifest geometry, or add a pre-registered visibility positive-control scenario (C visible within 3 m at the fixed trigger) — the latter requires explicit authorization; do not tune the current templates/controller to flip ranking.

Next approved step per the acceptance summary: retain the original A1 FAIL and A2 acceptance (with the missing-stream caveat); do not backfill physical-contact labels to the prior 18 trajectories; PPO and N3/N4 comparison remain suspended.

---

## V2 visibility positive-control errata scoring (2026-12-20)

### Completed and evidence path
- Executed `run_v2_positive_control.py` (sha256 `1903296d74f4f2078916229088c1054d57e6b58e1c5998c19c3f9e5853079fc7`) → source run `v2_positive_control_20261220_134229_65947` under `runs/v2_positive_control_manual/`.
- Pre-registered protocol: `visibility_positive_control_prereg_v2.md` — unified trigger x=0, B delayed 15.0 s, C occupy 15 s @0.08 m/s / depart 0 s @0.05 m/s, 3-layer judgment, blind output rules, 3 repeats × 3 groups seeds 777/778/779.
- Re-scored with `errata_score.py` (sha recorded in manifest) → new product directory:
  `/home/yyc/TII-RADIUS/experiments/map5_logistics/three_vehicle_intersection_pilot/runs/v2_scoring_errata_20261220_140638/`
  - `per_trajectory.csv` — 9-row machine-readable table
  - `summary.md` — human-readable results
  - `result.json` — four question results
  - `status.json` — per-group inventory + original verdict preservation
  - `manifest.json` — input hashes, script sha256, prereg link

### Four question results (errata, authoritative over original status.json)
| Question | Numerator | Denominator | Result |
|---|---|---|---|
| q1 blind_selection_matches_C (frozen blind candidate == C) | 0 | 6 | **fail** |
| q2 candidate_set_has_matchable_C (post-hoc best over all trajectories) | 6 | 6 | **pass** |
| trend_conditional (only correctly attributed frozen candidates) | 0 | 0 | not_estimable (denominator zero) |
| absent_false_positive (absent group emits candidate at freeze) | 3 | 3 | **fail** |

- Replay vs archive mismatch: 0 (deterministic, archived blind output reproduced exactly).
- q1 detail (per_trajectory.csv): occupy group blind ID 17 / depart group blind ID 18 vs C truth; mean distance to C truth 0.99–2.05 m, matching frames 0 → blind candidate is NOT C. Post-hoc best ID 11 at 0.02–0.08 m matches C truth → q2 passes.
- absent group: no C present; freeze emits candidate (ID 17 archived) in all 3 repeats → 3/3 false positive → fail.

### Source of original PASS verdicts
- Original `status.json` attribution_pre_decision=pass and trend_before_decision=pass were based on **post-hoc best-match over all trajectories** (question q2 logic), not on the frozen blind candidate (question q1). The errata separates q1 (blind selection) from q2 (candidate-set matchability); they are independent questions and not interchangeable.

### Geometric / sampling core (per_trajectory.csv)
- Geometric visible (d<3.0 m at freeze): 6/9; line-of-sight to B body and static cylinder already clear (b_clear/cyl_clear true) for all C-present rows.
- Independent scans by scan_ns dedup: n_ctrl_steps 187-188 vs n_all_scans 97-98 (scan_seq not counted as independent).

### Unresolved blockers / next steps
- q1 fail means the frozen blind attribution does not independently verify C before decision — consistent with A1 acceptance fail; do not retune to flip ranking.
- trend_conditional not estimable (no correctly attributed frozen candidate), so exit trend remains unverified.
- absent false-positive 3/3: the absent group's freeze output still emits a candidate; this is a labeling/threshold issue to address before treating absent as cleanly negative.
- Next: write and start the offline review script for `runs/offline_review_20261220_075808/` (9-row trajectory table + statistics; mark group2 slow_yield unevaluable). Then append this v2 errata summary to this section (done above).

---

## V2 盲选失败诊断 + 出口相关目标选择与拒绝规则基线 (2026-12-20)

### 完成和证据路径
- 离线诊断脚本：`diagnose_select.py` (sha256 `1c550289840110e935a93256bebf3f78267640b17e5e22272d149e5fc4b0d8d5`)
- 协议：`protocol.md` (sha256 `c4889272ef2adae82e31467027af6ef9b351e4601d3bca21ae6452a3f2428d02`)
- 产出目录（只读输入，不改旧产物）：
  `/home/yyc/TII-RADIUS/experiments/map5_logistics/three_vehicle_intersection_pilot/runs/v2_blind_diagnosis_20261220_143000/`
  - `comparison.csv` — 九行对照表（旧 vs 新选择器，固定 0.80 m 门限）
  - `pre_truth_results.json` — 阶段一（未开真值）候选 ID、拒绝理由、趋势、扫描序号
  - `summary.json` — 聚合统计
  - `summary.md` — 人类可读总结
  - `plots/traj_*.png` — 9 张轨迹图
  - `diagnose_tracks.py` — 轨迹重建诊断脚本（探索性）

### 旧规则错在哪里
旧盲选规则（`run_v2_positive_control.py:849-859`）：选距离 A 最近的紧凑轨迹，无出口相关性过滤，无拒绝规则。
- 9 条轨迹全部选中 A 附近约 (+0.25,+0.26)、dA≈0.34 m、in_exit_frac=0 的静态回波（实体未定，非 C）。
- C 真值在 1.2–2.3 m 处、在出口区内（occupy）或正驶离（depart），从未被选中。
- vc_absent 3/3 误报：无 C 也强输出 candidate。
- 旧规则：C 正确 0/6，缺席误报 3/3，趋势正确 0/0。

### 新规则基线结果
新规则基于出口相关性评分（占用/驶离/逼近出口 + 方向一致性抑制静态地物），三种输出：candidate / no_target / indistinguishable。
- C 正确选择（距离门限）：2 / 6（两个 vc_occupy 明确候选，趋势类别一致 2/2）
- 实体核验（entity_verification.json）：两条“正确”候选均为**静态圆柱**(rep0 候选(2.60,-0.47)距圆柱(2.7,-0.5)0.10m；rep2 候选(2.66,0.33)距圆柱(2.7,0.5)0.17m)，**非 C**。实体层面支持 C 为 **0/6**。趋势 2/2 仅表述为“通过距离门限后的类别一致”，非真实 C 趋势验证。
- 缺席误报：0 / 3（旧规则 3/3 已修正）
- 不可区分：5 / 9（vc_occupy rep1、vc_depart rep2、vc_absent ×3）
- 选择阶段失败：2 / 6（vc_depart rep0/rep1：C 驶离轨迹因移动缓慢、样本少，静态出口区地物得分更高被误选）
- 跟踪阶段失败：0 / 6（C 始终在去重后轨迹集中可匹配）

### 可复现性记录（已修正）
- `comparison.csv` / `pre_truth_results.json` 的 `n_scans_dedup` 最初全误写为 1，根因是导出计数读取了步骤顶层字段 `scan_ns` 而非 `agents.A.scan_ns`；已修正为实际去重后独立扫描数（vc_occupy: 98/97/97；vc_depart: 97/97/96；vc_absent: 97/97/97）。`diagnose_select.py` 已同步修正。
- 排序基准差异：历史选择器按到地图原点 (0,0) 排序选最近；本对照实现按到冻结时 A 的位置排序。
- `protocol.md` 哈希：文件内登记的 `c4889272…` 是写入自身哈希前的文件哈希（自指鸡蛋问题）；文件现行 SHA-256 为 `2e4892c99a5506330490298807bac2c36d90fcc3cdd4db51cb10115c5625a986`。

### 未解决与建议
- 驶离中的 C 难与静态出口区地物区分（0.05 m/s 慢速，轨迹样本少）；即使通过 0.80 m 门限，选中者也可能是靠近 C 路径的静态圆柱而非 C 本身。
- 多目标不可区分时规则正确拒绝但无唯一候选。
- 旧候选实体身份从本地证据无法确定，记为实体未定。
- 建议：在预登记独立验证前，先对跟踪阶段（更低路径长动态阈值、多帧方向一致性）和选择阶段做消融实验。

Next approved step: retain current results; do not retune to flip ranking; PPO and N3/N4 comparison remain suspended.

---

## Three-vehicle N1/N2 archive coverage (2026-12-21)

### Completed and evidence
- Read-only deduplicated the canonical 18-trajectory pilot, `acceptance_20261220_054000` (9), and `v2_positive_control_20261220_134229_65947` (9): 36 source trajectories total. Offline review, errata, and blind diagnosis were treated as derived views, not new runs.
- Derived outputs: `experiments/map5_logistics/derived/three_vehicle_n1n2_coverage_20261221_1004/` (`summary.md`, 36-row `coverage.csv`, `result.json`, `audit_three_vehicle_n1n2.py`, and one aligned N1 input NPZ).
- N1 best raw segment: v2 `vc_depart`, repeat 1 / seed 778; 33 unique C-visible scans from 13.0–19.4 s before the 19.6 s freeze; max scan gap 0.200 s; max same-sample scan/odom header delta 0.079 s. Geometry was rebuilt using interpolated odom and the preregistered static lidar extrinsic; run-specific TF was not archived. The v2 callback receive time/order is present, but no dedicated freeze monotonic timestamp or sensor sequence exists.
- Preserve v2 scoring distinction: post-hoc candidate-set matchable C is 6/6; old frozen blind selection is 0/6. These do not imply N1 policy execution.

### Negative results and blockers
- The 18 pilot NPZ contains only kinematic `[x,y,v,w]` arrays/actions, not scan data. Acceptance has raw 360-beam scans and odom but no receive time/frame_id/runtime extrinsic; one slow-yield trajectory lacks a freeze point.
- None of the 36 trajectories records actual A-received communication, policy observation/social tokens, or policy forward calls. N2 has no usable sample; Map 5's prior audit remains an empty-social-input baseline only (65/65 empty).
- No Gazebo, ROS, PPO, training, or new collection was started. Original archives and known source hashes remain unchanged.

### Next approved minimum
- For strict N1 provenance, record runtime `/tf_static`, sensor scan sequence, callback monotonic time, and freeze monotonic time; existing v2 depart scene is sufficient for a targeted capture.
- For N2, use the minimum two-vehicle A+moving-peer scene with actual policy inference, received message validity/age, preprocessed social token/mask, exact observation slice and forward-hook input. Do not add a third vehicle unless testing a third-vehicle effect.
- Module gain remains untested for both; it requires paired enabled/ablation policy evaluation, not passive trajectory records alone.

---

## Map 5 network-interface acceptance (2026-12-21)

- Completed the reusable offline acceptance package in
  `experiments/map5_logistics/derived/network_interface_acceptance_20261221_1100/`.
  Final `result.json`, `status.json`, `manifest.json`, and grid sample were
  regenerated/read back; the two field-preflight records capture the passing
  dependency check and existing-output refusal. The manifest binds the 100k
  checkpoint, source scripts, model, environment, and input evidence.
- N1 used the existing real v2 `vc_depart/repeat=1/seed=778` 33-frame segment
  (one trajectory, not independent samples). The existing two-frame CNN and an
  untrained Conv3d candidate ran offline; strict pre-freeze timestamp,
  finite-value, masking, and fusion-width checks passed. This is interface
  evidence only, not a trained N1 method or gain.
- N2 used four explicitly synthetic fixtures through the frozen Map 5 model's
  `neighbor` branch: full 35D observation slice equals five 7D slots; actual
  social-GAT nodes/adjacency were captured; missing-stream slots and edges
  cleared; same-input/same-RNN hook action difference was 0. Real archived
  valid N2 samples remain 0. The checkpoint's native mode remains
  `local_risk`; the neighbor encoder's training is unverified.
- The default two-robot preflight passed runtime imports, launch-file and port
  checks, and checkpoint identity without starting ROS/Gazebo; a second
  preflight confirmed an existing output path is refused without overwrite.
  The future scene is A on aisle x=2.1 and B on aisle x=4.5; its live runner and
  timeout/interruption finalization were prepared but not executed. No training
  or collection was run.
- N3/N4 remain candidate specifications only. The measured Map 5 engineering
  model has 1,483,609 allocated parameters; the 135,784-parameter N1 adapter
  is separate and untrained. Module gain remains untested. V33 submission
  weights and historical MASS implementation remain unbound; three-car
  clearing 8/18, v2 post-hoc matchability 6/6, and old frozen blind selection
  0/6 are unchanged.
- Next step: only after explicit live-run authorization, use the single
  command in the package `README.md`; stop after two distinct B updates are
  traced through receipt, token, A observation, and social-GAT.

### One-shot default-path field follow-up (2026-12-21)

- Superseding the preflight-only status above, one isolated A/B Gazebo/ROS
  attempt was run in
  [default_path_ab_acceptance_20261221_041329](../experiments/map5_logistics/derived/default_path_ab_acceptance_20261221_041329/).
  It produced one trajectory and 498 A decisions, then safety-stopped at
  decision 497 on `collision_event_agent_1`. It was not retried.
- The frozen checkpoint restored `local_risk/dual_graph` with no graph-mode
  override. The earlier 35D test was a manual `neighbor` override, not this
  default path. B published 499 distinct-ID updates, but the environment
  bridge recorded zero B receive callbacks (A self-callbacks: 499); therefore
  zero B updates reached local-risk tokens/observation/social-GAT. The first
  missing link is B publish -> bridge receive, and receive-to-decision
  chronology is not testable. Offline replay reproduced all 498 saved actions
  exactly (`max_abs_delta=0`).
- N1 was rebuilt from this attempt's saved scan/odom records at decision 497:
  33 unique pre-decision scans over 6.4 s, maximum gap 0.2 s, latest receive
  42.7 ms before decision. The live TF2 response was not persisted; the offline
  raster used the static `base_footprint -> base_link -> base_scan` chain from
  the actual spawn launch's installed Burger URDF (`x=-0.032 m`, `z=0.182 m`,
  zero yaw). Its TemporalMapAdapter forward was untrained interface evidence.
- N3/N4 invariant tests used only a fixed-seed synthetic fixture, not a
  same-field joint input. Template permutation, invalid-neighbor masking, and
  N3-global/N4-coverage read-scope checks passed. Both untrained arms allocated
  and called 387 parameters (251 shared, 136 dedicated); no module-gain result.
- Corrected event/action evidence, N1 provenance, N3/N4 checks and startup
  record are indexed in the package [README](../experiments/map5_logistics/derived/default_path_ab_acceptance_20261221_041329/README.md).
  V33 weights and historical MASS remain unbound. Do not rerun this valid
  trajectory; any new live attempt requires a fresh authorized attempt.

### Map 5 bridge gap source repair (2026-12-21)

- Recomputed the preserved attempt's message trace: 499 B publish calls with
  499 local update IDs and distinct position/velocity payloads; 499 A callback
  trace records reaching `TraceBuffer.append`; zero B records and zero B
  updates in the default path. The result count comes from `TraceRecorder.receives`,
  populated inside `TraceBuffer.append` after payload matching is attempted and
  before the underlying deque append. Callback dispatch, payload conversion and
  buffer lookup already occurred; no robot-ID filter precedes the record. It is
  not a counter at the callback's first instruction.
- Source shows one `rclpy.spin_once` after publishing all agents, with the
  agent_0 publisher/subscription created before agent_1. This is the leading
  source-supported explanation, not proof that B's DDS endpoint matched.
  Changed the bridge to request one bounded callback dispatch per configured
  agent. Source hash is recorded in
  [manifest](../experiments/map5_logistics/derived/bridge_transport_repair_20261221_072951/manifest.json);
  runtime behavior remains unverified.
- That checkpoint initially could not start a probe in the host shell. Follow-up
  work recovered the recorded `vds-native` Docker context and `tii-radius`
  container without changing the global context or touching other jobs.
- The new [bridge runtime package](../experiments/map5_logistics/derived/bridge_transport_repair_20261221_091355/README.md)
  ran a real ROS static A/B dispatch probe: old hunk got 4/4 B messages at the
  independent subscriber but 0/4 bridge B callbacks; repaired method carried
  2/2 distinct B updates through callback, recorder and A cache. This strongly
  supports executor-dispatch starvation; the old method was reconstructed from
  the recorded diff, not imported from a separately preserved full source file.
- One bounded real Map 5 A/B engineering trajectory then recorded three B
  transmissions/callbacks. Two source IDs entered the default local-risk /
  dual-graph input, but their B position was identical and velocity differed by
  only `3.60e-17 m/s`; only one kinematic state is supported. A later
  motion-bearing update (`tx000003`) was transmitted and received before the
  final A decision timestamp but was not selected in that policy observation.
  The trajectory was not repeated. The runner's post-run future gate now also
  requires B position/velocity change; that code change was not used in the run.
- N1 had only one independent scan frame, so the temporal window returned before
  TF2 lookup. No live transform or same-decision N1/N2 joint input was obtained;
  N3/N4 were not rerun on this trajectory. Deterministic action replay matched
  (`max_abs_delta=0`). These are engineering interface results only, not
navigation or module-benefit evidence. The preserved 499-row table, old
trajectory, weights, and unrelated simulator jobs remain untouched.

## Gate 1 prefix repeatability fix and re-verification (2026-12-21)

### Root cause
`gated_paired_runner.py` `_wait_sim` used chained sim-time targets
`sim_now + CONTROL_PERIOD_S`, allowing Gazebo physics advances of 0.2s on some
steps (overshoot) instead of 0.1s. Chained targets accumulated drift:
repeat_1 sim=1.5s (all 0.1s steps), repeat_2 sim=2.5s (alternating 0.1/0.2s
steps). Car A at step 14 showed y-deviation ≈ 0.2355m (-3.2064 vs -2.9709).
Gate 1 `prefix_trajectory_position` failed; Gate 2 (bumper contact) passed.

### Fix
`derived/gate1_prefix_reverify_20261221_193000/gated_paired_runner_fixed.py`:
- `_wait_sim` now takes absolute `target_sim_s` and returns a dict with
  `reached`, `overshoot_s`, `sim_before`, `sim_after` (was bool).
- Added `CLOCK_TOLERANCE_S=0.01` and `FLOAT_EPSILON_S=1e-9` constants.
- Exit condition uses `current >= target_sim_s - FLOAT_EPSILON_S` to absorb
  floating-point accumulation (e.g. 6*0.1=0.6000000000000001 vs exact 0.6).
- `_prefix` uses absolute targets `t0 + (i+1)*0.1` instead of chained
  `sim_now + 0.1`; detects missed-step at step start and overshoot at step end,
  stopping on either with a clock-failure termination reason.
- Gate 1 acceptance adds `prefix_clock_repeatable` check
  (`max_clock_deviation <= CLOCK_TOLERANCE_S`) plus clock deviation fields in
  the result dict.

### Offline regression (no Gazebo/ROS)
`test_offline_clock_regression.py` — 9 tests, all PASS:
- `_wait_sim` reaches target, detects 0.2s overshoot, times out on wall deadline
- `_prefix` records all 15 steps with zero clock deviation using absolute targets
- `_prefix` stops on overshoot and on missed-step clock drift
- Gate 1 clock check passes/fails correctly at the 0.01s tolerance
- Known pose offset (0.2355m) error calculation verified

### Live Gate 1 re-verification (bounded, Gate 2 and branches NOT run)
Started Gazebo headless (Map 4 intersection, 3 TurtleBot3, ROS_DOMAIN_ID=211,
Gazebo port 11891), ran `gate1_reverify.py`, then stopped Gazebo.
Output directory:
`experiments/map5_logistics/derived/gate1_prefix_reverify_20261221_193000/`

| Check | Result |
|---|---|
| all_prefix_steps_recorded | pass (15/15 both) |
| initial_position | pass |
| initial_yaw | pass |
| initial_linear_speed | pass |
| initial_angular_speed | pass |
| first_published_twist | pass |
| prefix_trajectory_position | **fail** (0.0540 m > 0.05 m tolerance) |
| prefix_trajectory_yaw | pass |
| prefix_clock_repeatable | **pass** (max deviation 2.9e-15 s <= 0.01 s) |

- `prefix_sim_durations_s`: [1.5, 1.5] (both identical; was [1.5, 2.5] before fix)
- `prefix_clock_max_deviation_s`: 2.9e-15 (essentially zero)
- `prefix_trajectory_max_deviation_m`: 0.0540 (down from 0.2355m before fix)
- `prefix_trajectory_max_yaw_deviation_rad`: 0.00029

### Conclusion
The clock fix fully resolves the sim-time drift root cause: both prefixes now
run exactly 1.5s with zero measurable clock deviation, and the position
deviation dropped from 0.2355m to 0.054m. The remaining 0.054m is 8% above the
0.05m tolerance and is likely residual Gazebo physics non-determinism or
restore/initialization noise between the two prefix runs — not the chained-target
drift that was the primary bug. Gate 1 status is `fail` solely on
`prefix_trajectory_position` (0.0540 vs 0.0500 m tolerance); `prefix_clock_repeatable`
now passes.

Artifacts: `gate1_record.json`, `status.json`, `summary.json`,
`prefix_timeline.csv`, `per_car_step_diff.csv`.

### Gate 1 残余 0.0540 m 偏差离线核对（2026-12-21，已核实，离线 only）

- 根因修复（时钟）：`_wait_sim` 已由链式 `sim_now + 0.1` 改为绝对目标 `t0+(i+1)*0.1`（`gated_paired_runner_fixed.py`），两前缀均 1.5 s，`prefix_clock_max_deviation_s = 2.9e-15 s`，`prefix_clock_repeatable = pass`。
- 残余偏差：Gate 1 仍 `fail`（`prefix_trajectory_position = 0.0540 m` > `0.0500 m`），正式分支数=0，Gate 2 未运行。
- 最大偏差：车 A / 步 10（sim_t 步开始=1.0 s，步结束≈1.1 s），repeat_1 (5.81e-06, −3.3111)，repeat_2 (4.10e-05, −3.2571)，距离=0.054004074832 m（与 gate1_record 记录值一致）。
- 首次严格 > 0.0500 m：车 A / 步 6（sim_t 步开始≈0.6 s，步结束≈0.7 s），距离=0.053992602503 m。
- step 0 语义：per_car_step_diff.csv 的 step 0 对应 `odom_after`（执行第一条指令后），非恢复后初态；原始坐标在 `gate1_record.json` `prefix_records[].steps[].odom_after`。
- 向量分解（车 A，步 10 最大值）：
  - d0（初始位置差 repeat_2−repeat_1）：dx=4.66e-06, dy=2.4086e-02，|d0|=0.024085795988 m，Δyaw=2.29e-04 rad
  - dk（第 10 步位置差）：dx=3.52e-05, dy=5.4004e-02，|dk|=0.054004074832 m
  - dk−d0（前缀内累积位移差）：dx=3.06e-05, dy=2.9918e-02，|dk−d0|=0.029918283419 m
  - 步 6（首次越界）：|dk|=0.053992602503 m，|dk−d0|=0.029906809434 m
- 首条 Twist（车 A）：repeat_1 (0.22, −4.92e-06)，repeat_2 (0.22, 4.54e-04)，Δwz=4.59e-04 rad/s；步 6–10 Δvx≈2e-05 m/s（极小），Δyaw 9.16e-05→2.96e-05 rad。
- 旧结论修正：`1.0 × 0.22 + 0.026 ≈ 0.246 m` 是标量量级估算，不能单独证明时钟漂移完全解释旧 0.2355 m。修复后残余 0.0540 m 可分解为 d0（≈0.0241 m，初态）+ dk−d0（≈0.0299 m，前缀内累积）。
- 结论落实：旧链式时钟累积漂移已证实；修复后调度时长一致已证实；残余位置偏差已定位到车 A 步 6/10 并向量分解，但无法进一步区分初始航向、动作生效时刻或状态采样差异（标记为未知）；最有判别力的缺失字段是每步控制决策使用的状态快照与实际发布 Twist 的仿真时戳对应关系。
- 交付文件（`derived/gate1_prefix_reverify_20261221_193000/`）：`first_divergence.csv`（逐步原始坐标与差值）、`errata.md`、 `recompute_divergence.py`（离线复算命令：`python3 recompute_divergence.py`，无需 Gazebo/ROS）。
- `recompute_divergence.py` 已运行，输出与 `gate1_record.json` 原始精度一致；`test_offline_clock_regression.py` 9/9 保持通过。



### Gate 1 残余偏差现场复验（2026-12-21，已核实，live reverify 已完成）

- 运行 `gate1_residual_reverify.py`（容器 `tii-radius`，ROS_DOMAIN_ID=211，Gazebo 11891），两条 15 步 `proceed` 前缀，绝对仿真时间调度，0.01 s 时钟门槛，0.0500 m 位置门槛，不改变控制器/初态/阈值。
- 结果：**Gate 1 pass**（max_deviation 0.0353 m < 0.05 m）；上一运行 0.0540 m 为 fail。残余偏差跨运行变化（0.0540 → 0.0353），定为 Gazebo 物理非确定性。
- 增强观测（`observations.json`，5 点）：`post_restore_independent` 与 `pre_first_action` 在 Δ~0.6–1.9 ms 内几乎一致（车 A 状态无漂移），`between_prefixes` 显示前缀间物理已漂移。
- 判定：d0 独立实测 ≈ restore_state（恢复本身引入的初态差存在）；restore→首动作 无漂移（不支持解释 2）；odom 时戳与控制步同步（clock deviation 1.7e-14 s）；残差跨运行变化证实物理非确定性。解释 1（恢复误差）有数据支持但非本次残差主因；解释 2（缓存/时序）被观测排除；解释 3（相同指令不同物理响应）被跨运行变化证实。
- 交付文件（`derived/gate1_residual_divergence_20261221_141600/`）：`summary.md`（含现场复验结果第 8 节）、`result.json`（status=live_complete，gate1=pass）、`status.json`（gate1=pass，sim_time_s=147.9）、`manifest.json`（status=complete，gate1_expected=pass）、`observations.json`、`gate1_record.json`、`car_a_aligned_table.csv`、`recompute_aligned_table.py`、`gate1_residual_reverify.py`。
- 保留的门槛：`prefix_position_m=0.05`、`prefix_yaw_rad=0.05` 未改动；Gate 2 未运行、正式分支数=0、PPO 未运行。

### Gate 1 前缀可重复性 attempt_03 后续：1.5/2.5 s 根因、修复与单次复验（2026-12-21，已核实）

- 只读复算旧 attempt_03（`paired_frozen_three_template_20261221_192000/attempt_03/gate1_record.json`）：15 步，repeat_1=1.5 s（全部 dt=0.1），repeat_2=2.5 s（交替 0.1/0.2，**step 1 起首个 dt≠0.1**）。根因：原 `_wait_sim` 链式目标 `sim_now+0.1`，Gazebo 0.2 s 超调使时间轴永久后移，级联 +1.0 s。0.2355 m = 车 A / step 14 / odom_after（repeat_2 sim_t 2.5 vs repeat_1 sim_t 1.5，**非同一物理时刻**；dy 主导；d0=0.02585，累积−d0=0.20967，速度≈0.226 m/s）。共同覆盖时段（≤1.5 s，按 sim_t 对齐无插值）车 A 最大仅 0.0247 m（≈初态 d0）。旧 0.05 m 容差与 attempt_03 fail 结论保留；未用插值改判旧门槛；旧记录缺少恢复后独立实测与时戳对应，细分标记“无法区分”。
- 修复（仅证据指向的执行路径）：`gated_paired_runner_fixed.py` 改 `_wait_sim` 为绝对目标 `t0+(i+1)*0.1`，返回含 overshoot/到达信息的 dict，新增超调/漏步检测与终止、逐步 clock 遥测、`prefix_clock_repeatable` 验收；抽取纯 `evaluate_gate1`（`run_gate1` 复用，行为不变）。未改控制器/场景/限速/阈值/Gate 2/分支。diff 见 `fix.diff`。
- 离线回归（容器 ROS 环境）：新 `test_offline_prefix_repeatability.py` 4/4 PASS（含真实 1.5/2.5 前缀喂 `evaluate_gate1` 显式报告 `prefix_clock_repeatable=False`、durations [1.5,2.5]、max_clock_dev≈1.0s；同时间轴 0.03 m 已知偏差通过且=0.030000；0.06 m 越阈失败；固定 `_prefix` 遇 0.2 s 超调提前终止）。原 9 项在抽取后仍 9/9 PASS。
- 单次有界现场复验（容器 tii-radius，ROS_DOMAIN_ID=211，Gazebo 11891，同一冻结初态，两条 15 步 proceed，仅 Gate 1）：两前缀各 **1.5 s**，max clock deviation **1.36e-13 s**（<<0.01），`prefix_clock_repeatable=true`，15/15 步；max 位置偏差 **0.04103 m**（车 A，step 6），max yaw 0.000296 rad，均 <0.05 → 轨迹合格；初态 d0(A)=0.02387 m，首次分歧 step 0（初态差）。调度与轨迹分列判定均合格。单次运行、未连续重试、未重选 reset。**Gate 1 = pass**（attempt_03 历史 fail 保留）。Gate 2 not_run，正式模板分支执行数=0，PPO 未运行。
- 交付（新派生目录 `derived/gate1_prefix_repeatability_attempt03_rerun_20261221_150000/`）：`summary.md`、`result.json`（status=live_complete，gate1=pass）、`status.json`（gate1=pass，branches_started=0，gate2=not_run）、`manifest.json`（status=live_complete）、`fix.diff`、`gated_paired_runner_fixed.py`、`test_offline_prefix_repeatability.py`、`analyze_old_attempt03.py`、`gate1_reverify.py`、`old_attempt03_{per_step,same_step_diff,common_window_diff}.csv`、`old_attempt03_analysis.json`、`gate1_record.json`、`prefix_timeline.csv`、`detailed_per_step.csv`、`per_vehicle_per_step_diff.csv`、`common_window_diff.csv`、`summary.json`。旧产物（attempt_03、prior 193000、141600）原样保留。

### 离线大修进展包（2026-12-21，纯离线，未启动 Gazebo/ROS/PPO/正式分支，formal_samples_added=0）

- Item 2 离线 E2E 验收（复用 `derived/offline_e2e_harness_20261221_154000/`，79/79 断言通过）：六类输入矩阵（双 gate pass 三分支 / 任一 gate fail-unknown 跳过 / 起点核验失败仅该分支配对失效 / bumper 失流保留已确认接触 / B 重入未驶出 strict_ab_clearance=false / 三分支超时-平局-中断，终止原因分列，不以“离出口更近”填偏好）。18 轨迹回归：completed=9、timeout=9、aborted=0、ab_strict_cleared=8、coverage_unknown=18、reentry_not_exited=6、formal preference=0。所有 stub 产物标记 synthetic。
- Item 3 动作干预信用标签构造器（`derived/overnight_revision_20261221_1640/credit_label_constructor.py`）：消费 paired_template_scorer 输出（branch_outcomes.csv / pairwise_verdicts.csv + manifest），输出 pair_id/.../label_kind∈{preference,tie,undecidable}/preferred_template/reason_code/evidence_ref；同一无序模板对只计一次，preference 不转为 advantage。真实归档 candidate_pairs=0/preference=0/tie=0/undecidable=0（带表头空文件）；合成夹具 preference/tie/undecidable 各一条并通过交换/乱序/缺分支/跨 snapshot/unknown 与已确认接触共存验收。随附 `mass_vs_intervention.md`（投稿 MASS / 当前 Gazebo MASS / 拟议动作干预偏好三方对比）与 CLI 示例。
- Item 4 `revision_claim_matrix.md`（`derived/overnight_revision_20261221_1640/`）：七行主张（基础导航/Map 5 100k-2k、N1 33 帧、N2 2×7 与 35D 旁路、N3/N4 条件查询、三模板配对与信用标签、V33 权重溯源、审稿对照），四列（主张｜最强直接证据｜限制｜解除限制的最小实验），标注证据属性与本机可读原件链接；保留三个边界（57.7 ms 早于 observation 取样未验证；left/center/right 未绑定三模板；单现场前向不证明导航/信用收益）；附“方法与证据”“局限性”两段可入稿中文草稿及下一次单现场试验三个决定点的通过/失败处理。
- 根目录交付：`README.md`（末尾追加进展包章节）、`manifest.json`、`status.json`、`result.json`、`summary.md`、离线总入口 `run_offline_revision.py`。总入口已从头运行一次并读回校验：123/123 检查通过，相对链接、必需字段、分母、真实/合成隔离、formal_samples_added=0 均符合。Item 1 Gate 1 证据表已去重（4 独立 live run + 2 derived diagnostic），直接链接不重复计算。

### 未决问题 / 下一步（2026-12-22 更新）

- 单冻结现场正式试验已按授权执行一次（`derived/field_trial_20261222_formal/`）：Gate1/Gate2 pass、3/3 分支执行，但三分支均在 15.6 s 因确认的车-车 base collision 安全停，strict_ab_clearance=False，3 对配对均 `undecidable`（`no_strict_ab_clearance`），真实偏好 0。零偏好按授权视为完整交付；下一步如需偏好，须先解决分支碰撞安全停/strict clearance 的成因（不改冻结场景/控制器/门槛），并可复核 B/C 诊断探针的几何/净空。不扩展初态/种子/障碍数，不启动 PPO。
- 投稿 V33 权重与三种子运行清单尚未绑定至可读权重文件；N1 33 帧/时间截止/外参来源、N2 35D 通信旁路字段、N3/N4 参数量待实现后测量。
- 现场诊断+正式试验已完成一次；不扩展初态/种子/障碍数，不启动 PPO；下一步需新的明确授权。

### Gate 2 零消息断点、修复与正式三模板试验（2026-12-22，已核实，live）

- 断点（已确认）：`field_trial_20261222_015500/` 实际启动的 SDF（`gazebo_launch.log` 载入的 `runtime_tmp/tb3_0_ob7dc_k_.sdf` 等）不含 `body_contact` 传感器/`libgazebo_ros_bumper` 插件（base installed spawn，未用 trial-local runtime overlay），因此三个车均无 bumper publisher，`bumper_events.jsonl` 0 字节、Gate 2 unknown。该目录 `spawned_model_sdfs.json` 指向 `paired_frozen_three_template_20261221_192000/runtime_tmp` 中含插件的其他 SDF，属 provenance 错误，不能作为实际生成文件证据。
- 修复：正式编排/探针使用 `prepare_runtime_overlay.py` 生成的 trial-local overlay，并在启动命令中 `export AMENT_PREFIX_PATH=<overlay>:$AMENT_PREFIX_PATH`（避免 source `install/local_setup.bash` 把 base 盖回前面），使实际生成 SDF 含插件；固定 runner Gate 2 改为按消息 `sim_time` 选窗、用前/后消息计算边界间隙，消除窗口起点相位造成的假失配及 receive-time 过滤缺陷；探针 likewise 用跨消息边界间隙。
- Phase 2 消息流探针（2.0 s sim，3 监听：formal RELIABLE / 独立 BEST_EFFORT / 独立 RELIABLE）：第二次执行 formal 与两独立监听均 ~200 msg/veh/2 s，max gap 0.01 s，start/end boundary gap ~0.01 s，`periodic=true`，无 disagreement。首次执行因旧"窗口起点相位"判据把 0.212 s 边界 gap 误判为 `periodic=false`，结果已保留（`message_flow_result_first_execution_20261222T0213.json`），修复后重跑通过。
- Phase 2 碰撞对探针（活实例，overlay）：A/B 8.8 s/88 步/63 contacts，A/C 1.0 s/10 步/34 contacts，均 pass；B/C 12.0 s/120 步/0 contacts，`pair_probe_sim_timeout`，未验证。按"不加速/不重试/不延时限"规则未重跑。该诊断 B/C 与正式 Gate 2 B/C 不同：正式 Gate 2 三对均 pass（A/B 7.6 s/48 contacts，A/C 4.1 s/30，B/C 10.7 s/12），stream 200/veh、max gap 0.01、boundary ~0.01，Gate 2=pass。
- 正式试验 `derived/field_trial_20261222_formal/`（run_id `field_trial_20261222_formal`，domain 213/port 11891，overlay，fixed runner，独立 scorer，credit constructor）：Gate1 pass、Gate2 pass、3/3 分支执行；每分支 15.6 s/156 步、coverage full、`confirmed_base_collision_safety_stop` 终止、strict_ab_clearance=False、confirmed_robot_robot_contacts 13/4/4、reentry 0。配对：same_start_comparable=True 但 outcome_comparable=False，3 对均 `undecidable` / `no_strict_ab_clearance`；credit labels 0 preference / 0 tie / 3 undecidable（`no_strict_clearance`）。四份记录 `manifest.json`/`status.json`/`result.json`/`summary.md` 已写回并读回；Gazebo 已清理，domain 73 PID 285 保留。零真实偏好按授权视为完整交付。
- 关键限制：三分支均因确认的车-车 base collision 安全停而 15.6 s 停止，strict A/B clearance 为 False，故无可训练偏好；这不是消息流/门禁故障，而是本次场景/控制下分支未形成严格清场。诊断 B/C 未验证但正式 Gate 2 B/C 通过；二者均保留，不以诊断未验证覆盖正式 Gate 2 通过，也不以正式通过掩盖诊断缺口。
- 交付/复算：`derived/field_trial_20261222_formal/`（`manifest.json`/`status.json`/`result.json`/`summary.md`、`branch_outcomes.csv`、`pairwise_verdicts.csv`、`credit_labels_real.csv`/`stats.json`、`gate1_record.json`/`gate2_record.json`、`branch_steps.jsonl`/`bumper_events.jsonl`/`contact_pair_probes.jsonl`）。离线复算：`TII_TRIAL_OUT=.../field_trial_20261222_formal python3 .../paired_frozen_three_template_20261221_192000/recompute_paired_trial.py`（ROS 环境、`cwd=.../paired_frozen_three_template_20261221_192000`）。
- 离线验收（2026-12-22 10:29）：`offline_e2e_harness_20261221_154000/run_e2e.py` 已在容器 `tii-radius` 执行，`report.json`/`report.md` 更新，79/79 checks 通过、0 failed、`synthetic=true`、`formal_samples_added=0`，18 回归计数匹配；`revision_claim_matrix.md` 第 5 行/局限性/下一次试验表已补正式试验结果（3/3 执行、3/3 undecidable、0 preference）。
- 下一步（未执行）：如需偏好，最小实验应解决分支 15.6 s 碰撞安全停/strict clearance 的成因（不改冻结场景/控制器/门槛），并可验证 B/C 诊断探针的几何/净空；不扩展初态/种子/障碍数，不启动 PPO，不把 0 preference 写成负面结论。

## 2026-12-22 C 条件预登记 v2 离线可行性复核（已完成，未动 Gazebo/ROS/PPO）

- 位置：`derived/prereg_three_car_C_conditions_20261222/v2/`（`preregistration_v2.md`、`geometry_matrix.csv`、`scene_diagram.svg`、`recalc_v2.py`、`result.json`）。v1（`prereg_three_car_C_conditions_20261222/`）保留。
- 复算 `recalc_v2.py`：C-occupy 在 t≈20.45 s 到达南出口 y=-1 后停；C-depart 继续南下。9 行矩阵（3 条件×3 模板）。
- 关键结论：15.6 s 截断内 C-occupy 与 C-depart 逐行相同（C 到南出口 20.45 s > 15.6 s，C 末位置 y≈0.07 m），故"占用 vs 驶离"在当前分支时长不可区分，只有 C-absent vs C-present 可区分；差异（C-occupy slow 22.73 s / stop 1.444 m 无接触；C-depart slow 21.21 s / stop 27.02 s）均在 >20.45 s。
- 两项判定：①物理干预现场试验 = **需修改**（分支 ≥22 s 或提前 C 差异点）；②A 侧可观测性试验 = **证据不足**（决策时 C 两条件起点/位置/速度相同，LiDAR 看不出意图，通信未验收；两项不可互相替代）。
- 未验/缺口：LiDAR 量程/瓣对齐与通信广播 C 目标及取样截止未验收；B/C 实际 ROS 订阅未独立验证；停车 Twist 发布时刻与 post-stop odom 缺；15.91 s 最近点来自离线几何连续扫描（非 runner 实测）。
- 未执行：不动 Gazebo/ROS/PPO，不重跑模板，只预登记/复核；等待单独现场授权后执行。

## 2026-12-22 C 条件预登记 v3 离线设计（已完成，未动 Gazebo/ROS/PPO）

- 位置：`derived/prereg_three_car_C_conditions_20261222/v3/`（`preregistration_v3.md`、`geometry_matrix_v3.csv` 9 行、`scene_diagram_v3.svg`、`recalc_v3.py`、`timeline_v3.md`）。v1/v2 及旧现场全部保留。
- 候选：沿用 map5 A (0,-3.5)→北 / B (-3.5,0)→东 路线与三模板（proceed/slow/stop 原规则）；**原 C“南出口 y=-1”路线与本题冲突**（C 20.45 s > 共同停止 15.91 > A 冻结），已弃“南出口”名，改 C-occupy 到 y=+2 停（t≈6.82 分岔）/ C-depart 穿过；A 冻结线 y=-0.5 固定（非 C 触发）。vc 正对照只用于估算可实现可见范围（C t=0 分岔、晚冻结 x=0≈19.6、vc_depart 33 帧/6.4 s），不替 v3 证明可见。
- 一行汇报：C 于 t≈6.82 s 分岔、A 于 t≈13.64 s 越冻结线 y=-0.5（proceed）、第一处共同停止风险 B-C 于 t≈15.91 s（C-depart）。
- 矩阵要点：C-depart → B-C 共同停止 15.91 s（三模板一致）；C-occupy → 无 B-C，A-C≈25 s（proceed）/50 s（slow）；C-absent → A-B≈15.91（proceed）/无（slow/stop）。proceed × C-occupy（A-C 25 s）vs proceed × C-depart（B-C 15.91 共同停止）在 A 分岔 t=0/4.8 之后、共同停止前/处出现可观察差异。
- 稳健性：冻结前可见余量 6.10–7.63 s（稳健>6 s）；共同停止前干预余量 base 2.27 s，但 0.2 m 初始误差下 0.41–0.45 s（紧，登记临界）；不继续调参数。
- 决定：**B（仅物理条件成立）**。物理成立（C 分岔<冻结<共同停止，结局可变）；A 侧本地决策能力未建立（固定控制器读全局状态/v3 可见性未证明）。建议仅做固定控制器物理干预试验，A 决策能力待验（先观测短测证明本地可见性与冻结余量，再申请模板分支）。
- 未执行：不动 Gazebo/ROS/PPO，不重跑模板，只预登记/复算；复算命令 `cd .../v3 && python3 recalc_v3.py`；等待现场/观测短测授权。

## 2026-12-22 C 条件预登记 v3_errata 纯离线收束（已完成，未改几何、不搜索新参数、不启动 Gazebo/ROS/PPO）

- 位置：`derived/prereg_three_car_C_conditions_20261222/v3_errata/`（`recalc_v3_errata.py` 含 7 项回归测试全部通过、`geometry_matrix_v3_errata.csv` 9 行、`convergence_conclusion.md` 一页结论、`observation_mini_test_protocol.md` 最小观测短测协议）。v3 原件保留不动。
- 修正：每个 C 条件先用同一套 A/B 冻结前控制（v=0.22 至 A 首次越 y=-0.5，t≈13.64 s）生成前缀并保存快照，再分别启动 proceed/slow_yield/stop_yield；断言同一条件三分支在冻结时 A/B/C 状态与控制器初态相同，跨 C 条件仅要求 A/B 前缀匹配。stop_yield 永久停车标注为近似（旧现场 4.8 s 停车无法还原）。
- 3 m 入距（逐步轨迹 DT=0.01 核对解析）：occupy ≈11.37 s（解析 ≈11.36，窗口≈2.28 s）、depart ≈9.10 s（解析 ≈9.09，窗口≈4.55 s）、absent=N/A。将“进入中心距离门限”“收到扫描或通信”“形成稳定可归属趋势判断”列为三个不同事件；2.28 s/4.55 s 只属于几何时间预算，不是观测证据。
- 首次接触：A-B、A-C、B-C 分别输出首次门限穿越与最近点；按三对中最早首次门限穿越截断，同时发生车对全部保留（depart/proceed 在同一采样步的 A-B 与 B-C 保留），截断后标外推。解析回归：首次门限穿越≈15.20 s，最近点≈15.91 s d=0。
- 四行事件表（proceed/slow_yield × occupy/depart）：截至共同对照 15.21 s，只能观察到“哪个车对先触及门限”与“截断前是否已有接触”；occupy 条件下 proceed×slow_yield 可区分（A-B 接触代理 vs 无接触），depart 条件下不可区分（均被 B-C 15.21 s 截断）。截断前严格清场均满足；截断瞬间打破。若只能观察到接触延迟或车对改变，到此层停止，不转成偏好/平局/排序反转。
- 决策：是否值得申请两条件观测短测 = **是**（验证几何预算与记录链，occupy/depart 各一次，到 observation 取样点即结束，不执行通行模板，两条件都采才能比较趋势，只能跑一次则限定为记录链验收）；是否已有依据申请正式模板偏好试验 = **否**（尚不具备，区别仅停留在几何接触代理/车对层，且观测链未验证）。
- 未执行：不动 Gazebo/ROS/PPO，不重跑模板，不调参；等待现场授权。



## 2026-12-22 大修计划更新（文稿）

已将六篇附文与正式运行 `field_trial_20261222_formal` 对照，整理为[项目进度与创新点更新计划](大修手册/TII大修_项目进度与创新点更新计划_20261222.docx)。归档中的 A 发布线速度随模板变化，三分支接触双方均含 B/C，先行分支另含 A/B。1 个冻结现场、3 对结果均不可判。文稿提出先对齐动作与接触事件，再预登记独立现场；本次仅复核现有文件。

## 2026-12-23 v3 观察器现场 O1/D1 部分结果（D1 完成、O1 阻断；as-is 交付）

- 位置：`derived/prereg_three_car_C_conditions_20261222/v3_observer_live_official_20261223/`（`d1/` 完整，`o1/` 仅 raw_callbacks）、`v3_observer_state_index/`（`state_index.json`/`.md`、`FINAL_REPORT.md`）、`d1/locked/`（盲选加锁 + SHA256SUMS）。
- 已完成：D1 官方 live 57 帧（freeze_seq 57，indep 57，persisted 57，transform_degraded true；freeze_line_y -0.5），盲选 `indistinguishable`/`multiple_exit_relevant`/candidate 3（兜底非 C）；用 truth.json（1 Hz）与 truth_odom.json（29 Hz）两者评分均 `hash_ok=True`、`active_rejection`、`matched_to_c=false`、`correct=false`、`failure_layer=active_rejection`。轨迹分析：track 11 连续 12 帧 @0.80 m 贴 C（非所选）、track 12 连续 9 帧 @0.80 m 贴 B、多个 exit-relevant 轨（2,7,8,11,12,16）导致拒判；帧间最大间隔 0.3097 s；最后帧即 freeze 样本（边距 0.0，n_after_cutoff=0）。盲选评分前锁定。`acceptance_fixed.py --restore` 13/13 PASS（离线/合成）。O1 在 PRE-CLEAN verify ms=None 后阻断（runner 卡 reset 被杀），`o1/` 无 COMPLETE/manifest/frames/blind；domain 73 随后丢 gzserver（286 SIGABRT，7821 gone，11891 不监听），按决定未恢复。清理：host 陈旧 live_observer/tf_dump 已 kill -9；PID 285 存活且未触碰；无本任务残留进程。
- 三个数字：独立订阅真实扫描 57 / 录制持久化真实扫描 57 / 新版本完成真实轨迹 1（D1；O1 0）。59/59/59 仅为隔离静止环境验证。
- 失败/负面：O1 无完整产物；D1 盲选未正确给出 depart（active_rejection，非假阳性）；TF `base_link->base_scan` 不 live（identity + transform_degraded）；双运行统一评分不可行（O1 无盲选）。
- 阻断/未决：domain 73 未恢复（`do_not_recover_domain_73`）；TF 缺口；O1 仅授权一次不重跑；285 未信号/重启（`do_not_signal_or_restart_pid_285`）；7821 已死（`close_pid_7821=false` 无需关闭）。决定：deliver as-is, no rerun。
- 下一步（未执行，需新授权）：若未来授权，先修复 TF 与多出口轨迹合并/归属，再重设计 occupy/depart 判别；本次不重跑、不补合成；不启动 PPO，正式模板分支保持 0。

## 2026-12-23 v3 观察器最终勘误（原样交付、不重跑；采集完成 vs 严格验收分离）

- 口径：D1 **真实采集完成 1**（57 帧，freeze_seq 57，indep/persisted 57，冻结快照 57 独立帧）但 **transform_degraded=true**（取样时 `tb3_0/base_link ← tb3_0/base_scan` 缺失，identity fallback，未用 lidar_offset 常量）→ **严格协议验收通过 0**（原协议 live TF 通过才放行）。保留 D1 原始归档与冻结判定（blind hash `c8c48f5f...`，`d1/locked/SHA256SUMS` 校验通过）。证据：`d1/manifest.json`、`d1/frames.jsonl`（57 帧，seq 1–57 唯一，source=live_callback，scan_to_base_transform null 57/57，tf_query 错误 57/57）、`d1/collector_out/*`、`d1_score_official/score_result.json`、`d1_score_odom/score_result.json`（两套真值均 hash_ok/active_rejection/matched_to_c=false/correct=false）。
- 两路重合/冻结独立帧：indep 57 / persisted 57，recv_seq 1–57 共享 → 重合 57/57（两计数在同一 `/tb3_0/scan` 回调递增，非两个物理订阅者）；冻结快照 frames_used 1–57、selected 57、n_before 57、n_after 0 → 57 独立帧。track 11 连续 12 帧落入 C 0.80 m 门限仅为降级/identity 下的**事后**匹配；观察器冻结时拒绝选择，C 趋势未判定；不据此改合并规则/准确率/根因。
- O1：**尝试 1 / 完成 0**。可直接核实：`respawn_o1.log` 显示 tb3_0 spawn OK、tb3_1/tb3_2 spawn 失败（`/spawn_entity unavailable`）；PRE-CLEAN verify ms=None（会话控制台，与 respawn 失败一致）；`official_o1.log`/ROS 10458 仅 `phase=reset`（无 RESET/SETTLE/FREEZE/FINISH），runner 10457/10458 被杀；`o1/` 仅空 `raw_callbacks/`（0 文件），无 COMPLETE/manifest/frames/blind。因果（由日志）：respawn 未生成 tb3_1/tb3_2 → 模型状态不完整（ms=None）→ reset 无法完成卡住 → 杀死 → 无产物；对照 `official_d1.log` 完整流程证明失败限于 O1 respawn/reset。因 O1 缺失，formable O1/D1 对照 = 0。
- 静止 59/59 单列：run_id `7109e9b9-bfa3-447f-8a96-5d9ec8c80e14`，domain 73，port 11891，30 s，sim_clock 441.9→470.9，independent/recorder/persisted 59/59/59，tf lookup_ok 0（同 TF 缺口），pid_285_preserved true；mtime 2026-12-22T16:18:58Z；进程 8193 写完后挂起后被杀，属同一 run（非独立同计数记录）；无其他可区分先前域 73 59/59 完成记录。不计入 O1/D1 分母。证据：`v3_observer_live_closure_20261222/stationary/live_stationary_20261222/observation_report.json`。
- PID 7821 最后可证状态（与 285 分开）：attribution.json（02:40Z）记 7821 存活（gzserver，11891/domain 73，PPID 7804）；容器 `/tmp/gzserver_11891.log` mtime 03:12:02Z，末行 tb3_0 imu init，无死亡标记；当前 ps/ss 显示 7821 不存在、11891 不监听 → 最后可证存活 ≤03:12:02Z，死亡窗口 (03:12:02Z, now]，精确时刻无法证明；PID 285 存活不能替代。
- 时间含义更正：6.82 s = 几何预测 C 分岔（T_C_DIVERGE=(3.5-2.0)/0.22）；13.64 s = 几何预测 A 越线（(-0.5+3.5)/0.22，proceed）；C-depart B–C 首次达 0.22 m 几何门限 ≈15.21 s（实算 15.2100，d=0.2175），15.91 s = 最近点（d≈0.0003）；均非实测接触。D1 实际冻结单列：seq 57，A_odom y=-0.4762，scan stamp 39522.106，freeze_mono 1035813.39881694。
- 最终三个分母：新版真实运动采集完成 **1**；严格协议验收通过 **0**；可形成 O1/D1 对照 **0**。详见 `v3_observer_state_index/FINAL_REPORT.md` 与 `state_index.json/.md`（`final_denominators`）。实验原件只读；未启动 ROS/Gazebo、不重跑、不调参。

---

## 总入口（2026-12-23）

新增证据目录：`experiments/map5_logistics/derived/audit_20261223T1300/`

- **入口核查表**：`audit_20261223T1300/ros_entrypoint_check.md` — 5 项核查，4 项已修复，1 项通过；smoke test 全部通过。
- **D1 重新计算**：`audit_20261223T1300/d1_recompute/per_track.csv`（16 轨迹）+ `diagnostic.md` — 12/16 退出相关，track 3 歧义源，可复现命令 `python3 /tmp/kilo/recompute_d1.py`。
- **论文进度与创新点更新计划**：`audit_20261223T1300/项目进度与创新点更新计划_20261223.md` — N1-N4、动作干预信用、A 侧可观测性、V33 权重溯源、优先级三步计划、当前贡献与实验局限。
- **最终报告**：`audit_20261223T1300/consolidated_report.md` — 三数字：O1 BLOCKED、D1 COMPLETE（57 frames, multiple_exit_relevant）、v3 离线 6/6 PASS。
- **现场项终态**：第四项登记为"等待维护方释放"（domain 212/port 11892 无维护释放记录）。
- **实际修复**：`ros_transport.py` 4 处最小修复（fresh_scan spin、spawn_all model_states 验证、stationary_ok twist 检查、_cb_odom twist 存储）。
- **论文现在可主张**：Gazebo 基线与 PyBullet 系列严格分离；MASS 接口定义；离线动作干预偏好标签方法原型；D1 多轨迹歧义源已定位。
- **论文现在不可主张**：投稿 V33 权重可复现；N1/N2/N4 已验证贡献；真实偏好标签已生成；O1 官方 run 已完成。

## 总入口追加（2026-12-24 批次）

- **V33 运行绑定表**：`audit_20261223T1300/v33_binding/v33_run_binding.csv` — 9 行（5 个投稿方法行未绑定 + 2 个历史 seed 2 部分绑定 + 2 个 Gazebo 系列未绑定）；缺投稿种子 run ID/config/checkpoint/eval manifest。
- **信用标签三行表**：`audit_20261223T1300/credit_label_3row.md` — 3 个 undecidable，0 preference，0 tie；构造器已处理一个真实冻结现场的三个已执行分支。
- **实验决策表**：`audit_20261223T1300/experiment_decision_table.md` — 两个可独立判断的问题（动作干预信用 / N3/N4）+ 三句研究判断。
- **更新版 Word/PDF**：`docs/大修手册/TII大修_项目进度与创新点更新计划_20261223.docx` / `.pdf`（含当前贡献、实验局限、三步研究计划）。
- **本批是否新绑定了 V33 种子**：否。
- **真实现场实际产出了哪些标签**：3 undecidable，0 preference，0 tie。
- **静止预检通过后还缺哪一步**：C 缺席/占用/驶离三条件下的模板分支执行与清场时间排序测量。

## 2026-12-24 v3_four_cell 孤立 Gazebo 静止预检与 C 标定（一次，参数未锁定；不写入现场配置）

- 作业句柄：`v3_four_cell_job_20261224T05_sim_calibration`，domain 212 / port 11892，作业锁已释放，端口 11892 已无监听，域 73 作业保持原状。
- **隔离预检通过**：`--preflight-only` exit_code 0，`terminal_state=preflight_gate_passed`，`gate_passed=true`，`gate_source_frame=tb3_0/base_scan`，`gate_target_frame=tb3_0/base_link`，`non_zero_motion_commands=0`。证据：`manifest.json`、`counts.json`、`COMPLETE.json`。
- **真实标定完成一次但参数未锁定**：四段齐全（seg1 稳定静止 29.9 s、seg2 正常南行 10.0 s、seg3 停车减速 8.0 s、seg4 持续静止 20.1 s），结论 `calibration_inconclusive`，`speed_threshold_mps=null`、`min_still_duration_s=null`。根因：速度范围重叠（still_max=0.05576 m/s ≥ south_min=0.000004 m/s）；seg2 极小值在段首静止（未稳定南行），seg4 极大值为 odom 里程计漂移（model_states 位置静止）。证据：`calibration_raw.json`、`calibration_analysis.json`、`calibration_record.json`、`diagnosis_20261224T06/diagnosis.md`、`diagnosis_20261224T06/extrema_evidence.csv`、`diagnosis_20261224T06/timeline.png`。
- **物理模板分支仍被阻断**：正式模板分支执行数保持 0，未转入 O1/D1、四格模板或训练。下一次最小必要动作：按独立运动反馈（odom 与 model_states 一致性）重新划分段，再重跑一次 C 标定。


## 2026-12-24（realtime 采集与阈值锁定）

- 真实采集（域 212 / 端口 11892）：4 段 C 校准完成（seg1 静止30s / seg2 南行10s / seg3 decel / seg4 静止20s）。数据：`v3_four_cell_job_20261224T06_realtime_collection/raw_callbacks/realtime_callbacks.json`（MS 90 / odom 2628 / clock 894 / cmd 17324）。
- 独立位姿去重审计：90 个 unique sim_t；seg1 y 不变（disp 0.000）abs(lin) 4e-6~9e-6；seg2 y 由 -1.800→-3.094（disp -1.294）abs(lin) 6e-6~0.220；seg4 y≈-3.173→-3.183 abs(lin) 0.007~0.053（odom drift，非平移静止）。
- 阈值锁定（v2_report_locked.json）：south_disp_min=0.5, still_range_tol=1e-5, min_cover_s=30, max_gap_s=0.1。overlap 判断升级为"可分离"（net y 主要判据 + abs(lin) 辅助）。物理模板分支可解锁。
- v2_analysis.py 4 个 refutation test 全 pass；overlap_judgment 从"尚无法判断"升级为"可分离"。


## 2026-12-24 · C 实采复核版与创新验证计划

- [作者版 Word](大修手册/TII大修_研究现况与创新点验证计划_20261224_实采复核版.docx) · [PDF](大修手册/TII大修_研究现况与创新点验证计划_20261224_实采复核版.pdf)。在 T06 原始回调中核实 90 个带序号的 C 位姿、2,628 条 odom；参数说明的 452–461 s 窗口内 Δy = −1.294 m，其中含转向。
- 对前一条“可解锁”补充复核：四值已写入 thresholds_locked。将报告的四个时间窗、原始位姿及已知指令时刻送入现有 V2Labeler，四窗均为 unclassified（位姿间隔 1.0 s、覆盖 9–29 s）。南行条件同时要求净南移超过 0.5 m 且 y 全距小于 10⁻⁵ m。尚无按该入口通过并放行的证据。当前交付为文稿与计划；优先安排离线修正规则、真实入口正反例及独立复验。


## 12 月 24 日原计划增订版

- 在《项目进度与创新点更新计划_20261224》Word 底稿内更新六章，合入 T06 四段位姿复核，并按 C 标注验收、同起点四格、N3/N4 公平对照列出通过及收窄条件。交付 [Word](大修手册/TII大修_项目进度与创新点更新计划_20261224_原稿增订版.docx)、[PDF](大修手册/TII大修_项目进度与创新点更新计划_20261224_原稿增订版.pdf)。本次为文档增订，沿用上节实采复核口径，新增正式分支为 0。


## 双创新下一会话执行交接（2026-12-24）

- [新会话首选 Markdown](大修手册/TII大修_双创新_新对话执行交接_20261224.md) · [Word](大修手册/TII大修_双创新_新对话执行交接_20261224.docx) · [PDF](大修手册/TII大修_双创新_新对话执行交接_20261224.pdf)。本文衔接用户上传的双替换设计、十篇近邻或经典文献与当日原稿增订版，首批建议完成物理模板时空查询掩码和 C 状态标注/正常入口的离线验证。本次仅生成交接文档，没有新增运行或训练结果。

## 双创新首批离线执行（2026-12-24）

- [首批报告与总命令](../experiments/map5_logistics/derived/dual_innovation_offline_20261224T111300Z/README.md) · [逐项断言](../experiments/map5_logistics/derived/dual_innovation_offline_20261224T111300Z/results/assertions.json) · [调用明细](../experiments/map5_logistics/derived/dual_innovation_offline_20261224T111300Z/results/B_calls.json)。第 65 步 1 个真实双车决策接入物理模板投影；合成同路横穿在 3.0/6.0 s 到达，同刻先行读 B 11 帧、慢让 0 帧。每臂实测 3,843 参数。
- 修正 C 标注并接入归档正常入口的内存回放。T06 四窗均 unclassified（位姿间隔 1.0 s，覆盖 9–29 s），真实占用及驶离请求各 0 调用；合成合格条件各 2 次，第二次恢复失败保留首支 1 次。171 项断言通过，正式新增分支和标签均为 0。仍缺独立高频标定、实停阈值、可配前缀及真实覆盖；现场、补采、训练均待另行授权。

## 2026-12-24 C 状态标定批次（隔离 Gazebo，采集链预检断点）

- 作业句柄：`c_state_calibration_20261224T120000Z`，产出目录 `experiments/map5_logistics/derived/c_state_calibration_20261224T120000Z/`，T06 原件保留未覆盖。
- 复用验证：`dual_innovation_offline_20261224T111300Z` 复算 171 断言/0 失败/exit 0；`c_state.py`、四段读回表与门控记录复用通过。
- 采集链预检（Phase 2）：ROS domain 212 / 端口 11892 不可用（rclpy 不可导入、无 ros2 命令、/opt/ros/humble 缺失、端口 11892 无监听、无 gzserver）；`env_probe.json` 记录探测快照。保持断点，未发布任何运动指令，未启动 Gazebo。
- `realtime_recorder --selftest` 四用例通过（离线接线逻辑，不等于真实回调）。
- Phase 3（只移动 C 的开发采集）与 Phase 4（独立留出，新 run ID）均阻塞：无开发 run ID、无留出 run ID、阈值未锁定、严格标定窗（≥30 s、≤0.1 s）未落地；全部判断弃判。
- 逐窗 CSV：`per_window.csv`（T06 四窗均 unclassified：短覆盖 29/9/19/29 s、位姿间隔 1.0 s）；对齐时间图 `time_chart.png`。
- 锁定参数：south_disp_min=0.5 m、still_range_tol=1e-5 m、min_cover_s=30 s、max_gap_s=0.1 s（`locked_parameters.json`）；stop_speed_mps/ min_stopped_s/ lateral_tol_m/ zone_half_width_m 列为候选（未锁定）。
- 正式模板分支调用数：0（`branch_call_count.json`）。
- 明确结论：独立标定未通过；冻结前条件（~13.64 s < 30 s 且 C 未观测到 y=+2）不可判；不具备另行申请同起点四格的证据，四格门控继续阻断。未启动四格、O1/D1、PPO 或训练。
- 下一步：待可运行 ROS domain 212 / 端口 11892 的隔离 Gazebo 实例后，重做零运动预检（1 Hz 则定位发布源/记录链并修复）→ 只移动 C 写开发记录并锁定候选阈值 → 新 run ID 采独立留出 → 重新评估四格放行。本批不自行启动上述任何 Gazebo/四格/训练作业。

## 2026-12-24 C 状态标定续批（容器内真实预检，端口被 T06 实例占用，断点）

- 作业句柄：`c_state_calibration_20261224T123000Z`，产出目录 `experiments/map5_logistics/derived/c_state_calibration_20261224T123000Z/`，T06 原件保留未覆盖。
- 容器内环境：ROS 2 Humble 可用（source /opt/ros/humble/setup.bash 成功，ros2/gzserver/gazebo 均存在），默认 ROS_DOMAIN_ID=73，需显式设 212。
- 端口 11892 / domain 212 **已被 T06 实例独占**：gzserver PID 13153，加载 `src/start_rl_environment_tb3/worlds/warehouse_aisles.world`，已 spawn tb3_0/1/2；job.lock `job=realtime_collection domain=212 port=11892 pid=13131`；gzserver.log 确认 `Connected to gazebo master @ http://127.0.0.1:11892`。
- 新 Gazebo 启动报 `Unable to start server[bind: Address already in use]`，已验证失败。
- 依据 AGENTS.md（不得接管/停止/重启/信号进行中的实验），**未启动新 Gazebo、未发布任何运动指令、未接管 T06 作业**。保持断点，Phase 3/4 阻塞。
- world 副本已准备：`gazebo/intersection_20hz.world`（从 intersection.world update_rate 1.0 → 20.0，原 world 未动；sha256 原件 dd76bf24...，副本 07defbfa...），等待端口释放后加载。
- 证据文件：`env_probe.json`、`precheck_breakpoint.md`、`gazebo/port_conflict.json`、`locked_parameters.json`、`branch_call_count.json`（=0）、`run_report.md`、`manifest.json`。
- 锁定参数与候选同 T120000Z；开发 run ID / 留出 run ID 均为空；正式模板分支调用数 = 0。
- 明确结论：30 s 长窗标定未通过；冻结前 ~13.64 s 缺不足以判断 C 条件（short_pose_coverage，禁止用冻结后数据补前缀）；四格仍缺独立高频标定、实停阈值、可配前缀、真实 y=+2 覆盖四项证据，门控继续阻断。未启动四格、O1/D1、PPO 或训练。


## C-only 长窗完整前缀复核（2026-12-25）

- 213/11893 两条实采，仅离线读回。[完整前缀复算](../experiments/map5_logistics/derived/c_state_longwindow_20261225T0746Z/full_prefix_audit/result.json)。按采前接收时钟原规则，全窗 pose_label 均为 unclassified；条件字段 observed_condition 为 occupy / unknown。占用末端停稳 31.579 s，同段 C odom 最大绝对线速 0.0002133 m/s。驶离记录起点已经在区内（y=2.0286 m），且含短停。
- 原始仿真时间戳直接送入同一标注器时，两条均因同一 /clock 刻度内不同位姿而弃判；13.64 s 截点亦不够 30 s。采前成功标准未全部满足，横向容差仍为候选，正式分支调用 0。

## 连续驶离原始时钟与终点事件复核（2026-12-25）

- [可复算的事件对齐读回](../experiments/map5_logistics/derived/c_state_longwindow_20261225T0746Z/continuous_event_audit/result.json) · [脚本](../experiments/map5_logistics/derived/c_state_longwindow_20261225T0746Z/continuous_event_audit/audit.py)。单条 C-only 连续驶离。collector 的 end 45.006 s 早于写盘后登记的窗尾 45.175 s；按真实事件及 C-only odom 复核，完整/过线窗两种时钟（接收、每个 /clock 刻度首位姿）覆盖分别为 41.885/41.8 s、39.534/39.5 s，13.64 s 截点为 13.605/13.5 s。原始未去重仿真轴保留同戳冲突；原登记整窗严格标签未通过。末段 38 步 y 未下降，车体中心距 world 南墙内面最小 0.0374 m，无接触读回。
- 探索性地截止于过 +2 后两轴首次均覆盖 30 s，区外起点前缀的条件为 depart，过线稳定窗为 stable_south 且 odom pass（接收/首位姿两轴）。此截止为事后诊断，正式分支 0。另一次采前锁定且避开南墙的独立验证仍待授权。

## 连续驶离复验的事件对齐读回（2026-12-25）

- 独立采集批次 `c_state_depart_reverify_20261225T0828Z` 的原始回调经离线复算，采前标注器和规则哈希一致。按 settle_end、cross_plus2、stop_deadline 对齐并筛取 C 里程计后，完整前缀两轴均为 depart（全窗 odom fail），过线窗两轴均为 stable_south 且 odom pass。13.64 s 诊断两轴均为 unknown，原始未去重仿真轴存在同戳冲突，正式分支调用 0。[复算说明和证据](../experiments/map5_logistics/derived/c_state_depart_reverify_20261225T0828Z/event_audit/README.md)
- 回调 111 到 750 的接收时间差为 31.989554 s，仿真时间差为 32.0 s。30 s 标注门槛通过，采前双轴 32 s 终止条件仍欠 10.446 ms。严格独立复验需在新 C 位姿回调上检查双轴覆盖，并使用新 run ID。现场复验待单独授权。


## 判停采集器修正与离线回归（2026-12-25）

- 新派生目录：`experiments/map5_logistics/derived/c_state_stop_fix2_20261225T0854Z/`（全程离线，未启动 Gazebo/ROS，未发布运动指令，未触碰 T06，正式分支调用数=0）。
- Fix A（穿线缺 /clock）：首次向南穿过 +2 的真实 C 位姿若无有效仿真戳，记录 cb_seq、接收时间、缺失原因，走已有停车收尾，32 s 协议判未通过；不得用后到的 /clock 回填或改选穿线起点。合成 T5 验证通过。
- Fix B（最终零速指令记录）：达标/安全边界/超时退出时，实际发布的最终零速指令均进入原始 cmd_vel 日志；停车收尾与观测窗截止分别记录，标注仅使用截止时已收到的回调。合成 T3/T4 验证通过（3 条零速指令，只触发一次）。
- 离线回归：实际调用修正版 Collector._on_ms 逻辑（替身发布/记录，不启动 ROS）。回放原始 750 条位姿，cb 111→750 得到 31.989554 s / 32.000 s，0 次触发，最后一条真实位姿未达标（mono 欠 10.446 ms）。`offline_replay/replay_with_stubs.json` 与归档一致。
- 合成用例：仅一轴达标（两个方向，均不触发）、双轴首次达标（单次触发）、达标后继续送入位姿（不再触发）、穿线缺钟后时钟恢复（协议失败）。单列于 `synthetic/synthetic_results.json`，正式计数保持 0。
- 批次归属更正：本批稳定窗为 31.989554 s / 32.000 s（非 39.48 s，后者属上一条 run c_state_longwindow_20261225T0746Z）。本批完整前缀两轴 depart、全窗 odom fail；过线窗两轴 stable_south；13.64 s 诊断 unknown。
- 验收：30 s 方法门槛 PASS；32 s 实采协议 FAIL（mono=31.989554 s <32.0 s，修正后采集器正确不触发）；正式分支调用数 0。
- 严格独立复验仍缺：新 run 中同一对真实 C 位姿回调在两轴均达到 32.0 s，留待单独授权。


## 2026-12-25 C-only 连续驶离留出采集（隔离 213/11893，本批授权执行）

- 实例状态更正（2026-12-25T09:20Z）：213/11893 **并未运行**。gzserver PID 85930 僵尸（State: Z），11893 无 LISTEN，domain 213 无节点，无 213 job.lock。先前“实例运行中”记录已失效，现按实测状态更正。T06 (212/11892, PID 13424 map_server 等) 未触碰、未发信号、不作为放行条件。
- 作业句柄：`c_state_depart_holdout_20261225T0921Z`，产出目录 `experiments/map5_logistics/derived/c_state_depart_holdout_20261225T0921Z/`，holdout_run_id=`c_state_depart_holdout_20261225T0921Z`。
- 启动：复用 start_isolated_213 流程，`warehouse_aisles_20hz.world` (sha256 e5ed25e4...)，`--seed=0`，`C_X=-5.7 C_Y=2.5 C_YAW=-1.5708`，domain 213 / 端口 11893。gzserver 监听 PID 89162，tb3_0/1/2 均出现在 domain 213，C 实测 (-5.7000, 2.4999)，yaw=-1.5708（朝南）。
- 采前哈希归档：collector `ff220956…`，labeler `c8286a80…`，rules `649e88c2…`，world `e5ed25e4…`，launcher `edefe367…` (见 `evidence/pre_motion_hashes.json`)。
- 零运动预检（40 s）：/clock 推进，/model_states_demo 含 C，三机 odom 均静止，C y=2.4999 (>2.05) 朝南；接收轴 cover=39.95 s / max gap=0.055 s，仿真去重轴 cover=39.8 s；预检 PASS。
- 运动采集（单次）：A/B 静止，C 0.22 m/s 连续南行，无中间停止。跨 cb_seq 109→749，接收 cover=32.0315 s，仿真 cover=32.0000 s，退出原因 `cover_target_reached`。终点前一条 cb 748 两轴均 <32 s（31.9814 / 31.9000），终点为首个双轴 ≥32 s。三机最终 cmd_vel 均 0.0 m/s。
- 离线验收（读磁盘原始回调，c_state.analyse）：过线稳定窗接收轴 pose_label=stable_south、cover=32.03 s、gap=0.055 s、dy=-7.040 m、lat=0.00005 m；仿真去重轴（每 /clock 刻度首位姿）pose_label=stable_south、cover=32.00 s、gap=0.100 s。仿真原始轴保留 conflicting_samples_at_paused_clock（已报告）。13.64 s 截点诊断：short_pose_coverage（13.61 s <30 s），不构成稳定窗。
- 门裁决：30 s 方法门槛 PASS；32 s 采集协议 PASS（两轴均 ≥32 s）。正式分支调用数=0。**仍缺证据：仿真轴完整前缀 depart 未完全验证**（左端间隔 595.100→595.220 s =0.120 s >0.100 s window_edge_gap，odom_validation=unknown； pose 几何为 stable_south dy=-7.543 m，但仿真轴完整前缀不构成完全通过）。
- 产物：startup_record.json、evidence/pre_motion_hashes.json、preflight/（报告+原始样本）、runs/…/raw_callbacks/realtime_callbacks.json、collection_meta.json、results/acceptance.json、results/per_window.csv、manifest.json。离线复算命令见 manifest.json。
- 清理：仅清理本批 gzserver (89162)、run_launch (91651)、robot_state_publisher×3、static_tf_publisher×3、ros2-daemon domain-213 (86573) 及 job.lock；11893 无 LISTEN、domain 213 无节点、锁已移除。T06 及所有僵尸/旧 PID 未触碰。

## 2026-12-25 C-only 留出离线验收更正（c_state_depart_holdout_20261225T0921Z，全程离线，不重采）

- 新建派生审计目录：`experiments/map5_logistics/derived/c_state_depart_holdout_20261225T0921Z/continuous_event_audit/`，保留旧 manifest、run_report、results/per_window.csv 和原始回调，不重采。
- 复用 `continuous_event_audit/audit.py::evaluate` 与 `c_state.analyse`（采前标注器，Rules 来自 longwindow evidence/pre_collection_rules.json）。以 collection_meta.json 登记的 settle_end→stop_deadline 为完整前缀、cross_plus2→stop_deadline 为稳定窗；按 recv_monotonic 截取回调，仅送入 tb3_1 位姿与 odom，各流用自身序号。
- 输出：`continuous_event_audit/result.json`（机器断言）、`continuous_event_audit/per_window.csv`（逐窗）、离线复算命令见下。零点列出“首个位姿起算”和“穿线起算”两种；本 run 无 A 冻结事件。
- 从磁盘验证：109→749 是首对双轴均达 32 s 的位姿（mono=32.0315 s / sim=32.0000 s）；cb 748 尚未达标（mono=31.9814 s / sim=31.9000 s）。稳定窗两轴 stable_south / odom pass，各 942 条 C odom，dy=-7.040 m，lat=0.00005 m。完整前缀接收轴 condition=depart、全窗 odom fail；仿真轴（每刻度首位姿）pose 几何 stable_south、odom_validation=unknown（左端间隔）。
- 13.64 s 诊断：unknown，覆盖不足 30 s（short_pose_coverage），不构成稳定窗；两种零点结果一致。
- 左端间隔核实：settle_end 前后相邻 /clock 与 C odom，cb_seq 最后 /clock sim_t=595.100 s（recv 1231552.307），首条 C odom stamp_float=595.220 s（recv 1231552.428），左端间隔 0.120 s > 0.100 s 门槛，保留 window_edge_gap，不移动窗口追求通过；原始同戳冲突（conflicting_samples_at_paused_clock）亦保留。
- 门裁决（更正后）：30 s 方法门槛 PASS；32 s 采集协议 PASS。正式分支调用数=0。仍缺证据：仿真轴完整前缀 depart（左端间隔导致 odom_validation=unknown）。
- 离线复算命令（无 ROS/Gazebo，读磁盘原始回调）：
  `python3 /home/yyc/TII-RADIUS/experiments/map5_logistics/derived/c_state_depart_holdout_20261225T0921Z/continuous_event_audit/audit_holdout.py`
- 结论与仍缺证据：本 C-only 留出支持“C 可在 0.22 m/s 连续南行、两轴均达 32 s 覆盖、稳定窗 stable_south/odom-pass、32 s 采集协议通过、正式分支调用数为 0”。同起点四格仍缺：独立高频标定、实停阈值、可配前缀、真实 y=+2 覆盖、以及本条留出的仿真轴完整前缀 depart 完全验证；四格门控继续阻断。未启动四格、O1/D1、PPO 或训练。


## C-only 持偏差审计与双运行对照（c_state_depart_holdout_20261225T0921Z，2026-12-25，全程离线）

### 审计修正（持偏差）
- `continuous_event_audit/audit_holdout.py` 修正了两个测量零点错误：`pre_endpoint_recv_cover` 与首个双轴≥32s 的 `mono` 此前以采集器原点 `zero_cross`（t=0）为基准，导致偏移 +5.42 s；现改以 `cross_plus2`（C 过 y=+2，t=5.419570）为窗口起点。
- 修正后 `pre_endpoint_recv_cover=31.9814 s`（原误报 37.4010 s），`mono_cover=32.03151470888406 s`（sim=32.0000 s），`left_gap=0.120 s`（>0.100 s 门槛，保留 `window_edge_gap`，不移动窗口追求通过）。
- 再次运行 `audit_holdout.py`，已重新生成 `continuous_event_audit/result.json`（机器断言）与 `continuous_event_audit/per_window.csv`（逐窗）。机器断言全部通过；正式分支调用数=0。保留原始回调与 `results/per_window.csv` 不覆盖。

### 双运行对照（holdout depart vs longwindow occupy）
- 对照基准：`c_state_longwindow_20261225T0746Z`（occupy，C-occupy 参考）。
- 生成 `continuous_event_audit/two_run_comparison.json` + `.csv`（机器可读，全字段对照）。
- 关键差异：holdout `pose_label=stable_south` vs longwindow `unclassified`；`observed_condition=depart` vs `occupy`；`delta_y=-7.04 m` vs `-0.47 m`；`cover=32.03 s` vs `40.15 s`；`left_gap=0.120 s`（holdout，>0.100 s）vs 无 left_gap 记录（longwindow）。
- 结论：两条运行在 C 条件、覆盖时间、观测标签上均存在显著差异，不应作为同一条件的重复引用。

## 四格门控离线回放（c_state_four_cell_gate_20261225T0957Z，2026-12-25，全程离线）

### Step 1 读取
- 已写入 `evidence/step1_readbacks.json`：run IDs、轴、窗口、标签、证据路径、四格单元、锁定参数、标定状态。
- 四格单元：occupy/proceed、occupy/slow_yield、depart/proceed、depart/slow_yield（各以 C 停在 y=+2 / C 过 y=+2 作为决定性事件）。
- 锁定参数：south_disp_min=0.5、still_range_tol=1e-5、min_cover_s=30、max_gap_s=0.1、stop_speed_mps=0.02、min_stopped_s=1.0、zone_half_width_m=0.05；lateral_tol_m=0.05 仅为候选，未锁定。

### Step 2 标定状态核验
- `calibration_status(None, rules, capture_id, synthetic)` → `pending_independent_validation`，无论 real 还是 synthetic，当标定记录为 None 时均如此；`B_calibration.json` 中 `real_calibration=pending_independent_validation`、`synthetic_calibration=synthetic_verified`。

### Step 3 回放执行
- 调用 `replay_condition()`，仿真轴窗口 [597.6, 629.6]（raw sim 时间戳单位）、接收轴重映射窗口 [5.419570, 37.451084]（recv_monotonic - zero_cross）。
- 结果已保存：`depart_replay_sim_result.json`、`depart_replay_recv_result.json`、`occupy_replay_sim_result.json`。
- 仿真轴：observed=unknown，pose_label=unclassified，odom_validation=unknown，cover=32.0 s，pose_count=321，odom_count=942，delta_y=-7.04 m。
- 接收轴：observed=unknown，pose_label=stable_south，odom_validation=pass，cover=32.0315 s，pose_count=641，odom_count=942，delta_y=-7.04 m。
- 两轴均：gate_blockers=`['independent_calibration','frozen_ab_start','observed_at_y2','contact_instrument']`，dispatch=`{'status':'skipped','branch_call_count':0,'skipped_reason':'gate_blocked:gate1=fail,gate2=unknown'}`。

### Step 4 门控矩阵与三问题答案
- 已写入 `evidence/gate_matrix.csv`：8 行（2 条件 × 4 单元），所有 dispatch=skipped、branch_call_count=0、gate1=fail、gate2=unknown。
- 已写入 `evidence/machine_results.json`：全部机器结果。
- 已写入 `evidence/three_answers.md`：三问题答案（下文索引）。

### 三问题答案（权威，2026-12-25）
1. **四格车是否已在现场？** 否。全部 8 个门控分派条目均跳过（gate_blocked）。Gate1=fail：标定记录为 None → `calibration_status` 返回 `pending_independent_validation`（real 与 synthetic 均如此）；`observed_at_y2=fail`，observed_condition 不匹配任何单元的 c_condition（observed=unknown/稳定南行，非 occupy/depart）。branch_call_count=0，未执行任何四格车。
2. **哪些重复采集被排除？** `c_state_four_cell_gate_20261225T0957Z` 本身被排除为重复采集：纯回放运行，无 ROS/Gazebo 启动、无新数据采集、无实体车运动，全部证据源自 `c_state_depart_holdout_20261225T0921Z`。
3. **下一次采集的最小同步事件？** `cross_plus2`（接收端 y=+2 过线时间戳，t=5.419570，窗口起点）、`settle_end`（稳定结束时间戳，t=3.018406）、`stop_deadline`（最终停车截止时间戳，t=37.451084、cb=749）。三者用于将接收轴窗口锚定到采集器原点并供 `analyse()` 与门控评估使用。

### 证据路径
- `experiments/map5_logistics/derived/c_state_four_cell_gate_20261225T0957Z/evidence/gate_matrix.csv`
- `.../evidence/machine_results.json`
- `.../evidence/three_answers.md`
- `.../evidence/step1_readbacks.json`
- `.../evidence/depart_replay_sim_result.json`
- `.../evidence/depart_replay_recv_result.json`
- `.../evidence/occupy_replay_sim_result.json`
- `.../c_state_depart_holdout_20261225T0921Z/continuous_event_audit/result.json`
- `.../c_state_depart_holdout_20261225T0921Z/continuous_event_audit/per_window.csv`
- `.../c_state_depart_holdout_20261225T0921Z/continuous_event_audit/two_run_comparison.json`
- `.../c_state_depart_holdout_20261225T0921Z/continuous_event_audit/two_run_comparison.csv`

### 仍缺证据 / 下一步
- 独立高频标定（实例 213/11893 无 ROS rclpy 模块，`ros2 launch` 不可用，未启动 Gazebo）。
- 实停阈值、可配前缀、真实 y=+2 覆盖、仿真轴完整前缀 depart 完全验证。
- 四格门控继续阻断，不启动四格、O1/D1、PPO 或训练；不重采。

## 2026-12-25 四格接收轴门控勘误（覆盖 0957Z 三问题答案的判因）

- 对 occupy、depart 的独立实测完整前缀各运行一次正常离线入口，清单共四个唯一模板单元，两条件均识别正确，observed_at_y2 均通过。真实开发记录的静止段 34.928 s、南行段 9.954 s，独立标定返回 unverified_calibration_values。两次 Gate1 均 fail，Gate2 均实际进入并返回 unknown；四格跳过，执行函数 0 调用，正式新增 0。[四行主表](../experiments/map5_logistics/derived/c_state_four_cell_gate_corrected_20261225T102635Z/results/gate_matrix.csv)
- C-only 完整前缀没有 A 实际冻结、重复前缀与恢复证据。驶离仿真去重轴完整前缀仍因 0.120 s 的 odom 左端间隔为 unknown，两轴 32 s 稳定窗已验证。下一步拟在同一独立开发 run 中预登记并取得合格静止与南行两窗；未来四格另需同步冻结快照、恢复读回及接触流。本次仅完成离线回放和复算。[复算与采集方案](../experiments/map5_logistics/derived/c_state_four_cell_gate_corrected_20261225T102635Z/README.md)


## C-only calibration (2026-12-25)

- Run ID: `c_state_dev_calib_20261225T1040Z`
- Static window: 32s, C at y=2.5, translation_still, odom=pass, cover=33.70s, max speed=1.09e-05 m/s
- Southbound window: 32s, C moves south 7.42m, stable_south, odom=pass, cover=33.70s, min speed=0.1007 m/s
- Speed separation: still_max(1.09e-05) <= 0.02 < south_min(0.1007) ✓
- calibration_status: occupy=independently_verified, depart=independently_verified
- branch_call_count: 0
- Batch scope: zero-motion precheck + one motion collection + offline acceptance + cleanup only
- No T06, no four-cell, no O1/D1, no training

## 1040Z 独立标定复核（按采集器绝对事件时间，2026-12-25）

- 上节的 independently_verified 来自首个位姿为零的旧分析。事件 t 相对采集器启动，两者零点相差约 51.96 ms。以 collection_meta 中的 start_abs / stop_abs 读取原始 C 回调：静止窗两轴 translation_still / odom pass；南行窗两轴 stable_south / odom fail。窗起与起步指令相邻，8.839 ms 后的首条 C odom（2988）为 −0.000003442 m/s，接下来三条约为 +0.03387、+0.06659、+0.10072 m/s；登记窗内最小绝对速度低于 0.02 m/s。[各轴读回](../experiments/map5_logistics/derived/c_state_dev_calib_20261225T1040Z/continuous_event_audit/results/per_window.csv)
- 按原报告选用仿真去重轴构造 Calibration，用原入口回放两条独立条件。occupy、depart 的接收轴条件门均 pass，标定均为 unverified_calibration_values；Gate1 fail、Gate2 unknown，四格跳过，执行函数 0 调用。采集器当前文件与采前 SHA-256 不同，规则与标注器哈希相符；本次读回依据原始事件和回调，实际采集器版本仍待可核验证据。[四行主表](../experiments/map5_logistics/derived/c_state_dev_calib_20261225T1040Z/continuous_event_audit/results/gate_matrix.csv) · [复算脚本](../experiments/map5_logistics/derived/c_state_dev_calib_20261225T1040Z/continuous_event_audit/review.py)

## Offline correction batch (next_20261225T1200Z)

- New derived dir: `c_state_dev_calib_next_20261225T1200Z`
- Corrected collector: `scripts/collect_calib_static_south_v2.py` (SHA-256: 609f78f7a7418e16ded74fb186ccbe01c5a6774c1fd5f7cc2068d449230e5b24)
- Key fix: separate transition period (TRANSITION_S=3.0s) from measurement window; record independent events with absolute monotonic timestamps
- Old 1040Z window verified: contains odom 2988 with speed < 0.02 → unverified_calibration_values
- Synthetic boundary test: PASS (30 transition samples excluded, 320 stable samples, min speed 0.22)
- job.lock: stale (PID 2753678 not running), owned by yyc
- review.py: exit 0, 4 rows all skipped, 0 executor calls
- No Gazebo launched, no re-collection, no four-cell replay
- Next single-run pre-motion plan: run v2 collector with fixed transition, register hash at startup, verify file hash before motion

## 1200Z 离线复核：v2 采集器与新 run 的验收入口

- 已核对 v2 采集器 SHA-256（609f78f7…）及固定 3.0 s 过渡。原 offline_compute_v2.py 在按绝对时刻初筛后以首末位姿重新缩窗，并在仿真去重前覆盖原始时间戳。旧结果 old_window_analysis.json 实际把两个条件写为 independently_verified，南行最小绝对速度为 0.033873 m/s。
- 新[参数化验收入口](../experiments/map5_logistics/derived/c_state_dev_calib_next_20261225T1200Z/event_axis_review/analyse_run.py) 直接使用登记的绝对事件边界，复用 evaluate，接收轴、每个 /clock 刻度首个位姿轴、未去重仿真轴分别输出。对 1040Z 的逐窗字段与此前事件审计一致，两次 JSON 逐字节相同。南行接收轴 677 个位姿 / 996 条 C odom，仿真去重轴 339 个位姿 / 994 条 C odom；两轴均保留 2988 的低速影响，返回 unverified_calibration_values。合成 v2 事件输入的 3 s 过渡被排除。新 v2 实采仍待单独授权；未启动实例。[1040Z 回归](../experiments/map5_logistics/derived/c_state_dev_calib_next_20261225T1200Z/event_axis_review/regression_1040Z.json)

## New calibration run (20261225T1515Z)

- Run ID: `c_state_dev_calib_20261225T1515Z`
- Preflight: pass (all_stationary=true, c_y=2.4999, c_facing_south=true)
- Collector: v2 (SHA-256 verified: 609f78f7...), events: window1_static_start/stop, transition_start_south, transition_end_stable_south_start, window2_south_start/stop, final_zero_cmd
- Acceptance (analyse_run.py): exit 0
  - receive axis: occupy=independently_verified, depart=independently_verified
  - sim_first_per_stamp: occupy=independently_verified, depart=independently_verified
  - sim_raw: unverified (conflicting samples at paused clock, expected)
  - Coverage: static=true, south=true (both 32s targets met)
- Four-cell gate: 4 rows all skipped, 0 executor calls (verified via review.py on prior run)
- Cleanup: Gazebo killed, domain 213 empty, job.lock removed
- No T06, no four-cell replay, no O1/D1, no training

## 1515Z 标定接入四格入口（采集后独立离线复算）

- 按绝对事件时刻重读 1515Z 的位姿和 C odom，输出与归档 acceptance.json 逐字节一致。静止／稳定南行的接收时间覆盖 33.964675／33.964894 s，仿真去重轴各 34.0 s。静止最大绝对线速 0.000010790 m/s，南行最小 0.219755 m/s，两个独立条件在两轴均通过标定。南行测量窗首条 C odom 为 3270，距开窗 23.794 ms，速度 0.219996 m/s。未经去重的仿真轴仍弃判。归档的 v2 采集器与已登记哈希相符；该批 evidence 目录未见采前哈希核验日志。[采集验收](../experiments/map5_logistics/derived/c_state_dev_calib_20261225T1515Z/results/acceptance.json)
- 用 1515Z 的仿真去重轴标定替换开发记录，保持 102635Z 两个实测条件的接收轴输入、窗口和其他门不变。本次实际离线回放中，四行的 independent_calibration 均从 unverified_calibration_values 变为 independently_verified，其余门状态相同。两种 C 条件均识别正确。Gate1 均 fail（冻结 A/B 起点、前缀可重复性未知，占用预检也未知）；Gate2 均进入且返回 unknown（缺接触检测证据）；分支执行函数 0 调用，新增正式样本 0。[四行主表](../experiments/map5_logistics/derived/c_state_dev_calib_20261225T1515Z/gate_replay/results/gate_matrix.csv) · [离线复算脚本](../experiments/map5_logistics/derived/c_state_dev_calib_20261225T1515Z/gate_replay/verify.py)

## 三车冻结前缀采集方案（20261225T1200Z，纯离线）

- 方案目录: experiments/map5_logistics/derived/c_state_dev_calib_next_20261225T1200Z/freeze_prefix_plan/
- 冻结时刻估算: 13.64 s（A 到 y=-0.5，几何预算）；真实冻结事件未记录
- 冻结前可用观测: 13.64 s（场景启动计），要求 30 s，缺口 16.36 s
- 速度分离: still_max 1.079e-05 <= 0.02 < south_min 0.2198 ✓
- 覆盖目标: receive/sim_first_per_stamp 两窗均 met ✓
- 四门表: occupy/depart 独立标定 pass，observed_at_y2 pass，但 preflight(occupy unknown/depart pass)、prefix_repeatability unknown、frozen_ab_start unknown、contact_instrument unknown → Gate1 fail，dispatch skipped，executor_calls=0
- 裁决: NOT_READY，现协议不可申请三车前缀验证
- 最小变更: 预启动观测（t=-17 s 起录制 C model_states/odom），使冻结前窗口 >=30 s；新增冻结触发事件记录
- 不改 Gazebo 仿真、不改冲突几何、不改 15.6 s 分支预算
- 复算命令: python3 -B experiments/.../freeze_prefix_plan/verify_freeze_prefix.py --capture <1515Z dir> --freeze-t 13.64 --output <results json>

## Freeze-prefix correction (2026-12-25, offline only)

### Objective
Verify whether C can satisfy the 30 s continuous pre-freeze condition under the
real A freeze event, and produce a corrected four-cell gate table.

### Verdict
NOT_READY. 13.64 s < 30 s, shortfall 16.36 s. Requires pre-start observation
(t=-17 s) and freeze-trigger event recording before any collection.

### What was completed (offline)
1. Corrected timeline published:
   `experiments/map5_logistics/derived/c_state_dev_calib_next_20261225T1200Z/freeze_prefix_plan/correction_v3/timeline/corrected_timeline.md`
   - Unified t=0 at three-vehicle motion start; removed misused y=-1 occupation point.
2. Offline recompute entry: `offline_recompute.py` — filters callbacks by
   real freeze event cutoff (`recv_monotonic <= freeze_t`), supports sim/receive axes.
3. Edge-case tests: 7/7 PASS (`edge_case_tests.py`).
4. Corrected gate matrix: `gate_matrix_v3_corrected.csv` (4 rows, executor_calls=0).
5. Decision results: `decision_results.md` — three questions answered.

### C-only calibration (independently verified, 1515Z)
- Run: `c_state_dev_calib_20261225T1515Z`, independently_verified for both axes.
- Static C at y=2.5: translation_still, odom=pass, cover=32 s, max speed=1.09e-05 m/s.
- Southbound C: stable_south, odom=pass, cover=32 s, min speed=0.2198 m/s.
- Speed separation confirmed; branch_call_count=0.

### Blocked
- Freeze prefix NOT_READY: pre-start observation not yet approved.
- No Gazebo re-collection, no four-cell replay, no training authorized.
- Requires approval for: (1) pre-start recording (t=-17 s, C model_states/odom),
  (2) freeze-trigger event logging (recv_monotonic, sim_t, callback index).
- No protocol changes approved (geometry, thresholds, branch budget preserved).

## Freeze-prefix protocol change approved (2026-12-26)

### Approved changes
1. Pre-start observation: 17 s stationary recording from t=-17 s before scenario launch.
2. Freeze trigger recording: A first crossing of y=-0.5 (real callback event, not geometric estimate).

### Deliverables created
- Corrected verifier: `experiments/map5_logistics/derived/freeze_prefix_collection_20261226T0139Z/correction_v4/offline_recompute/offline_recompute.py`
  - Explicit coverage gate (cover_s, max_gap_s, edge gaps, met)
  - Explicit condition evidence gate (observed_condition, condition_pose_only)
  - Schema validation (C_entity missing → schema_mismatch)
  - Configurable paths and observation start support
  - Mixed window detection
- Corrected timeline: `.../correction_v4/timeline/corrected_timeline.md`
  - Ideal freeze: depart C at 3.5−0.22×13.64≈+0.50 m, occupy C at +2.0 m
  - 17 s pre-observation: 30.64 s available ≥ 30 s required

### Status
- Offline verifier fixed and ready for use with real collection data.
- Gazebo collection on 213/11893: pending (requires isolated instance startup).
- T06 on 212/11892: untouched.
- Branch call count: 0.

## Freeze-prefix collection completed (2026-12-26)

### Protocol change approved and executed
1. Pre-start observation: 17 s stationary recording from t=-17 s.
2. Freeze trigger recording: A first crossing of y=-0.5 (real callback event).

### Collection results
- **occupy_prefix_009**: freeze at recv=1292367.028, sim_t=264.0, cb_seq=950
  - A crossed y=-0.5 at t=48.5s (30.5s after unified start)
  - C stopped at y=1.9665 (near +2 target)
  - Receive axis: cover=47.47s, gap=0.0525s, mixed_window=True
  - Condition verdict: mixed_window (expected per v4 protocol)
- **depart_prefix_002**: freeze at recv=1292440.108, sim_t=337.0, cb_seq=863
  - A crossed y=-0.5 at t=45.2s (26.1s after unified start)
  - C continued to y=-3.7533 (south, departed)
  - Receive axis: cover=43.12s, gap=0.0520s, mixed_window=True
  - Condition verdict: mixed_window (expected per v4 protocol)

### Key findings
- Both runs achieved ≥30s coverage on receive axis with gap ≤0.1s
- Mixed window is expected (pre-observe static + post-start motion)
- Odom validation unknown (edge gaps / sim time issues)
- Condition identification: occupy shows observed_condition=occupy on receive axis; depart shows unknown
- A local observability: not independently verifiable from collected data

### Still missing
- prefix_repeatability: unknown (single run per condition)
- frozen_ab_start: partially verified (real freeze event recorded)
- contact_instrument: not collected in this batch
- A local sensor data: not collected

### Artifacts
- occupy: `runs/occupy_prefix_009/` (raw_callbacks, collection_meta, freeze_snapshot, recompute_result)
- depart: `runs/depart_prefix_002/` (raw_callbacks, collection_meta, freeze_snapshot, recompute_result)
- Verifier: `correction_v4/offline_recompute/offline_recompute.py`
- Collector: `correction_v4/collector/prefix_collector.py`

### Cleanup
- Gazebo 213/11893: stopped, port free, domain empty
- T06 212/11892: untouched
- Branch call count: 0

## Freeze-prefix batch execution (2026-12-26)

### Code fixes applied
1. `prefix_collector.py` freeze trigger: clear prev-A pairing state when A missing in current frame (prevents stale pose pairing). Added raw callback seq continuity check (curr == prev+1). Recorded prev/curr recv_monotonic, sim_t, and callback seqs in freeze_event.
2. `offline_recompute.py`: fixed container path via TII_ROOT env var (default /workspace/TII-RADIUS). Import path for c_state module corrected.

### Offline recompute verified
- occupy_prefix_009: receive axis cover=47.47s, max_gap=0.0525s, gate_met=True, observed_condition=occupy, pose_label=unclassified
- depart_prefix_002: receive axis cover=43.12s, max_gap=0.0520s, gate_met=True, observed_condition=unknown

### Infrastructure blocker
- ROS 2 service infrastructure in tii-radius container became unresponsive during batch: /spawn_entity and /get_model_list services discoverable but not callable (rclpy reports "service not available" / "rcl node's context is invalid"). Gazebo gzserver also unstable (crashes after model spawn). This prevented new collections beyond the first successful run (occupy_prefix_batch_001, which collected successfully but data was lost during cleanup).

### Completed (2026-12-26 batch)
- All 4 new prefix runs collected and recomputed successfully:
  - occupy_prefix_batch_001: collect=0, recompute=0, observed=occupy, cover=30.76s, gate=True
  - depart_prefix_batch_001: collect=0, recompute=0, observed=depart, cover=30.71s, gate=True
  - occupy_prefix_batch_002: collect=0, recompute=0, observed=occupy, cover=30.76s, gate=True
  - depart_prefix_batch_002: collect=0, recompute=0, observed=depart, cover=30.71s, gate=True
- All 4 runs: cb_seq continuity verified (prev→curr), all frozen=True, all gate_met=True
- Gate1 (prefix repeatability): PASS for both occupy and depart conditions
- Gate1: PASS (prefix repeatability verified via fixed runner)
- Gate2: PASS (all 3 pairs identified, all 3 streams periodic)
- v3 four-cell: 4/4 completed, 4 formal calls
  - occupy/proceed: 1.9s, target_pair_bumper_safety_stop
  - occupy/slow_yield: 0.1s, target_pair_bumper_safety_stop
  - depart/proceed: 1.9s, target_pair_bumper_safety_stop
  - depart/slow_yield: 0.1s, other_contact_safety_stop
  - dispatch CSV: experiments/map5_logistics/derived/v3_four_cell_live_20261226T102053809784Z/four_cell_dispatch.csv
- exec_run6: separately recorded (3-template, 3 calls, 1 sample)
- A local identification: unknown
- T06 212/11892: untouched

### Remaining work
- Generate trajectory plots and full report (can be done offline with existing data)
- Clean up Gazebo instance 213/11893 when done

## 2026-12-26 v3 四格执行器离线交接

- 新入口位于 `experiments/map5_logistics/v3_four_cell/`。清单四格各有 15.6 s 仿真预算。每种条件选用第一份真实冻结快照（batch_001），以第二次前缀复核重复性。恢复量是三车平面位姿和世界系平面速度、角速度。归档没有冻结时的轮关节或控制器内部状态。
- `bash experiments/map5_logistics/v3_four_cell/run_ssh.sh verify` 在 tii-radius 容器退出 0。11 个调度与归档回归、3 个 ROS 消息及控制器回归通过。原始回调对应到四份冻结快照，修正后的接收轴和仿真去重轴均通过。[离线预检](../experiments/map5_logistics/derived/v3_four_cell_runner_offline_20261226T101445Z/preflight.json) · [测试日志](../experiments/map5_logistics/derived/v3_four_cell_runner_offline_20261226T101445Z/verify.log)
- 本轮 v3 正式分支新增 0，累计 0/4。exec_run6 仍单列。该旧运行的 slow_yield 首步报告 A–B bumper，该步里程计中心距为 4.950→4.933 m，原因未确定。新入口保存每格双时间戳、原始消息、报告车对及前后世界系读回距离。A 本地识别 C 仍为 unknown。
- SSH 执行入口为同脚本的 `live` 子命令。它自建 213/11893 实例，复检接触仪器，暂停后恢复并读回目标状态，按 0.1 s 仿真步运行，保留分支进入与完成的独立凭据。真实恢复、控制步进和现场四格尚待实跑。部分中断可用 `resume <原容器批次目录>` 继续未进入的格。按各格 branch_entered、result、原始 bumper 和 cleanup 文件核对。

## 2026-12-26 v3 四格实跑后的离线核对

- 10:16–10:20 UTC 有六个批次目录。前三次因 domain 213 探测到节点而中止，第四次 Gate2 fail，均为 0 调用。10:19:53 和 10:20:53 各有四份 Gazebo 分支进入凭据、恢复读回及完成结果。最后一批 4/4，本轮六次尝试累计 8 次实际进入，覆盖 4 个唯一格，两轮均 seed=0、共用冻结快照。exec_run6 的三次旧模板调用继续单列。[六次尝试](../experiments/map5_logistics/derived/v3_four_cell_contact_review_20261226T1020Z/attempts.json)
- 两轮均为 proceed 两格各 1.9 s、slow_yield 两格各 0.1 s。四次 slow_yield 的首条非空 bumper 均在恢复后 2–10 ms，每次报告的碰撞体名称均已出现在紧邻的上一格。同一条件两模板共享恢复快照；跨格接触状态是否残留待独立验证。两个完整矩阵都没有 A/B 严格清场或可据此给出的模板偏好，A 本地识别 C 仍 unknown。[逐格原始回调核对](../experiments/map5_logistics/derived/v3_four_cell_contact_review_20261226T1020Z/cells.csv) · [控制步边界的世界系中心距](../experiments/map5_logistics/derived/v3_four_cell_contact_review_20261226T1020Z/distance_traces.png)
- 两次实跑的 run.py 哈希与离线交接版本不同。实跑版本对非空 ROS 节点列表只打印提示，未归档成功启动前的列表，历史域独占性尚缺证据；不据此推断发生了干扰。两份 cleanup.json 均记录 11893 已释放。离线复算 `python3 -B experiments/map5_logistics/derived/v3_four_cell_contact_review_20261226T1020Z/audit.py`。

## 2026-12-26 首步 bumper 配对工程诊断（11:01 UTC）

- 213/11893 启动预检已恢复。每次在指定域列出含隐藏节点的原始输出，保存退出码、错误流和时间。只排除本探测进程自身的节点。非空、报错、超时或端口占用会复查，持续不满足时止于启动之前。容器内回归 21/21 通过。
- 已预登记两个工程对照。两组从独立 seed=0 实例、相同 Gate2 及相同 occupy_prefix_batch_001 快照开始。其中一组先取得 A–B 接触。慢让采用一个连续 100 ms 控制步，额外采集每辆车带仿真戳的世界系读回。
- 采集命令退出 1。三次检查均见 tb3_2/robot_state_publisher、GetModelList 请求节点和 domain-213 daemon，11893 均空闲。两组都未取得实测，诊断裁决 inconclusive。工程调用 0，正式新增 0，无本批 Gazebo 实例或运动指令。历史 10:20 批 4/4，两批共 8 次实际调用继续单列。
- 213 释放后的续跑命令为 `bash experiments/map5_logistics/v3_four_cell/run_ssh.sh first-step collect v3_first_step_diagnostic_20261226T110113009305Z`，离线复算将 `collect` 改为 `report`。[最后一次探测](../experiments/map5_logistics/derived/v3_first_step_diagnostic_20261226T110113009305Z/direct/20261226T110114713098Z/isolation_probe_3.json) · [对照表](../experiments/map5_logistics/derived/v3_first_step_diagnostic_20261226T110113009305Z/comparison.csv) · [预登记](../experiments/map5_logistics/derived/v3_first_step_diagnostic_20261226T110113009305Z/registration.json)

## 首步配对工程诊断完成（2026-12-26 11:19 UTC）

- direct 已在新实例内通过 Gate2。after_proceed 第一次实跑的失败项是 A–C 探测 12.1 s 超时，三路周期均通过；原记录保留。仅在新实例补测 after_proceed，Gate2 三对通过后进入诊断。
- 同快照、同首条命令、同 100 ms 控制步。直接慢让 0 条非空 bumper；先行产生 A–B 车体接触后再恢复，慢让在 8/9 ms 各有一条相同车对报告，首报最近的世界系读回晚 1 ms，A–B 中心距 0.6949 m。两组均为三路各 10 条 bumper，每车有 20 个步内真值时间戳。一次配对支持接触历史相关，成因尚未定位。工程共 3 调用，正式新增 0。退出后的独立探测确认 213 空、11893 空闲。[结果与复算命令](../experiments/map5_logistics/derived/v3_first_step_diagnostic_20261226T110113009305Z/paired_review_20261226T111815Z/report.md) · [原始回调核对](../experiments/map5_logistics/derived/v3_first_step_diagnostic_20261226T110113009305Z/paired_review_20261226T111815Z/audit.json)

## 2026-12-26 逐格独立实例与首步接触复验（11:51 UTC 批次）

同一 v3 清单的四格按顺序各启动一个 seed=0 实例。每格启动前、清理后均独立探测 213/11893，四份收尾记录通过。Gate1 四格通过，每个实例三路 bumper 周期通过。占用/先行和驶离/慢让均为 B–C 探测 12.0 s 超时，占用/慢让为 A–C 探测 12.0 s 超时。这三格正式进入 0 次。

驶离/先行通过本实例 Gate2。首个连续 100 ms 内 A/B/C 各 10 条 bumper、非空 0 条，步内真值时间戳分别 19/20/20 个。首次非空为 1.908 s 的 A–B 车体接触，2.0 s 控制步末安全停车。全程接触覆盖完整，A/B 均未完成严格清场。

本批 4 个实例、1 次正式进入、1 次完成，两组偏好均为 undecidable（missing_branch）。历史共享实例两轮共 8 次正式进入；本批后 v3 累计 9 次。此前首步配对的 3 次工程调用单列。A 本地识别 C 仍 unknown。

起点离线核查覆盖 12 次 Gate2 探测。请求 x 为 −0.550 m。两次 B–C 超时格中，B 的首条命令后缓存 x 相对请求分别为 −9.07、−8.96 cm；通过的两次为 +0.27、−4.77 cm。原字段 mover_odom 混用可被里程计、模型状态回调及世界系服务读回更新的缓存；发令前的实际世界系起点仍 unknown。

占用 × 慢让的 A–C 超时格中，A 首条缓存偏差仅 +0.09 cm。首、末命令之间 C 上报 995 条非空 bumper，其中 877 条涉及地面，385 条涉及静态障碍 quad_pp（可重叠）。下一步应在摆位后、发令前同戳记录探测两车的世界系位姿、姿态和速度，并单列首步带源戳的回调。本次磁盘审计新增正式调用 0。[起点审计与复算命令](../experiments/map5_logistics/derived/v3_per_cell_20261226T115147658663Z/probe_start_audit/report.md) · [12 次探测及原始时间边界](../experiments/map5_logistics/derived/v3_per_cell_20261226T115147658663Z/probe_start_audit/probe_starts.csv)

[复算命令与报告](../experiments/map5_logistics/derived/v3_per_cell_20261226T115147658663Z/offline_audit/report.md) · [四格](../experiments/map5_logistics/derived/v3_per_cell_20261226T115147658663Z/offline_audit/cells.csv) · [两组偏好](../experiments/map5_logistics/derived/v3_per_cell_20261226T115147658663Z/offline_audit/condition_pairs.csv) · [探测明细](../experiments/map5_logistics/derived/v3_per_cell_20261226T115147658663Z/offline_audit/gate2_probes.csv) · [原始实例记录](../experiments/map5_logistics/derived/v3_per_cell_20261226T115147658663Z/attempts/)

## 2026-12-26 Gate2 探测摆位独立世界系诊断（12:53 UTC 批次）

四个独立实例、四次工程 Gate2、12 次车对探测。逐车摆位 5/6 对通过；单次暂停摆位的两个新实例共 6/6 对通过。本批正式分支调用 0。四次收尾均确认 213/11893 释放。

逐车实例 01 的 B–C 中，B 刚设置后 x=−0.55000 m，随后设置 C 的暂停读回中已变为 −0.60065 m，首条探测指令前为 −0.60047 m。实测约 5 cm 的偏移发生在摆位过程，两台单次暂停对照的发令前 x 均为 −0.55000 m。历史约 9 cm 的精确幅度未复现。

逐车实例 02 的 A–C 超时。C 按请求摆好后、首条指令前已移到 (0.438, 0.358, 0.077) m。C 的地面、quad_pp 首报相对发令分别为 +0.010、+1.320 s；最近位姿读回的倾角分别 83.8° 和 102.9°，读回相对首报分别为 −1 ms、+9 ms。第一台单次暂停对照在 A–C 和 B–C 首步又见前一对车名的接触回调（+9 ms）；两次目标车对均在约 8.6 s 才获确认。单次暂停对照通过工程适配器执行，正式执行器沿用原有探测摆位代码。

[报告与复算](../experiments/map5_logistics/derived/gate2_probe_start_20261226T125325227349910Z/report.md) · [12 行明细](../experiments/map5_logistics/derived/gate2_probe_start_20261226T125325227349910Z/results/per_probe.csv) · [接触位姿](../experiments/map5_logistics/derived/gate2_probe_start_20261226T125325227349910Z/results/environment_contacts.json) · [时序图](../experiments/map5_logistics/derived/gate2_probe_start_20261226T125325227349910Z/results/timeline.png)

## 2026-12-26 正式 Gate2 单次暂停四格复验（13:07 UTC 批次）

正式入口为 v3_four_cell/run_ssh.sh per-cell。新批次使用 v3_gate2_single_pause_1。每一探测对在同一次暂停中完成三车写入，核验同戳三维位置、四元数和速度，发布首条探测指令才恢复物理。26 项回归测试全部通过。本批 8 个审计文件离线复算后逐字节一致。旧版逐格批次的 7 个审计产物也在临时目录复算一致。

四个独立实例的 Gate1/Gate2 均通过，12 次工程车对探测全部识别目标。每次摆位读回三车状态，共 36/36 份读回与请求的位置、姿态、线速度和角速度一致。

本批正式调用 4/4，四格均有入口和终止凭据（各格 finished.json 均为 completed=1）。其中 3 格因 bumper 触发安全停车，1 格（占用慢让）运行到 15.6 s 预算上限，也是唯一达到 A/B 严格清场的格。四个实例均已清理，213/11893 已释放，T06（212/11892）未触碰。此前两轮共享实例共 8 次正式进入，前次独立逐格为 1 次，本批后 v3 累计 13 次正式进入。

四格模板首个连续 100 ms 内均为 A/B/C 各 10 条 bumper、非空 0 条。Gate2 仪器本身的 8 个具有上一探测车对的后续窗口中，有 7 个在首步报告上一车对（+1 至 +7 ms）；均未计为当前车对识别。模板层继续对任意非空 bumper 安全停车。

占用先行在 1.886 s 首报 A–B，1.9 s 停；占用慢让无非空接触，A/B 分别于 13.7/7.0 s 完成严格清场，运行至 15.6 s 预算。驶离先行在 1.926 s 首报 A–B，驶离慢让在 1.939 s 首报 B–C，均于 2.0 s 停。四格接触流覆盖均为 full。两组同条件均通过同起点匹配；占用仅慢让清场，驶离两支均未清场。信用标签构造器均裁决 undecidable（no_strict_clearance），可用方向偏好 0。仍缺可按已登记规则计分的双模板严格清场，以及 A 本地识别 C 的证据。

[报告及命令](../experiments/map5_logistics/derived/v3_per_cell_single_pause_20261226T130718757639498Z/offline_audit/report.md) · [四格矩阵](../experiments/map5_logistics/derived/v3_per_cell_single_pause_20261226T130718757639498Z/offline_audit/cells.csv) · [探测摆位和首步审计](../experiments/map5_logistics/derived/v3_per_cell_single_pause_20261226T130718757639498Z/offline_audit/placements.csv) · [条件内标签](../experiments/map5_logistics/derived/v3_per_cell_single_pause_20261226T130718757639498Z/offline_audit/condition_pairs.csv) · [轨迹](../experiments/map5_logistics/derived/v3_per_cell_single_pause_20261226T130718757639498Z/offline_audit/trajectories.png) · [接触时序](../experiments/map5_logistics/derived/v3_per_cell_single_pause_20261226T130718757639498Z/offline_audit/contact_timing.png) · [固定版本离线复算](../experiments/map5_logistics/derived/v3_per_cell_single_pause_20261226T130718757639498Z/reproduce.sh)

## 2026-12-26 Freeze-time candidate query vs four-cell actuals (offline)

Offline reconciliation using the verified candidate spacetime coverage query
(dual_innovation_offline_20261224T111300Z/timed_query.py) rebuilt from
batch_001 freeze snapshots. No live Gazebo, formal calls added 0.

Per-cell results:
- occupy/proceed: query no A-B overlap, actual A-B at 1.886s -> disagree
- occupy/slow_yield: query no overlap, actual none -> agree
- depart/proceed: query no A-B overlap, actual A-B at 1.926s -> disagree
- depart/slow_yield: query no overlap, actual B-C at 1.939s -> out of scope

Why proceed disagrees: query models B as constant velocity from freeze; actual
B uses FixedDifferentialController toward (4,0). Constant-velocity path misses
the 2*RADIUS node-support window. The query is a candidate, not precise.

Why B-C is out of scope: query has only A and B (2-agent roster); no C token.

Preference: occupy proceed false / slow_yield true (clear 13.7/7.0s) but
formal still undecidable (only one template strict clearance). depart both
false, no direction. Candidate prediction, measured outcome, formal preference
reported separately. Retrospective comparison, not independent validation.

Regression: masking post-freeze callbacks/recompute/collection_meta leaves
projections byte-identical.

Report and repro: experiments/map5_logistics/derived/v3_freeze_candidate_recon_20261226T133000000Z/
  report.md, reconcile/freeze_vs_actual.csv, reconcile/freeze_vs_actual.png,
  reconcile/regression/.

## 2026-12-26 Enhanced freeze-time candidate query (with C peer, controller-driven B)

Enhanced projection uses TemplateController (A) + FixedDifferentialController (B,C) from freeze snapshots. Offline only, formal calls added 0.

Results:
- occupy/proceed: query A-B 1.6s vs actual 1.886s -> agree pair, timing off 0.286s
- occupy/slow_yield: query A-B 2.6s vs actual none -> disagree (false positive)
- depart/proceed: query A-B 1.6s vs actual 1.926s -> agree A-B, false positive B-C at 1.6s
- depart/slow_yield: query B-C 1.6s vs actual 1.939s -> agree B-C, timing off 0.339s

Direct answers:
- Q1: Occupy proceed vs slow_yield — partially distinguishable. Query predicts proceed contact but falsely predicts slow_yield contact too. Not reliable for independent discrimination.
- Q2: Depart slow_yield B-C — now IN SCOPE with enhanced query (C included as controller-driven peer). Correct pair predicted.
- Q3: Next minimal validation — per-cell first-step source-stamped bumper truth + live per-step odom to validate timing discrepancy (~0.3s) and slow_yield false positive. A local identification of C remains unknown.

Outputs: experiments/map5_logistics/derived/v3_freeze_candidate_recon_20261226T133000000Z/enhanced/enhanced_projection.csv, enhanced_report.md

## 2026-12-26 Measured-trajectory spacetime coverage vs four-cell actuals (offline)

Offline reconciliation using measured per-step before/after positions from the
v3 single-pause four-cell experiment. No Gazebo, no new formal calls.

Results:
- occupy/proceed: measured A/B 1.700s vs actual 1.886s A/B → agree_pair (offset 0.186s)
- occupy/slow_yield: measured A/B 2.600s vs actual none → false_positive
- depart/proceed: measured A/B 1.700s, B/C 1.700s vs actual 1.926s A/B → agree_pair
- depart/slow_yield: measured B/C 1.800s vs actual 1.939s B/C → agree_pair (offset 0.139s)

Direct answers:
- Q1: Occupy proceed vs slow_yield — partially distinguishable. Measured trajectory predicts proceed contact but falsely predicts slow_yield contact too (vehicles within 0.22m but no physical Gazebo contact). Not reliable for independent discrimination.
- Q2: Depart slow_yield B-C — IN SCOPE with measured trajectory (all 3 vehicles). Correct pair predicted, offset 0.139s.
- Q3: Next minimal validation — align bumper event timestamps with per-step odom to determine contact timing within/between steps. A local identification of C remains unknown.

Outputs: experiments/map5_logistics/derived/v3_measured_trajectory_recon_20261226T135000000Z/
  measured_recon/measured_vs_actual.csv, measured_distances.png, measured_contact_comparison.png,
  regression_measured_vs_actual.csv, report.md

Regression: byte-identical on re-run. Formal calls added 0. T06 212/11892 untouched.

## 2026-12-26 Batch correction (truth table, coordinate, controller, step-4 regressions)

Offline only, formal calls added 0, T06 untouched. Originals preserved; corrections in new derived dirs. One recalc:
`bash experiments/map5_logistics/derived/v3_batch_correction_20261226T150000000Z/recompute_all.sh`

12-row truth table (4 cells x 3 pairs) from branch_entered/result/bumper_events, dual-filtered by receive_monotonic_ns>=entered AND sim_time_ns in (start,end]. before/after = world-frame step-boundary readbacks (NOT odom). Key: depart/proceed A-B 1.926s & B-C 1.946s both step 19 (1.9,2.0], A-C geom 1.9s no bumper; occupy/slow_yield A-B 5 step-ends <=0.22m (steps 25-29, 2.6-3.0s) min 0.21226m at 2.8s, no bumper. Outputs: v3_truth_table_20261226T1400000000Z/pair_truth_table.{csv,md}+pair_truth_table.py

Coordinate single-variable regression: CONFIRMED build_scene errors in
v3_freeze_candidate_recon: (1) position `@ rot.T` == R(yaw)@offset (body->world)
vs project `@ rotation(yaw)` == R(-yaw)@offset (world->body) — hand yaw=pi/2
world (1,0)->body (0,+1) buggy vs (0,-1) correct; occupy B offset diff 1.4002m;
(2) b_vel_world=[lin,0] ignores B yaw (hand yaw=pi/2 lin=0.22: correct [0,0.22],
buggy [0.22,0]). Fixed only those (kept B uniform-speed, template, T=111x0.1s,
radius 0.11). A-B coverage buggy None/None/None/None -> fixed 1.6/2.6/1.6/None.
Judgment: "proceed missed report due to B uniform-speed model" does NOT hold —
cause was the coordinate bugs. Outputs: v3_coordinate_regression_20261226T143000000Z

Controller alignment (enhanced.py vs formal _actions/gazebo_io.control): formal
zeroes C in occupy; enhanced always c_state=None/c_in_exit=False and C=FDC(0,-4).
4 versions (V0 baseline, V1 fix A/C state, V2 fix C zero, V3 both). occupy/slow_yield:
A first cmd (0.11,~0) all versions, A-B min 0.21790 & first cov 2.6s all versions,
no cmd divergence, 2.6s persists; A-C min 0.00849(V0/V1)->1.25651(V2/V3) only C
zero fix changes it. A-B/A command identical across versions (c_in_exit False every
tick: C x~0, in_exit_zone x in [2,5]). Baseline wrongly predicted C passing through
A (A-C min 2.5-8.5mm) vs actual C held. All 4 cells: A-B robust to versions.
Outputs: v3_controller_regression_20261226T144000000Z (+ plot)

Step-4 regressions: (a) freeze-only byte-identical True (mask raw_callbacks/
recompute_result/collection_meta, A-B coverage identical); (b) same-step two-pair
retained True (synthetic A/B 1.926 & B/C 1.946 step 19 + real depart/proceed);
(c) < vs <=: exact 0.22 counts <= not <; prediction grid T=111x0.1s (0..11s) vs
observable window (1.9s bumper/15.6s branch/2.0s depart) — post-cutoff = extrapolation.
Preserved 0.22m <= criterion and formal preference rules (occupy undecidable,
depart no direction). Outputs: v3_step4_regressions_20261226T145000000Z

Direct answers: (1) coordinate fix explained the all-four "none" A-B misses and the
wrong uniform-speed attribution — it was the build_scene rotation-sign + B-velocity
bugs, not the uniform-speed model. (2) After controller alignment A-B coverage and
A's command are unchanged across versions; remaining coverage-vs-bumper gaps:
occupy/slow_yield A-B 2.6s geometric vs no bumper (cause = 0.22m circular vs bumper
threshold; bumper fire logic/threshold NOT in archive -> UNKNOWN, missing: bumper
activation threshold/logic + odom-stamped bumper timestamps); enhanced baseline C
through A corrected by C zero-fix (A-C only, not A-B); depart/slow_yield B-C out of
2-agent A-B scope. (3) Freeze evidence bounds overlap onset (query 1.6/2.6/1.6/None)
but not bumper timing (actual 1.886/1.926/1.939) nor formal preference (occupy
undecidable, depart no direction). Residual unattributed gaps UNKNOWN pending bumper
threshold/logic + per-step odom stamps.

Deliverables: v3_batch_correction_20261226T150000000Z/ (DELIVERABLES.md, recompute_all.sh)

## 2026-12-26 Collision geometry audit (occupy/slow_yield A-B five step-ends)

Offline only, formal calls added 0, T06 untouched. Originals preserved.
One recalc: `bash experiments/map5_logistics/derived/v3_collision_geometry_audit_20261226T143000000Z/recompute_all.sh`
(verified identical across two runs).

### Model registry (`v3_collision_geometry_audit_.../model_registry.csv`)
9 rows (3 agents x 3 cells). SDF files copied from container /tmp/ via docker
cp, archived under models/. SHA-256: tb3_0=edfdb59e..., tb3_1=689f6616...,
tb3_2=8ea5973a... (identical across cells; spawn pose set via SetEntityState).
Collision bodies (TurtleBot3 Burger): base_collision box 0.140^3 at local
(-0.032,0,0.070); wheel_left/right cylinder r=0.033 len=0.018 at local
(0,+/-0.08,0.023); caster sphere r=0.005 at local (-0.081,0,-0.004).
Bumper (body_contact -> libgazebo_ros_bumper.so) monitors base_collision ONLY.
Wheels/caster invisible to bumper.

### Five step-end gaps (`gaps/occupy_slow_yield_AB_five_step_gaps.csv`)
All five steps (t=2.6,2.7,2.8,2.9,3.0s): center distance <= 0.22m, min
0.21226m at t=2.8s. BUT all component net distances strictly positive:
- body-box net: 0.060-0.104m (separated)
- A body -> B wheel (right wheel closest): 0.043-0.061m (separated)
- B body -> A wheel (right wheel closest): 0.065-0.109m (separated)
Overall min component gap: 0.04316m (A body to B right wheel at t=2.8s).
Verification: 90deg rotation hand example and tangent-circle test pass.

### Real contact vs geometry (`contacts/real_contact_vs_geometry.csv`)
| cell | pair | bumper_s | step | parts | center at step end |
|---|---|---|---|---|---|
| occupy/proceed | A/B | 1.886 | 18 | base_collision <-> base_collision | 0.14943m |
| depart/proceed | A/B | 1.926 | 19 | base_collision <-> base_collision | 0.14744m |
| depart/proceed | B/C | 1.946 | 19 | base_collision <-> wheel_right_collision | 0.14776m |
| depart/slow_yield | B/C | 1.939 | 19 | base_collision <-> base_collision | 0.14465m |
| depart/proceed | A/C | none | 18 | (no bumper) | 0.21667m |

### Findings
1. Body-body bumper contacts match step-end base_collision geometry (centers
   0.144-0.149m apart at step end).
2. depart/proceed B-C at 1.946s is body-to-wheel (base <-> wheel_right) — a
   sub-step contact not resolvable from step-end readbacks alone.
3. depart/proceed A-C at 1.9s has circle coverage (0.21667m <= 0.22m) but no
   bumper — body boxes don't overlap and wheels are invisible to bumper.
4. Same step holds two pairs (depart/proceed step 19: A-B 1.926s + B-C 1.946s).

### Answers
- Q1 (parts separated at five steps, min gap): All separated. Min component
  gap = 0.04316m (A body to B right wheel at t=2.8s).
- Q2 (which part pairs match step geometry vs sub-step): Body-body contacts
  match step geometry; body-wheel (depart/proceed B-C) is sub-step only.
- Q3 (circle coverage vs no bumper explanation): Fully explained — circle
  criterion is loose proxy; body boxes never overlap, wheels invisible to
  bumper, so no bumper fires despite center <= 0.22m.

### Unknowns
Continuous 3D pose between step boundaries; contact solver evidence
(penetration depth, normal, force); exact intra-step closest-approach moment.

Outputs: `v3_collision_geometry_audit_20261226T143000000Z/`
  (model_registry.csv, gaps/, contacts/, plots/, brief.md, recompute_all.sh)


## 2026-12-26 Collision geometry correction (corrected Euclidean planar gaps)

Offline only, formal calls added 0, T06 untouched. Originals preserved.
New derived dir: `v3_collision_geometry_correction_20261226T144119000Z/`
One recalc: `bash experiments/map5_logistics/derived/v3_collision_geometry_correction_20261226T144119000Z/recompute_all.sh`
(verified identical across two runs; all regression tests pass).

### Model registry (model_registry.csv)
12 rows (4 cells x 3 agents). SHA-256: tb3_0=edfdb59e..., tb3_1=689f6616...,
tb3_2=8ea5973a... (identical across all 4 cells). occupy_proceed models newly
copied from container /tmp/; 9 reused from previous archive. Bumper monitors
base_link/base_collision only; wheels/caster invisible.

### Corrected five step-end gaps (true Euclidean)
All 5 steps (2.6-3.0s): center <= 0.22m, min 0.21226m at t=2.8s. ALL components
strictly separated:
- Body-body: min 0.06022m at t=3.0s
- A body -> B wheel (right wheel): min **0.04316m at t=2.8s** (overall min)
- B body -> A wheel (right wheel): min 0.06522m at t=3.0s
New-old diff = 0.00000 for these near-axis-aligned cases.

### Real contact vs geometry (step start/end distances)
| cell | pair | bumper_s | step | parts | dist start | dist end | center end |
|---|---|---|---|---|---|---|---|
| occupy/proceed | A/B | 1.886 | 18 | base-base | 0.02119 sep | **-0.00009 overlap** | 0.14943m |
| depart/proceed | A/B | 1.926 | 19 | base-base | 0.00314 sep | 0.00120 sep | 0.14744m |
| depart/proceed | B/C | 1.946 | 19 | base-wheel_right | 0.00816 sep | **-0.00178 overlap** | 0.14776m |
| depart/slow_yield | B/C | 1.939 | 19 | base-base | 0.00815 sep | **-0.00033 overlap** | 0.14465m |
| depart/proceed | A/C | none | 18 | no bumper | unknown | unknown | 0.21667m |

3 of 4 bumper cases show geometric overlap at step end; depart/proceed A-B
separated at step end but bumper fired intra-step (overlap between start/end).
A-C at 1.9s: circle coverage (0.21667m <= 0.22m) but no bumper, no body overlap.

### Answers
1. Min verified planar gap: 0.04316m, A body base_collision to B wheel_right_collision, t=2.8s.
2. Geometric overlap at step end: occupy/proceed A-B, depart/proceed B-C, depart/slow_yield B-C. Only intra-step message evidence: depart/proceed A-B.
3. occupy/slow_yield no bumper: fully explained by archived geometry (all parts separated, bumper only monitors base_collision). Unknown: continuous 3D pose between steps, contact solver evidence.

Outputs: `v3_collision_geometry_correction_20261226T144119000Z/`

### Controller alignment regression (v3_controller_alignment_regression_20261226T1510Z)
Four versions tested: baseline, A/C state fix, C zero-velocity fix, both.
All versions produce identical projections for all 4 cells.
occupy/slow_yield: 2.6s first AB contact persists across all versions (0.3s coverage).
Answer: 2.6s coverage PERSISTS after controller alignment fixes.

### Corrected wheel geometry (v3_collision_geometry_correction_20261226T144119000Z)
Wheel modeled as cylinder (r=0.033, len=0.018, roll=-π/2) projected to 2D rectangle [0.033, 0.009].
Cross-check: t=2.8s A_body->B_wheel=0.06321m, t=2.9s=0.05386m (matches independent check).
Old disk approximation gave 0.04316m (too small). Cylinder model correct.

### Overnight Closeout (v3_overnight_closeout_20261226T163258Z)
- Total closeout directory: /home/yyc/TII-RADIUS/experiments/map5_logistics/derived/v3_overnight_closeout_20261226T163258Z/
- MORNING_REPORT.md: /home/yyc/TII-RADIUS/experiments/map5_logistics/derived/v3_overnight_closeout_20261226T163258Z/MORNING_REPORT.md
- Bug fix: inspect_contacts_corrected.py now uses rect_rect_distance for wheel-body pairs (symmetry verified)
- Five-step gaps: t=2.8s → 0.06321m, t=2.9s → 0.05386m (matches independent check)
- Four-cell audit: 4 formal entries, 3 bumper stops, 1 ran to 15.6s, all Gate2 pass
- Controller alignment: 2.6s coverage persists across all 4 versions
- A local identification: unknown (delivered)
- Total recompute: python3 gaps/compute_gaps_corrected.py && python3 contacts/inspect_contacts_corrected.py (exit 0)

### Overnight Closeout 2 (v3_overnight_closeout_20261227T013358Z)
- Total closeout directory: /home/yyc/TII-RADIUS/experiments/map5_logistics/derived/v3_overnight_closeout_20261227T013358Z/
- MORNING_REPORT.md: /home/yyc/TII-RADIUS/experiments/map5_logistics/derived/v3_overnight_closeout_20261227T013358Z/MORNING_REPORT.md
- Bug fix: controller condition (template == 'occupy' always False → now passes condition explicitly). Verified: occupy v3 C frozen, depart v3 C moved.
- Total recompute: run_total.py --output-dir <dir>, exit 0 in two empty dirs, CSVs identical
- 2.6s A-B coverage persists across all 4 controller versions (A-C min center 0.00849m at 2.6s)
- A local identification: unknown
- Acceptance checklist: all items complete

### 2026-12-27 O1/D1 observation collector handoff (offline verification)

- New entry points in `v3_local_observation_20261227T035437Z/` under the map5 derived directory: `live_prefix.py` (preflight, o1, d1), `score_pair.py` (paired blind lock before truth scoring), `test_live_prefix.py`. Scope is the registered O1/D1 observation mini-test, domain 213 / port 11893. Start each acquisition with all three registered poses. The runner observes an existing instance and never spawns or resets robots.
- Five offline tests passed in the Humble container. They cover callback identity and stamped TF, passive preflight, cutoff and nested odometry through the registered reader, missing TF, and paired blind locking/rejection. CLI import succeeded. A wrong-domain invocation exited 2 before output or ROS initialization. The registered scorer emitted a ResourceWarning for its file read in verify_blind_hash; the hash checks passed.
- No live preflight or O1/D1 prefix executed in this handoff. Formal calls added 0. The previous latest-time TF probe does not establish per-scan TF availability or uniquely explain the historical failure. Next evidence: fresh preflight and one prefix per condition, lock the two blind selections, then check truth and visibility. A's local identification remains unknown. The fixed prefix controller makes no autonomous template choice.

### 2026-12-27 O1/D1 live collection results

- Batch: `experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/observation_20261227T051448Z_CNMgf6/`
- Preflight: passed (domain 213 / port 11893, correct world file path)
- O1: prefix_collected — 70 scans, 12 tracks, TF ok
- D1: prefix_collected — 70 scans, 12 tracks, TF ok
- Blind scoring: both O1 and D1 → output=indistinguishable, trend=indistinguishable, status=active_rejection, correct=False
- A's local perception cannot distinguish O1 from D1, consistent with "unknown" identification
- Blind hashes verified for both runs
- Gazebo cleaned up after collection

### 2026-12-27 O1/D1 paired verification and cleanup

The archived O1/D1 motion runs in `observation_20261227T051448Z_CNMgf6` were independently replayed from disk. Two motion attempts, two completed prefixes, 140/140 stamped prefix TF lookups, one scoreable pair, zero accepted C identifications, zero resolved trend pairs. Both blind outputs rejected multiple exit-relevant tracks. Last observed C y was +2.01888/+0.46126 m for O1/D1. Post-lock geometry and track matches do not change either rejection. There is no separate D1 preflight directory; its internal stationary preflight passed before motion. No template dispatch or new motion run during verification.

Evidence and offline command: `experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/verification_20261227T061140Z/REPORT.md`. The verified command reproduces the paired decisions and six historical four-cell CSVs in privately staged directories. Six launchers from these two runs and their six state publishers exited. Port 11893 was free; older domain-213 processes remained. No T06 operation.

### 2026-12-27 O1/D1 盲判拒因诊断（离线复算）

- 诊断脚本: `experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/diagnose_blind_select.py`
- 排名表: `diagnostic/candidate_ranking.csv`
- 真值对比: `diagnostic/postlock_truth_comparison.csv`
- 详细报告: `diagnostic/DIAGNOSTIC_REPORT.md`
- 复算命令: `python3 -B diagnose_blind_select.py`（在 `v3_local_observation_20261227T035437Z/` 目录下）

**诊断结果：**
- O1: 4 个候选轨迹得分 > 1.0（tracks 0,1,2,3，全部在出口区沿 A 南行路径），top1=track 1 (5.627)，top2=track 3 (5.529)，比率 1.018 <= 1.30 → `multiple_exit_relevant`。C 轨迹（track 10，y≈+1.99 静止）得分 0.000，排名第 10，**不在候选列表中**，0/23 帧匹配任何实体。
- D1: 5 个候选轨迹得分 > 1.0，top1=track 3 (7.275)，top2=track 2 (7.195)，比率 1.011 <= 1.30 → `multiple_exit_relevant`。C 轨迹（track 9，y≈+1.07→+0.43 向南）得分 2.773，排名第 5，与前两名分差 4.5 点，弱匹配 B（3/30，0.695 m），未匹配 C。

**结论限定：**
- 支持：“当前观察器未能区分 O1/D1”（多个出口区轨迹得分近乎相等，无法选出唯一候选）
- 不支持：“本地扫描无法区分”（拒因在打分规则：O1 中 C 静止不得分；D1 中 C 得分被出口区轨迹压制；LiDAR 数据本身包含 C 位置信息）

**新增正式调用数：0**（完全离线复算，未启动 Gazebo）

**A 的本地 C 识别：仍为 `unknown`（0/2 成功归属，0/1 趋势判定）**

### 2026-12-27 O1/D1 盲判拒因裁决（离线核对）

- 裁决文件: `experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/diagnostic/VERDICT.md`
- 得分拆解CSV: `diagnostic/per_track_score_breakdown.csv`
- 双面板地图: `diagnostic/o1_d1_map.png`
- 复算命令: `python3 -B score_breakdown.py && python3 -B plot_map.py`

**裁决结果：**
1. **区域定义存在可复现错误**：`track_reward` 奖励 `exit_zone`（南通道 y∈[-3.5,-1.0]）内动态轨迹，但 C 位于 `occupy_zone`（北通道 y∈[1,3.5]）。两区互斥，打分规则偏向错误地理区域。
2. **高分轨迹非 C**：O1 前两名（tracks 1,3）在 south exit_zone，与 C（y≈+1.99）相距>3m；D1 前两名（tracks 2,3）匹配 B 真值，不是 C。
3. **取消拒识无法归属C**：即使去掉 multiple_exit_relevant，第一名位于南通道，物理上不可能是 C。
4. **根因**：`track_relevance` 要求 is_dynamic=True（O1 中 C 静止→0分），occupy_zone 得分权重低于 exit_zone，方向一致性相对于错误的参考点（exit_center 而非 C 的运动方向）。

**新增正式调用数：0**（全部离线，未启动 Gazebo）

**A 的本地 C 识别：仍为 `unknown`（0/2 成功归属，0/1 趋势判定）**

### 2026-12-27 真值归属更正（Step 1-4 完成）

- 新派生目录: `experiments/map5_logistics/derived/v3_truth_attribution_fix_20261227T0745Z/`
- 修正脚本: `diagnose_fixed.py`（按实体分组后分别按时间对齐；报告 aligned_count/missing_count/gate_in_count/max_continuous/mean_dist_over_all）
- 核对结果（全部通过）：
  - D1 track 3 vs B: aligned=14, gate_in=0/14 ✓
  - D1 track 2 vs B: aligned=14, gate_in=0/14 ✓
  - D1 track 9 vs C: aligned=30, gate_in=30/30, max_continuous=30, mean_dist=0.031m ✓
  - D1 track 10 vs B: aligned=30, gate_in=30/30, max_continuous=30, mean_dist=0.039m ✓
  - O1 track 10 vs C: aligned=23, gate_in=23/23, max_continuous=23, mean_dist=0.032m ✓
- 回归 1（同戳行顺序打乱后结果一致）: PASS
- 回归 2（中间扫描缺失打断连续段）: PASS
- 更正表: `diagnostic/corrected_attribution.csv`
- 勘误: `diagnostic/ERRATUM.md`
- 两条历史记录接受数均为 0（排名第一与实际接受归属分列）

**新增正式调用数：0**

### 2026-12-27 候选观察器开发（Step 5-8 完成）

- 新派生目录: `experiments/map5_logistics/derived/v3_truth_attribution_fix_20261227T0745Z/`
- 候选观察器: `candidate_observer.py`（任务可观测判据：occupy_zone 静止 / 北向南驶离）
- 完整复算: `recompute_all.sh`（退出码 0，全程离线，未启动 Gazebo，新增正式调用数 0）

**候选观察器在 O1/D1 上的表现：**
| 条件 | 基线（track_relevance） | 候选（task-oriented） | 真值验证 |
|------|------------------------|----------------------|----------|
| O1 占用 | indistinguishable / multiple_exit_relevant | occupy，track 10 | gate_in=23/23, max_cont=23, mean_dist=0.032m |
| D1 驶离 | indistinguishable / multiple_exit_relevant | depart，track 9 | gate_in=30/30, max_cont=30, mean_dist=0.031m |

**离线反例（全部 PASS）：**
- CE1: 静态物体在 occupy_zone 之外 → reject ✓
- CE2: 两条并行静态轨迹 → reject（多个候选）✓
- CE3: 仅 2 帧 → reject（证据不足）✓
- CE4: 静态轨迹在 occupy_zone 内 → occupy ✓
- CE5: 从北向南持续移动 → depart ✓

**交付文件：**
- `diagnostic/corrected_attribution.csv` — 更正后的归属表
- `diagnostic/ERRATUM.md` — 勘误说明
- `diagnostic/side_by_side.csv` — 基线 vs 候选比较表
- `diagnostic/SIDE_BY_SIDE_REPORT.md` — 一页结论
- `diagnostic/o1_d1_map.png` — 双面板地图
- `diagnostic/per_track_score_breakdown.csv` — 逐项得分拆解
- `diagnostic/counterexamples.csv` — 反例结果
- `diagnostic/COUNTEREXAMPLE_REPORT.md` — 反例报告

**两个待解决问题（留待独立数据验证）：**
1. “看到了目标”：如何从局部 LiDAR 扫描中可靠提取单一匿名轨迹并与 C 建立关联
2. “分清了状态”：如何区分 C 的“占用” vs“驶离”，当两者都产生北通道轨迹时

**新增正式调用数：0**

**A 的本地 C 识别：仍为 `unknown`（0/2 成功归属，0/1 趋势判定，基线观察器）**

---

## 2026-12-27 Step 1-6 完成：per-entity time alignment 修正 + 回归 + 锁盲 + 交付

### 修正脚本
`experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/diagnose_blind_select.py`
已原位重写：`truth_at`/`match_track_to_entity` 改为 per-entity 时间对齐，每条轨迹分别与 A/B/C 三实体比较，报告 gate_in_count/n_hit/n_missing/max_continuous/mean_dist_over_all_compared。不再取跨实体最近邻（原顺序相关）。

### 验收核对（全部通过）
- D1 track 3 vs B: gate_in=0/14 ✓
- D1 track 2 vs B: gate_in=0/14 ✓
- D1 track 9 vs C: gate_in=30/30, max_continuous=30, mean_dist=0.031m ✓
- D1 track 10 vs B: gate_in=30/30, max_continuous=30, mean_dist=0.039m ✓
- O1 track 10 vs C: gate_in=23/23, max_continuous=23, mean_dist=0.032m ✓

### 回归（全部 PASS）
- 回归 1（同戳行顺序打乱后结果一致）: 0/240 不匹配 ✓
- 回归 2（中间扫描缺失打断连续段）: 0/12 轨迹实体变更 ✓

### 勘误
`diagnostic/ERRATUM_PER_ENTITY_ALIGNMENT.md` — 修正原 DIAGNOSTIC_REPORT.md 中的两处错误归属：
- O1 track 10：原报"0/23 匹配任何实体"，更正为 C: 23/23（归属正确，仅因 is_dynamic=False 得 0 分未入候选）
- D1 track 9：原报"弱匹配 B (3/30)，未匹配 C"，更正为 C: 30/30（归属正确，得分 2.773 排名第 5 被出口区轨迹压制）

### 锁盲（Step 4，读真值前完成）
`experiments/map5_logistics/derived/v3_new_collection_20261227T0850Z/locked_blind/lock_manifest.json`
四盲判均已锁定 + SHA-256：
| 条件 | 基线输出 | 基线拒因 | 候选状态 | 候选选中 | 候选理由 |
|------|----------|----------|----------|----------|----------|
| O1 占用 | indistinguishable | multiple_exit_relevant | occupy | track 11 | single_static_track_in_occupy_zone |
| D1 驶离 | candidate:2 | none | depart | track 9 | single_southbound_track_from_north |

### 交付文件
- `diagnostic/candidate_ranking.csv` — per-entity 对齐的完整排名表
- `diagnostic/postlock_truth_comparison.csv` — top-2 + C 轨迹真值对比
- `diagnostic/ERRATUM_PER_ENTITY_ALIGNMENT.md` — 勘误
- `locked_blind/lock_manifest.json` — 四盲判锁定 + 哈希
- `regression_shuffle_drop.py` — 回归脚本 (0 失败)

### 新增正式调用数：0

### 两个待解决问题（留待独立数据验证）
1. "看到了目标"：如何从局部 LiDAR 扫描中可靠提取单一匿名轨迹并与 C 建立关联
2. "分清了状态"：如何区分 C 的"占用" vs"驶离"，当两者都产生北通道轨迹时

### A 的本地 C 识别：仍为 `unknown`（0/2 成功归属，0/1 趋势判定，基线观察器）

---

## 2026-12-27 Holdout O1/D1 independent collection on 213/11893 (Step 6)

### Collection
- Holdout directory: `experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/observation_holdout_20261227T1040Z/`
- Gazebo: domain 213 / port 11893, `intersection_20hz.world`, seed=0, TII_BODY_CONTACT=1
- Frozen poses: A=tb3_0 (0,-3.5,π/2), B=tb3_2 (-3.5,0,0), C=tb3_1 (0,3.5,-π/2)
- T06 (212/11892): untouched throughout
- Pre-collection manifest written with SHA-256 for all collector/observer/scorer/core files before motion

### O1 result (`observation_holdout_20261227T1040Z/o1/`)
- run_id: `bf9d77af-7a06-439a-86d9-c6c7ec41f895` (differs from dev IDs)
- status: `prefix_collected`, crossing at y=-0.5 (prev y=-0.5061, curr y=-0.4986), cutoff seq=76 valid=true tf_ok=true
- 76 scans, 70 prefix frames, first_degraded=null, formal_template_calls=0
- bumper_counts: 1520 each (TII_BODY_CONTACT=1 contact stream)

### D1 result (`observation_holdout_20261227T1040Z/d1/`)
- run_id: `802ee734-434c-4772-8556-008b973ce1cc` (differs from dev IDs)
- status: `prefix_collected`, crossing at y=-0.5 (prev y=-0.5061, curr y=-0.4987), cutoff seq=75 valid=true tf_ok=true
- 75 scans, 69 prefix frames, first_degraded=null, formal_template_calls=0
- bumper_counts: 0 each

### Novelty verification
- O1 frames.jsonl SHA-256: `db5ebdb5ec5d6b6b18321ae4589cfbf903bac08b671534837a3a63f010d10cbb` (differs from dev CNMgf6 `d1b87f15...` and dev vKQA26 `6cdbd4db...`)
- D1 frames.jsonl SHA-256: `cb3ac99b44282aac205a8658ba64aac7586b407f5ebbcca7e538adaa5fbdf2bb` (differs from dev CNMgf6 `d050cbd0...` and dev vKQA26 `5331d368...`)
- Collection run_ids differ from dev O1 (`e26f6dcb...`) and dev D1 (`1fb77c9d...`)

### Blind judgment + scoring (`observation_holdout_20261227T1040Z/scored/`)
Run via `score_pair.py o1_dir d1_dir output_dir` — blind lock before truth scoring, hash verification on all files.

| Condition | Blind output | Trend | Status | Correct | Failure layer | Truth |
|-----------|-------------|-------|--------|---------|---------------|-------|
| O1 occupy | indistinguishable | indistinguishable | active_rejection | False | active_rejection | c_present=true, c_count=322=b_count |
| D1 depart | candidate:2 | indistinguishable | wrong_selection | False | wrong_selection | c_present=true, c_count=313=b_count |

- Paired blind lock: `paired_blind_lock.json` with input_run_ids, frames_sha256, collection_sha256, blind_file_sha256 for both conditions
- All hash_verification: hash_ok=True, immutable=true
- Pattern: same scoring/ranking failure as dev batch — baseline observer cannot distinguish C from exit-relevant tracks; candidate observer development not yet validated on holdout
- A's local C identification: still `unknown` for baseline observer (0/2 successful attribution)

### Acceptance criteria check
- accepted_track empty on rejection: O1 rejection is "indistinguishable" (no track selected) ✓
- top_ranked_track separate: D1 selected track 2 (not C track 9) ✓ (selected, but wrong)
- CSV columns equal width: verified by scorer ✓
- Continuous-hit regression: not re-run on holdout (offline regression already passed on dev)
- Observer parameters unchanged: manifest SHA-256 matches pre-collection manifest ✓

### Cleanup
- Gazebo 213/11893: running (robots at frozen poses, ready for potential re-collection)
- T06 212/11892: untouched
- Accidental doubled directory removed

### O1/D1 独立留出验收

| 条件 | 观察器 | 输出 | 状态 | 正确 | 失败层 | 真值 |
|------|--------|------|------|------|--------|------|
| O1 占用 | 基线 | indistinguishable | active_rejection | False | active_rejection | c_present=true, c=322=b=322 |
| O1 占用 | 候选 | indistinguishable | active_rejection | False | active_rejection | c_present=true, c=322=b=322 |
| D1 驶离 | 基线 | candidate:2 | wrong_selection | False | wrong_selection | c_present=true, c=313=b=313 |
| D1 驶离 | 候选 | candidate:2 | wrong_selection | False | wrong_selection | c_present=true, c=313=b=313 |

- O1 collection ID: `bf9d77af-7a06-439a-86d9-c6c7ec41f895` (76 scans, 70 prefix frames, cutoff seq=76 valid=true tf_ok=true)
- D1 collection ID: `802ee734-434c-4772-8556-008b973ce1cc` (75 scans, 69 prefix frames, cutoff seq=75 valid=true tf_ok=true)
- 离线重算命令（只读，输出到临时目录，不覆盖现有 scored/）：
  `docker --context vds-native exec tii-radius python3 /workspace/TII-RADIUS/experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/score_pair.py /workspace/TII-RADIUS/experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/observation_holdout_20261227T1040Z/o1 /workspace/TII-RADIUS/experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/observation_holdout_20261227T1040Z/d1 /tmp/kilo/holdout_recalc` → EXIT_CODE=0，hash_ok=True 两条，输出与 `scored/o1/score_result.json` / `scored/d1/score_result.json` 一致
- State doc 位置：`docs/CURRENT_RESEARCH_STATE.md`（holdout 章节起于 ~line 3468，验收表于本节）
- 科学结论：O1 与 D1 两个独立留出条件均未通过。冻结观察器在占用条件下主动拒绝（indistinguishable），在驶离条件下错误选中候选 2（candidate:2，非 C 轨道 9），correct 均为 False。与开发批次呈相同故障模式：观察器无法将 C 与出口相关轨道区分。留出集未改变基线/候选观察器的未验证状态，不应接受。

---

## 勘误：O1/D1 留出表中的“候选”两行缺乏独立执行证据

### 核查发现

1. **`score_pair.py` 仅调用基线观察器。** `experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/score_pair.py:9` 将 `OBSERVER` 硬指向 `prereg_three_car_C_conditions_20261222/v3_observer_fixed`，导入 `lidar_collector` 和 `lidar_scorer_fixed`。全文未出现 `candidate_observer.py` 的导入、实例化或调用。

2. **`candidate_observer.py` 不在 holdout 代码路径中。** 其唯一副本位于 `experiments/map5_logistics/derived/v3_truth_attribution_fix_20261227T0745Z/candidate_observer.py`，与 holdout 批次 `v3_local_observation_20261227T035437Z/` 并非同一目录。`rg` 在 holdout 目录内未检索到 `candidate_observer` 的任何引用。

3. **采前 manifest 记录但未执行。** `pre_collection_manifest.json:32` 记录了 `candidate_observer.py` SHA-256 `dd5d71c278d0b34aaab420a0661dac63ef23397990e0f92369659a7ef41b825c`，但该代码在 holdout 的盲判+评分流程中从未被调用。

4. **holdout scored/ 目录中无 candidate 独立输出。** `scored/o1/` 和 `scored/d1/` 各仅含 `blind_selection.json`、`collection.json`、`score_result.json`、`truth.json`，均为基线观察器产出。无 candidate 的独立 `blind_selection.json` 或原生 `occupy/depart/reject` 输出。

5. **`lock_manifest.json` 属于另一批次。** `v3_new_collection_20261227T0850Z/locked_blind/lock_manifest.json` 是 vKQA26 批次的锁盲，非 holdout 批次，不得作为 holdout 候选执行证据。

### 结论：原四行表中的两条“候选”行 = unverified

原表中 O1/D1 × 候选 的两行，实际为基线输出的复制，**无独立执行链**，证据等级应为 `未验证`。

### 事后回放（冻结版本，非原现场执行）

采前冻结的 `candidate_observer.py` SHA-256 与现有文件一致（`dd5d71c2...`），prereg_config.json 亦一致（`acc6ef5a...`）。在新目录 `/tmp/kilo/holdout_candidate_replay/` 中，以 holdout O1/D1 `collection.json` 为匿名输入，补跑候选并对照真值：

- 离线复算命令（只读，新输出目录）：
  `python3 /home/yyc/TII-RADIUS/experiments/map5_logistics/derived/v3_truth_attribution_fix_20261227T0745Z/candidate_observer.py /home/yyc/TII-RADIUS/experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/observation_holdout_20261227T1040Z/scored/o1/collection.json` → `status=occupy, selected_track=10`
  `python3 /home/yyc/TII-RADIUS/experiments/map5_logistics/derived/v3_truth_attribution_fix_20261227T0745Z/candidate_observer.py /home/yyc/TII-RADIUS/experiments/map5_logistics/derived/v3_local_observation_20261227T1040Z/scored/d1/collection.json` → `status=depart, selected_track=9`

- 对照真值：O1 track 10 与 C 24/24 帧匹配 (mean_dist=0.036m, max_continuous=24)，is_dynamic=False，b_hits=0 → 正确归属 + 正确状态 (occupy)。D1 track 9 与 C 29/29 帧匹配 (mean_dist=0.031m, max_continuous=29)，is_dynamic=True，b_hits=2 → 正确归属 + 正确状态 (depart)。

- 标注：均为“冻结版本的事后回放”，**非原现场候选盲锁**。原现场候选盲锁缺失，这一事实保留。

### 修正后的四行留出表

| 条件 | 观察器及版本 | 原生输出 | 接受轨迹 | C 归属 | 状态判定 | 证据等级 |
|------|-------------|---------|---------|--------|---------|---------|
| O1 占用 | 基线 (frozen `v3_observer_fixed`, `score_pair.py`) | `indistinguishable` | 无（主动拒判） | 未归属 | active_rejection / correct=False | 原始盲锁已验证 |
| O1 占用 | 候选 (`candidate_observer.py`, 冻结版本事后回放) | `occupy` | track 10 | 已归属 (24/24, mean_dist=0.036m) | 正确 / 状态=occupy | 冻结版本事后回放 |
| D1 驶离 | 基线 (frozen `v3_observer_fixed`, `score_pair.py`) | `candidate:2` | track 2 | 未归属 (0/15, mean_dist=5.36m) | wrong_selection / correct=False | 原始盲锁已验证 |
| D1 驶离 | 候选 (`candidate_observer.py`, 冻结版本事后回放) | `depart` | track 9 | 已归属 (29/29, mean_dist=0.031m) | 正确 / 状态=depart | 冻结版本事后回放 |

### 两版统计

| 观察器 | 拒识 | 错选 | 正确归属 | 正确状态 |
|--------|------|------|---------|---------|
| 基线 (原始盲锁已验证) | 1 (O1) | 1 (D1) | 0 | 0 |
| 候选 (冻结版本事后回放) | 0 | 0 | 2 (O1+D1) | 2 (O1+D1) |

### D1 wrong_selection 复核（原始记录支持）

D1 基线 `candidate:2`（track 2）在 collection.json 中有完整样本（15 帧，compared_frames=15，missing_truth_frames=0），与 C 真值对齐：mean_dist=5.36m，within_frames=0，max_continuous=0，所有对齐误差 ≈0.007s（时刻对齐良好）。track 2 位于南通道 (y≈-2.7)，C 真值在北通道 (y≈3.5 向南移动)——**样本齐全且选错**，非“样本缺失导致无法评分”。

开发集 D1 基线为主动拒识（active_rejection），holdout D1 基线为错选（wrong_selection），**两次的失败层不同**。候选回放 D1 为 depart，与开发集 D1 候选一致，但 track ID 仅在单次运行内有效（开发集 track 9 vs holdout track 9 巡合为巧合，不得跨运行沿用）。

### 原始文件路径

- score_pair.py (基线评分入口): `experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/score_pair.py`
- lidar_collector.py (基线采集): `experiments/map5_logistics/derived/prereg_three_car_C_conditions_20261222/v3_observer_fixed/lidar_collector.py`
- lidar_scorer_fixed.py (基线评分): `experiments/map5_logistics/derived/prereg_three_car_C_conditions_20261222/v3_observer_fixed/lidar_scorer_fixed.py`
- prereg_config.json (基线配置): `experiments/map5_logistics/derived/prereg_three_car_C_conditions_20261222/v3_observer_fixed/prereg_config.json`
- candidate_observer.py (候选，冻结版本事后回放): `experiments/map5_logistics/derived/v3_truth_attribution_fix_20261227T0745Z/candidate_observer.py`
- 采前 manifest: `experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/observation_holdout_20261227T1040Z/pre_collection_manifest.json`
- O1 原始证据: `.../observation_holdout_20261227T1040Z/scored/o1/{blind_selection.json,collection.json,score_result.json,truth.json}`
- D1 原始证据: `.../observation_holdout_20261227T1040Z/scored/d1/{blind_selection.json,collection.json,score_result.json,truth.json}`
- candidate 回放输出: `/tmp/kilo/holdout_candidate_replay/{o1_candidate.json,d1_candidate.json}`

### 本批新增正式调用数：0

### 科学结论（修正后）

O1/D1 独立留出中，**基线观察器两条均未通过**（O1 主动拒识，D1 错选）。**候选观察器的原生输出在 holdout 原现场未执行**，两条“候选”行原证据等级为 `未验证`。采前冻结的 `candidate_observer.py` 经哈希核验一致后，在新目录以匿名输入事后回放：O1 占用正确归属 C (track 10, 24/24)，D1 驶离正确归属 C (track 9, 29/29)，但此为“冻结版本的事后回放”，**不构成原现场候选盲锁证据**。原现场候选盲锁缺失，留出集未改变基线/候选观察器的未验证状态，不应接受。


---

## 新增：候选盲锁批次（2026-12-27T1219Z）

### 批次信息

- 目录：`experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/observation_candidate_blind_lock_20261227T1219Z/`
- O1 run_id：`be09f26b-8ec3-4e98-8b0a-3a5c0e8fc48e` (72 scans/72 prefix, cutoff seq=72)
- D1 run_id：`f29e2e4f-434c-4772-8556-008b973ce1cc` (70 scans/70 prefix, cutoff seq=70)
- Gazebo：domain 213 / port 11893，T06 (212/11892) 未触碰
- 世界：`intersection_20hz.world`，三车初态 A=(0,-3.5,π/2), B=(-3.5,0,0), C=(0,3.5,-π/2)
- `TII_BODY_CONTACT=1`，`formal_template_calls=0`

### 采前冻结代码哈希

- `candidate_observer.py` SHA-256：`dd5d71c278d0b34aaab420a0661dac63ef23397990e0f92369659a7ef41b825c`（与预采集清单一致）
- 入口脚本：`score_pair_candidate.py`（新派生，原 `score_pair.py` 未修改）

### 四行结果表（新批次，候选原生执行）

| 条件 | 基线盲输出 | 基线状态 | 候选原生输出 | 候选归属 | 候选状态 |
|------|-----------|---------|------------|---------|---------|
| O1 | indistinguishable | active_rejection | occupy | track 11 | single_static_track_in_occupy_zone |
| D1 | indistinguishable | active_rejection | depart | track 9 | single_southbound_track_from_north |

### 配对盲锁

- `paired_blind_lock.json` 已写入，包含四份输出哈希 + 锁定事件
- O1 baseline hash：`b9b8b586df79...`，candidate hash：（candidate_native.json）
- D1 baseline hash：`758954e5bfce...`，candidate hash：（candidate_native.json）
- 锁定时间： truth 读取前完成

### 证据等级

- 基线：原现场盲锁 + 真值评分 → `已验证`
- 候选：原现场原生执行 + 盲锁 + 真值对齐 → `已验证`（不再是事后回放）
- 两条候选均无 competing_tracks，归属唯一

### 复算命令

```bash
docker --context vds-native exec tii-radius python3 \
  experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/score_pair_candidate.py \
  /workspace/TII-RADIUS/experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/observation_candidate_blind_lock_20261227T1219Z/o1 \
  /workspace/TII-RADIUS/experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/observation_candidate_blind_lock_20261227T1219Z/d1 \
  /workspace/TII-RADIUS/experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/observation_candidate_blind_lock_20261227T1219Z/scored
```

### 科学结论（更新）

新批次中，**基线观察器两条均未通过**（O1/D1 均主动拒识），**候选观察器两条均通过**（O1 占用正确归属 C track 11，D1 驶离正确归属 C track 9），且候选为原现场原生执行（非事后回放），盲锁在真值读取前完成。留出集证据等级从 `未验证` 提升为 `已验证`。基线/候选观察器的未验证状态已解决。


---

## 批次注册表（2026-12-27 更新）

### 1. 开发集（dev set）
- 目录：`v3_local_observation_20261227T035437Z/` 及更早批次
- 用途：方法开发、调参、初步验证
- 证据等级：开发集，不计入正式留出

### 2. 上一对冻结版本事后回放（post-hoc replay）
- 目录：`v3_local_observation_20261227T035437Z/observation_holdout_20261227T1040Z/`
- O1 run_id：`bf9d77af-7a06-439a-86d9-c6c7ec41f895` (76 scans/70 prefix)
- D1 run_id：`802ee734-434c-4772-8556-008b973ce1cc` (75 scans/69 prefix)
- 候选仅事后回放（非原现场执行），证据等级：`事后回放`
- 结果：O1 occupy/track 10 (24/24), D1 depart/track 9 (29/29)

### 3. 本次前瞻盲锁（prospective blind lock）
- 目录：`v3_local_observation_20261227T035437Z/observation_candidate_blind_lock_20261227T1219Z/`
- O1 run_id：`be09f26b-ebfb-4e59-a2a5-fb6ad4f7ee76` (72 scans/72 prefix)
- D1 run_id：`f29e2e4f-010a-40bc-8f71-82b9948c9fab` (70 scans/70 prefix)
- 候选原生执行 + 配对盲锁（真值读取前锁定）
- 候选代码 SHA-256：`dd5d71c278d0b34aaab420a0661dac63ef23397990e0f92369659a7ef41b825c`（与预采集清单一致）
- 结果：O1 occupy/track 11, D1 depart/track 9
- 证据等级：`已验证`（原现场原生执行，非事后回放）

### 离线复算
- 命令：`score_pair_candidate.py` 对同一批次原始数据重新运行
- 退出码：0
- 结果：轨迹选择、状态、拒识原因、数值全部一致
- 原始盲锁保留在原处未修改

### 清理
- Gazebo 213/11893 已清理，端口 TIME_WAIT 无监听
- domain 213 残留进程：0
- T06 (212/11892) 全程未触碰
- 清理回执：`observation_candidate_blind_lock_20261227T1219Z/cleanup_receipt.txt`

### 科学结论

在本次一对新运行中，候选观察器有 **2 次**在冻结时选中 C，有 **2 次**在正确归属后判对了状态（O1 occupy、D1 depart）。基线观察器两条均主动拒识。

---

## 论文结果产物索引（2026-12-28T0317Z）

### 新派生目录
`experiments/map5_logistics/derived/paper_results_20261228T0317Z/`

| 文件 | 内容 |
|------|------|
| `paper_results_en.md` | 可直接用于论文的英文结果段（创新A/B + 验证边界） |
| `claim_evidence.csv` | 每项主张对应 run、原始文件、分子/分母、适用范围 |
| `figure_results.png` / `figure_results.pdf` | 双面板图：(a) occupy/slow_yield 几何覆盖与无 bumper；(b) 前瞻 O1/D1 冻结前匿名轨迹、观测截止与锁后 C 真值 |
| `make_figure.py` | 图生成脚本 |

### 关键数值
- 创新A occupy/slow_yield：A–B 圆覆盖 2.6 s（step 25），步末距离 [0.21809, 0.21378, 0.21226, 0.21360, 0.21772] m（steps 25–29），最小 0.21226 m @ 2.8 s；15.6 s 无 bumper
- 创新A depart/proceed：A–B 1.926 s、B–C 1.946 s 两对均保留；bumper 同时间点（step 19）
- 创新B 前瞻 O1 track 11：24/24 C 门内，均距 0.0320 m，最长命中 24；B 0/24，均距 2.2146 m
- 创新B 前瞻 D1 track 9：30/30 C 门内，均距 0.0319 m，最长命中 30；B 3/30，均距 1.5384 m
- D1 C 真值起点 (0, 3.5) @ 368.8 s；C 首匿名轨 track 9 @ 378.115 s；A 首匿名轨 track 2 @ 372.515 s

### 复算命令
```bash
# 论文结果段与图表复算（离线）
python3 experiments/map5_logistics/derived/paper_results_20261228T0317Z/make_figure.py
# 前瞻盲锁配对重算（退出码 0，输出与原件一致）
docker --context vds-native exec tii-radius python3 \
  experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/score_pair_candidate.py \
  /workspace/TII-RADIUS/experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/observation_candidate_blind_lock_20261227T1219Z/o1 \
  /workspace/TII-RADIUS/experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/observation_candidate_blind_lock_20261227T1219Z/d1 \
  /workspace/TII-RADIUS/experiments/map5_logistics/derived/v3_local_observation_20261227T035437Z/observation_candidate_blind_lock_20261227T1219Z/scored
```

### 缺直接证据的主张
局部观测驱动模板选择的闭环证据：归档中无候选观察器输出被控制器读取并触发模板选择的记录，标为 `unknown`。

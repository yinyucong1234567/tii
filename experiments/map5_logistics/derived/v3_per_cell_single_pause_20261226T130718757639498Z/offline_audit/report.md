# 正式 Gate2 单次暂停四格复验

版本 v3_gate2_single_pause_1，批次 v3_per_cell_single_pause_20261226T130718757639498Z。seed=0；每格一个独立 213/11893 实例。

Gate2 仪器探测 12 对，识别 12 对，实例门控通过 4/4。正式进入 4 次，完成 4 次。

| 格 | Gate1 / Gate2 | 进入 / 完成 | 首步 A/B/C 消息 | 首步非空 / 上一车对 | 第一次接触 | 终止时间与原因 | 严格清场 / 覆盖 |
|---|---|---|---|---|---|---|---|
| occupy/proceed | pass / pass | 1 / 1 | 10/10/10 | 0 / False | 1.886 s A-B | 1.9 s target_pair_bumper_safety_stop | False / full |
| occupy/slow_yield | pass / pass | 1 / 1 | 10/10/10 | 0 / False | 无 | 15.6 s branch_limit_reached | True / full |
| depart/proceed | pass / pass | 1 / 1 | 10/10/10 | 0 / False | 1.926 s A-B | 2.0 s target_pair_bumper_safety_stop | False / full |
| depart/slow_yield | pass / pass | 1 / 1 | 10/10/10 | 0 / False | 1.939 s B-C | 2.0 s target_pair_bumper_safety_stop | False / full |

同戳世界系读回通过 12/12 次摆位。所有已核验读回中的最大三维位置误差 0 m，最大姿态角误差 0 rad。依据 gated_paired_runner.START_TOLERANCES，位置、姿态、线速度、角速度上限分别为 0.05 m、0.05 rad、0.02 m/s、0.02 rad/s。

## 慢让首步与条件内偏好

- occupy 慢让，模板首步非空 0 条，车对 无；末次 Gate2 探测车对 B-C，同车对首步报告 False。
- depart 慢让，模板首步非空 0 条，车对 无；末次 Gate2 探测车对 B-C，同车对首步报告 False。
- occupy 的判定为 undecidable，原因 no_strict_clearance。同起点读回可配对 True，先行和慢让严格清场分别为 False、True。
- depart 的判定为 undecidable，原因 no_strict_clearance。同起点读回可配对 True，先行和慢让严格清场分别为 False、False。

另在 Gate2 仪器探测自身的首个 100 ms 中，7 次观测到上一探测车对的名称。各次首报时间与当前目标车对获确认时间见摆位表。分支模板仍对任意非空 bumper 执行原安全停车。

清理凭据通过 4/4。A 对 C 的本地识别仍为 unknown。历史共享实例两轮正式进入 8 次，前次逐格批正式完成 1 次；此前摆位工程诊断的 12 次车对探测单列。

[摆位及探测首步](placements.csv) · [逐格模板首步](cells.csv) · [成对评分](condition_pairs.csv) · [轨迹](trajectories.png) · [接触时序](contact_timing.png) · [原始记录与清理](../attempts/)

回归、采集和锁定代码版本的离线复算分别使用以下入口。复算仅需最后一行（从仓库根目录执行）。

~~~bash
cd /home/yyc/TII-RADIUS
bash experiments/map5_logistics/v3_four_cell/run_ssh.sh verify
bash experiments/map5_logistics/v3_four_cell/run_ssh.sh per-cell collect v3_per_cell_single_pause_20261226T130718757639498Z
bash experiments/map5_logistics/derived/v3_per_cell_single_pause_20261226T130718757639498Z/reproduce.sh
~~~

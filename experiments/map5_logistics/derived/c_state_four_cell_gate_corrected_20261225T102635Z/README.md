# 四格门控接线勘误

本目录复核 0957Z 回放。正式现场四格仍被阻断，分支执行函数的离线调用数为 0，新增正式样本为 0。按清单的两个 C 条件、每条件两个模板生成[四行主表](results/gate_matrix.csv)。源文件路径与 SHA-256、窗口、开发段、两个门的实际返回、执行函数调用明细及其他时间轴见[机器结果](results/machine_results.json)。

## 各条件的证据

| 条件与输入 | 接收轴完整前缀 | 仿真去重轴完整前缀 | 预检输入 |
|---|---|---|---|
| occupy，c_state_occupy_20261225T0746Z | 首个至末个 C 位姿，observed_condition=occupy，末端停稳 31.579 s | occupy，末端停稳 31.500 s | unknown。该批目录里的预检开始时，本次占用采集已经结束 |
| depart，c_state_depart_holdout_20261225T0921Z | settle_end 至 stop_deadline，observed_condition=depart，全窗 odom fail | unknown，左端从 595.100 到 595.220 s，超过 0.100 s 上限 | pass，绑定该留出自身的采前零运动预检 |

0957Z 的八行用了同一过线稳定窗的数值。更正后，接收轴两条真实完整前缀各自满足 observed_at_y2。四个 cell_id 共享两次条件回放，每次回放两种模板；这些行属于同一清单，独立现场数未增加。标注先按接收时间裁到各自事件范围，再按时间轴使用本车位姿和里程计。历史适配器对实测输入返回固定的 source=T06，本表的身份字段使用实际 capture_id 和原始文件哈希。接收轴作为主表轴沿用登记口径；入口按传入窗口的 observed_condition 判定，没有跨轴一致性检查。驶离仿真完整前缀的 unknown 保留为复核缺口。

用同一开发 run c_state_dev_20261224T1515Z 的登记窗口构造 Calibration。按照开发分析的首个位姿相对时间口径，静止段覆盖 34.928 s，得到 translation_still，odom pass。南行登记段覆盖 9.954 s，净 Δy 为 +1.263 m，得到 unclassified / short_pose_coverage，odom unknown。calibration_status 返回 unverified_calibration_values。stop_speed_mps=0.02 与 min_stopped_s=1.0 已在开发索引登记，lateral_tol_m=0.05 仍为候选。

两个条件的 Gate1 各返回一次 fail。离线调度器随后实际调用 Gate2，各返回一次 unknown；输入记录缺少适用的接触检测证据。两个条件的 prefix_repeatability、frozen_ab_start 均为 unknown。两条 C-only 记录都缺 A 的实际冻结事件和同起点恢复读回。被试模板均跳过。

## 最小后续采集方案

1. 独立开发标定使用一个新 run ID。在运动前登记静止窗、连续南行窗的起止事件和时间轴，记录车体朝向与可用净空。在同一 run 内取得两窗各至少 30 s 的有效 C 位姿和 C odom，按已登记的 0.100 s 间隔上限及原标签规则验收。核实前者 translation_still / odom pass、后者 stable_south / odom pass，并用两段速度范围检查实停阈值。开发记录与检验条件的记录各自保留身份。已有占用、驶离完整前缀读回以及驶离双轴 32 s 稳定窗可继续用作条件验证。
2. 后续拟用于现场四格的记录须包含 A 实际冻结事件，A/B/C 同时刻的可恢复状态、冻结前可用的 C 观测及其时钟与序号。按重复前缀读回与各模板执行前的恢复读回验证配对起点，并记录对应试验的接触传感器预检及覆盖。当前 13.64 s 诊断短于 30 s 门槛；方案应在采前明确冻结前可用的观测时长，后续帧不能补齐该前缀。历史过线、settle_end、stop_deadline 已有实测时间和序号。

## 复算

在宿主机的项目根目录运行下列命令。程序校验逐项断言并与归档 CSV、JSON 逐字节比较；失败会返回非零。回放只用内存运行时和临时目录。

~~~bash
python3 -B experiments/map5_logistics/derived/c_state_four_cell_gate_corrected_20261225T102635Z/recompute.py
~~~

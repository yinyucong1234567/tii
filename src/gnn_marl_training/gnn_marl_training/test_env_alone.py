#!/usr/bin/env python3
import time
import sys
import numpy as np
sys.path.append('/home/yyc/TII/src/gnn_marl_training/gnn_marl_training')

from gnn_marl_env import GNNMARLEnv

print("🚀 开始环境独立测试（不通过训练框架）")

# 创建环境配置（与训练时一致，1个机器人，无障碍物）
config = {
    "num_agents": 1,
    "num_obstacles": 0,
    "map_number": 5,
    "obs_speed_scale": 0.0,
    "enable_local_map": False,
    "rolling_lookahead_dist": 0.0,  # 关闭路径跟踪
    "predictive_horizon_sec": 1.2,
    "predictive_social_ttc_safe": 2.2,
    "predictive_front_ttc_safe": 1.2,
    "predictive_min_sep": 0.55,
    "predictive_feature_enable": True,   # 开启所有特征
}

env = GNNMARLEnv(config)

print("✅ 环境实例化成功，开始 reset...")
obs, info = env.reset()
print(f"✅ reset 成功，obs 类型: {type(obs)}, 键: {list(obs.keys()) if isinstance(obs, dict) else 'not dict'}")

print("开始执行 5 步 step...")
for i in range(5):
    # 随机动作（线速度0.2，角速度0.1）
    action = {agent_id: np.array([0.2, 0.1], dtype=np.float32) for agent_id in obs.keys()}
    obs, rewards, dones, truncations, infos = env.step(action)
    print(f"Step {i+1}: rewards={rewards}, dones={dones}, truncations={truncations}")
    if dones and any(dones.values()):
        print("Episode 结束")
        break

print("✅ 环境测试完成，没有卡死！")
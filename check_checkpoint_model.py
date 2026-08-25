import pickle
import os
import numpy as np

paths = [
    "/home/yyc/TII/ray_results/MAPPO_MLP_LSTM_Stage1_Interact/best/policies/shared_policy/policy_state.pkl",
    "/home/yyc/TII/ray_results/MAPPO_MLP_LSTM_Stage1_Interact_test50k/best/policies/shared_policy/policy_state.pkl",
]


def show_structure(obj, prefix="", depth=0, max_depth=4):
    if depth > max_depth:
        return

    if isinstance(obj, dict):
        for k, v in obj.items():
            name = f"{prefix}.{k}" if prefix else str(k)

            if isinstance(v, np.ndarray):
                print(f"{name:70s} shape={v.shape}")

            elif isinstance(v, dict):
                print(f"{name:70s} [DICT]")
                show_structure(v, name, depth + 1, max_depth)

            elif isinstance(v, (list, tuple)):
                print(f"{name:70s} [{type(v).__name__}, len={len(v)}]")
                show_structure(v, name, depth + 1, max_depth)

    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            name = f"{prefix}[{i}]"

            if isinstance(v, np.ndarray):
                print(f"{name:70s} shape={v.shape}")

            elif isinstance(v, (dict, list, tuple)):
                show_structure(v, name, depth + 1, max_depth)


for path in paths:
    print("\n")
    print("=" * 100)
    print(path)
    print("=" * 100)

    with open(path, "rb") as f:
        data = pickle.load(f)

    print("TOP LEVEL:")
    print(list(data.keys()))

    print("\nPARAMETER SHAPES:")
    show_structure(data, max_depth=6)

#!/usr/bin/env bash
# Replay with the collection-version runner and the archived read-only evidence.
set -euo pipefail
batch_dir=$(cd "$(dirname "$0")" && pwd -P)
(cd "$batch_dir" && sha256sum --check runner_source.tar.gz.sha256)
replay_dir=$(mktemp -d)
trap 'rm -rf -- "$replay_dir"' EXIT
tar -xzf "$batch_dir/runner_source.tar.gz" -C "$replay_dir"
ln -s "$(dirname "$batch_dir")" "$replay_dir/derived"
python3 -B "$replay_dir/v3_four_cell/formal_cells.py" report "$(basename "$batch_dir")"

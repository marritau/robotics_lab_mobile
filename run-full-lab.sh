#!/usr/bin/env bash
set -euo pipefail

workspace_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

cleanup() {
  if [[ -n "${sitl_pid:-}" ]]; then kill -INT "${sitl_pid}" 2>/dev/null || true; fi
  if [[ -n "${ros_pid:-}" ]]; then kill -INT "${ros_pid}" 2>/dev/null || true; fi
  wait "${sitl_pid:-}" "${ros_pid:-}" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

bash "${workspace_dir}/run-lab.sh" "$@" &
ros_pid=$!

# Allow Gazebo to create the model and bind the JSON FDM socket first.
sleep 12
bash "${workspace_dir}/sitl-start.sh" &
sitl_pid=$!

wait "${ros_pid}" "${sitl_pid}"

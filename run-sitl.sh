#!/usr/bin/env bash
set -euo pipefail

workspace_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p "${workspace_dir}/sitl"
cd "${workspace_dir}/sitl"
exec "${workspace_dir}/3rdparty/ardupilot/Tools/autotest/sim_vehicle.py" \
  --out 127.0.0.1:14550 --out 127.0.0.1:14551 \
  -v Rover --add-param-file="${workspace_dir}/wildthumper.parm" \
  --model JSON --aircraft mobile_manipulator --map --console

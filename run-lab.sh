#!/usr/bin/env bash
set -eo pipefail

workspace_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source /opt/ros/humble/setup.bash
source "${workspace_dir}/install/local_setup.bash"
set -u
export GZ_SIM_SYSTEM_PLUGIN_PATH="${workspace_dir}/3rdparty/ardupilot_gazebo/build:${GZ_SIM_SYSTEM_PLUGIN_PATH:-}"
ros2 launch mobile_manipulator_lab mobile_manipulator.launch.py "$@"

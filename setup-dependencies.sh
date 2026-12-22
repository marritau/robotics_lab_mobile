#!/usr/bin/env bash
set -euo pipefail

workspace_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
third_party_dir="${workspace_dir}/3rdparty"
ardupilot_commit="1ebd4d996e8b6bbeb1462a9655c00aa861d5beef"
plugin_commit="16dcb6829586995e3bbf24914ed0606274473d56"

mkdir -p "${third_party_dir}"

if [[ ! -d "${third_party_dir}/ardupilot/.git" ]]; then
  git clone --recursive https://github.com/ArduPilot/ardupilot.git \
    "${third_party_dir}/ardupilot"
fi
git -C "${third_party_dir}/ardupilot" fetch origin "${ardupilot_commit}"
git -C "${third_party_dir}/ardupilot" checkout "${ardupilot_commit}"
git -C "${third_party_dir}/ardupilot" submodule update --init --recursive

if [[ ! -d "${third_party_dir}/ardupilot_gazebo/.git" ]]; then
  git clone https://github.com/ArduPilot/ardupilot_gazebo.git \
    "${third_party_dir}/ardupilot_gazebo"
fi
git -C "${third_party_dir}/ardupilot_gazebo" fetch origin "${plugin_commit}"
git -C "${third_party_dir}/ardupilot_gazebo" checkout "${plugin_commit}"

echo "Pinned ArduPilot and Gazebo plugin sources are ready in ${third_party_dir}."


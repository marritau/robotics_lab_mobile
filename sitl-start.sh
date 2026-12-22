#!/usr/bin/env bash
set -euo pipefail

workspace_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec bash "${workspace_dir}/run-sitl.sh" "$@"

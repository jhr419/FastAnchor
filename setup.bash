#!/usr/bin/env bash

if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  echo "Please source this file: source setup.bash" >&2
  exit 1
fi

_fast_anchor_workspace="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
_fast_anchor_unitree_setup="${_fast_anchor_workspace}/src/third_party/unitree_ros2/setup_default.sh"
_fast_anchor_overlay_setup="${_fast_anchor_workspace}/install/setup.bash"

if [[ ! -f "${_fast_anchor_unitree_setup}" ]]; then
  echo "Unitree setup not found: ${_fast_anchor_unitree_setup}" >&2
  unset _fast_anchor_workspace _fast_anchor_unitree_setup _fast_anchor_overlay_setup
  return 1
fi

if [[ ! -f "${_fast_anchor_overlay_setup}" ]]; then
  echo "FastAnchor is not built: ${_fast_anchor_overlay_setup}" >&2
  echo "Run: source /opt/ros/humble/setup.bash && colcon build --symlink-install" >&2
  unset _fast_anchor_workspace _fast_anchor_unitree_setup _fast_anchor_overlay_setup
  return 1
fi

source "${_fast_anchor_unitree_setup}" || {
  unset _fast_anchor_workspace _fast_anchor_unitree_setup _fast_anchor_overlay_setup
  return 1
}
source "${_fast_anchor_overlay_setup}" || {
  unset _fast_anchor_workspace _fast_anchor_unitree_setup _fast_anchor_overlay_setup
  return 1
}

echo "FastAnchor environment: ${_fast_anchor_workspace}"
unset _fast_anchor_workspace _fast_anchor_unitree_setup _fast_anchor_overlay_setup

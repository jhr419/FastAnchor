# Architecture

FastAnchor is organized as a ROS2 workspace with five in-house packages and
three third-party source trees.

## In-house Packages

- `fast_anchor_localization`: migrated ICP localization node. It subscribes to
  FAST-LIO odometry and registered clouds, accepts an initial pose, runs the
  existing ICP flow, and publishes corrected localization outputs.
- `fast_anchor_fusion`: optional frame adapters for leg/wheel odometry and a
  Unitree Go2 `SportModeState` converter around `robot_localization/ekf_node`.
  It produces fused odometry with the same `camera_init -> body` contract
  expected by the protected ICP implementation. In the default `none` mode,
  none of these fusion nodes are started.
- `fast_anchor_bringup`: launch/config/RViz orchestration. Its canonical
  `fast_anchor.launch.py` reads one `fast_anchor.yaml`, generates the temporary
  Livox network JSON, and directly starts the driver, FAST-LIO2, optional EKF,
  localization, static TF, and RViz nodes.
- `fast_anchor_interfaces`: custom status, ICP result, relocalization, and reset
  interfaces.
- `fast_anchor_tools`: standalone map and evaluation utility skeletons.

## Third-party Packages

- `src/third_party/FAST_LIO`
- `src/third_party/livox_ros_driver2`
- `src/third_party/unitree_ros2` (runtime message definitions/reference only;
  excluded from the FastAnchor colcon build)

These packages were moved only by path. Their internal code, package names,
CMake files, launch files, and configs are not modified by FastAnchor.

## Algorithm Migration Note

The previous `localization_adapter` node mixed ROS wrapping and ICP logic in one
source file. To avoid changing the working algorithm, the migrated
`fast_anchor_localization_node.cpp` intentionally keeps that flow together.
`fast_anchor_localization.cpp` is present as a future extraction point only.

# Troubleshooting

## Node Waits For Odometry

Check that FAST-LIO is publishing the configured odometry topic:

```bash
ros2 topic echo /Odometry --once
```

## Unitree Adapter Cannot Import `unitree_go`

FastAnchor intentionally does not build or link Unitree packages. If
`unitree_sportmode_to_odom.py` reports that `unitree_go.msg` is unavailable,
source the Unitree ROS 2 type-support workspace before the FastAnchor overlay:

```bash
source /opt/ros/humble/setup.bash
source /path/to/unitree/cyclonedds_ws/install/setup.bash
source ~/FastAnchor/setup.bash
```

Then verify both sides of the converter:

```bash
ros2 topic info /lf/sportmodestate -v
ros2 topic echo /leg_odom --once
```

Use `unitree_sportmode_topic:=/sportmodestate` if only the high-rate topic is
available with a legacy launch. For the canonical launch, set
`topics.unitree_sportmode`, `fusion.enable_unitree_adapter`, and
`topics.leg_odom` in `fast_anchor.yaml`.

## Fusion Does Not Start

Fusion is disabled by default. Set exactly one supported mode under
`fast_anchor_bringup.ros__parameters.fusion` in `fast_anchor.yaml`:

```yaml
mode: "leg"  # or "wheel"
```

Wheel mode expects `nav_msgs/msg/Odometry` on `topics.wheel_odom`; leg mode
expects the same type on `topics.leg_odom` unless the Unitree converter is
enabled. Any other mode value is rejected during launch.

## Node Waits For Initial Pose

Publish `/initialpose` from RViz with the 2D Pose Estimate tool, or set
`use_initial_pose_param: true` and configure `initial_pose_xyz` /
`initial_pose_rpy`.

## ICP Map Is Empty

By default, verify these files exist:

- `maps/map_preprocessed.pcd`
- `maps/map_visualization.pcd`

For custom names or directories, edit the `maps` section in
`config/fast_anchor.yaml`. The launch prints the resolved absolute map path at
startup.

## Driver Or FAST-LIO2 Executable Is Missing

The canonical launch directly starts:

- `livox_ros_driver2/livox_ros_driver2_node`
- `fast_lio/fastlio_mapping`

Run `ros2 pkg executables livox_ros_driver2` and `ros2 pkg executables fast_lio`
after sourcing `install/setup.bash` if either process cannot be found.

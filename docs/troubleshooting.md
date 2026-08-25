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
source ~/FastAnchor/install/setup.bash
```

Then verify both sides of the converter:

```bash
ros2 topic info /lf/sportmodestate -v
ros2 topic echo /leg_odom --once
```

Use `unitree_sportmode_topic:=/sportmodestate` if only the high-rate topic is
available. If another node already publishes standard leg odometry, launch
with `enable_unitree_sportmode_adapter:=false` and set `leg_odom_topic`.

## Fusion Does Not Start

Fusion is disabled by default. Select exactly one supported mode:

```bash
odometry_fusion_mode:=leg
odometry_fusion_mode:=wheel
```

Wheel mode expects `nav_msgs/msg/Odometry` on `wheel_odom_topic`; leg mode
expects the same type on `leg_odom_topic` unless the Unitree converter is
enabled. Any other mode value is rejected during launch.

## Node Waits For Initial Pose

Publish `/initialpose` from RViz with the 2D Pose Estimate tool, or set
`use_initial_pose_param: true` and configure `initial_pose_xyz` /
`initial_pose_rpy`.

## ICP Map Is Empty

Verify the configured PCD paths:

- `map_pcd_path`
- `visualization_map_pcd_path`
- `icp_map_pcd_path`

## Third-party Launch Include Fails

`fast_anchor_mid360.launch.py` assumes:

- package `livox_ros_driver2`, launch `launch_ROS2/msg_MID360_launch.py`
- package `fast_lio`, launch `launch/mapping.launch.py`

If your upstream packages differ, update the bringup launch file or pass a
custom launch composition without modifying third-party package internals.

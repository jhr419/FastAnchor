# Dependency Guide

FastAnchor expects a ROS2 environment with:

- `rclcpp`
- `sensor_msgs`, `nav_msgs`, `geometry_msgs`, `std_msgs`, `std_srvs`
- `tf2`, `tf2_ros`, `tf2_geometry_msgs`
- PCL, `pcl_ros`, `pcl_conversions`
- `robot_localization` for optional EKF fusion
- `rosidl_default_generators` for `fast_anchor_interfaces`

Third-party workspace packages:

- `fast_lio` from `src/third_party/FAST_LIO`
- `livox_ros_driver2` from `src/third_party/livox_ros_driver2`

The Unitree Go2 source under `src/third_party/unitree_ros2` is marked with
`COLCON_IGNORE`, so a FastAnchor build does not compile it. The optional
`SportModeState` converter dynamically imports `unitree_go.msg` at runtime;
source an existing Unitree ROS environment only when that converter is used.
Wheel mode consumes standard `nav_msgs/msg/Odometry` and adds no vendor SDK or
message dependency.

Build from the workspace root:

```bash
colcon build --symlink-install
source install/setup.bash
```

# Leg And Wheel Odometry Fusion

FastAnchor can optionally fuse FAST-LIO with leg or wheel odometry using the
ROS 2 `robot_localization` EKF. The existing ICP algorithm and all public
FastAnchor output interfaces remain unchanged.

## Mode Selection

`odometry_fusion_mode` accepts exactly three values:

- `none` (default): start no EKF or frame adapters; localization reads the
  original FAST-LIO `/Odometry` directly.
- `leg`: fuse FAST-LIO pose with standard leg odometry. The optional Unitree
  converter can generate that odometry from `SportModeState`.
- `wheel`: fuse FAST-LIO pose with standard wheel odometry.

## Data Flow

```text
/Odometry (camera_init -> body)
  -> body/base frame adapter
  -> /fast_anchor/fusion/fast_lio_base_odom ----+
                                                 |
/leg_odom or /wheel_odom                         v
  (optional Unitree adapter feeds /leg_odom) --> EKF
                                                 |
                                                 v
                         /fast_anchor/fusion/filtered_base_odom
                                                 |
                         base/body frame adapter |
                                                 v
                       /fast_anchor/fusion/fused_body_odom
                                                 |
                                                 v
                                  FastAnchor ICP localization
```

The EKF estimates continuous local motion in `camera_init`. FAST-LIO supplies
the absolute 6DoF pose. Leg mode uses body-frame `vx`, `vy`, and `vz` by
default. Wheel mode uses body-frame `vx`, `vy`, and yaw rate by default. ICP
still anchors that local estimate to the PCD map through `map -> camera_init`.

The EKF sets `publish_tf: false`. FastAnchor remains the owner of the corrected
TF, so enabling fusion does not introduce another TF publisher.

The public outputs remain `/fast_anchor/pose`, `/fast_anchor/odom`,
`/fast_anchor/path`, `/fast_anchor/status`, `/fast_anchor/icp_result`, and the
existing debug clouds. `/fast_anchor/fusion/fused_body_odom` is an internal
input to the localization node when fusion is active.

## Build Isolation

`src/third_party/unitree_ros2/COLCON_IGNORE` prevents a build from the
FastAnchor root from discovering Unitree's nested packages. The fusion package
has no build or manifest dependency on `unitree_go`.

The optional Go2 converter still needs `unitree_go.msg` at runtime because ROS
must deserialize `/sportmodestate`. If that topic is already visible in the
current ROS environment, its type support is normally already sourced. Source
that environment before the FastAnchor overlay:

```bash
source /opt/ros/humble/setup.bash
source /path/to/unitree/cyclonedds_ws/install/setup.bash
cd ~/FastAnchor
colcon build --symlink-install
source install/setup.bash
```

FastAnchor itself does not trigger a Unitree build. Unitree can still be built
separately from its own `cyclonedds_ws` when necessary.

## Run With Go2

For the full MID360 system:

```bash
ros2 launch fast_anchor_bringup fast_anchor_mid360.launch.py \
  odometry_fusion_mode:=leg \
  unitree_sportmode_topic:=/lf/sportmodestate
```

For a bag or separately started FAST-LIO:

```bash
ros2 launch fast_anchor_bringup localization_only.launch.py \
  odometry_fusion_mode:=leg \
  unitree_sportmode_topic:=/lf/sportmodestate
```

Use `/sportmodestate` instead when the high-rate topic is required and the
network/CPU budget permits it.

## Use Existing Standard Odometry

If another node already converts leg odometry to `nav_msgs/msg/Odometry`, skip
the Unitree adapter:

```bash
ros2 launch fast_anchor_bringup localization_only.launch.py \
  odometry_fusion_mode:=leg \
  enable_unitree_sportmode_adapter:=false \
  leg_odom_topic:=/your/leg_odom
```

The supplied message must express `twist` in its `child_frame_id`, normally
`base_link`, and provide meaningful twist covariance.

## Use Wheel Odometry

Wheel odometry must be a standard `nav_msgs/msg/Odometry` message whose
`twist` is expressed in `child_frame_id`, normally `base_link`:

```bash
ros2 launch fast_anchor_bringup localization_only.launch.py \
  odometry_fusion_mode:=wheel \
  wheel_odom_topic:=/your/wheel_odom
```

The default wheel observation vector supports differential and omnidirectional
bases by using `vx`, `vy`, and yaw rate. For a nonholonomic base, give lateral
velocity an appropriate covariance or customize `odom1_config` in the launch
file after validating the sensor model.

## Configuration And Tuning

The primary fusion config is:

```text
src/fast_anchor_bringup/config/odometry_fusion_ekf.yaml
```

Important settings:

- `odom0_config`: absolute 6DoF FAST-LIO pose.
- `odom1_config`: selected by launch: leg `vx, vy, vz`; wheel `vx, vy, vyaw`.
- `two_d_mode`: keep `false` for full legged-robot 3D motion; set `true` only
  for a genuinely planar deployment.
- `base_to_body_xyz/rpy`: must exactly match the localization config.
- `twist_covariance_diagonal`: start conservatively, then estimate from bags.
- `process_noise_covariance`: tune only after input covariances are credible.

Do not enable auxiliary pose and FAST-LIO pose together as two absolute pose
sources: their odometry origins may be independent. To use integrated leg or
wheel pose, configure it as a differential observation and validate the frame
alignment explicitly.

Check the live pipeline with:

```bash
ros2 topic hz /leg_odom
ros2 topic hz /fast_anchor/fusion/fused_body_odom
ros2 topic echo /diagnostics --once
ros2 topic echo /fast_anchor/fusion/fused_body_odom --once
```

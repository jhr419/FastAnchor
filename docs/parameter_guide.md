# Parameter Guide

The canonical full-system configuration is:

```text
src/fast_anchor_bringup/config/fast_anchor.yaml
```

`fast_anchor.launch.py` accepts only `config_file`; every runtime setting is
managed in that YAML. The main sections are:

- `fast_anchor_bringup.ros__parameters.startup`: node startup switches and
  RViz settings. MID360 and FAST-LIO2 default to enabled.
- `maps`: map directory and PCD names. Relative paths resolve to the workspace
  or installed package `maps/` directory.
- `frames`, `topics`, and `extrinsics`: shared interface and transform values.
- `fusion`: `none`, `leg`, or `wheel`, plus the selectable EKF observation
  vectors.
- `livox_network`: MID360 and host addresses/ports. Bringup generates the
  driver JSON from this section at runtime.
- `livox_lidar_publisher`: Livox ROS driver parameters.
- `laser_mapping`: FAST-LIO2 preprocessing, mapping, publication, and noise
  parameters.
- `fast_anchor_localization_node`: ICP, map, initial pose, and debug settings.
- `unitree_sportmode_to_odom` and `fast_anchor_ekf`: converter covariance and
  EKF settings.

One-click startup:

```bash
ros2 launch fast_anchor_bringup fast_anchor.launch.py
```

Use a deployment-specific copy of the unified YAML when needed:

```bash
ros2 launch fast_anchor_bringup fast_anchor.launch.py \
  config_file:=/absolute/path/fast_anchor.yaml
```

Important behavior-protected ICP defaults remain:

- `cloud_preprocess.voxel_leaf_size: 0.25`
- `min_scan_points: 120`
- `icp.max_correspondence_distance: 2.0`
- `icp.transformation_epsilon: 0.01`
- `icp.euclidean_fitness_epsilon: 0.01`
- `icp.max_iterations: 40`
- `icp.fitness_score_threshold: 2.0`
- `icp.relocalization_interval_s: 0.2`

The older `localization_only.launch.py` and `bag_localization.launch.py`
remain for focused testing and backward compatibility; their legacy launch
arguments are not part of the canonical one-click configuration path.

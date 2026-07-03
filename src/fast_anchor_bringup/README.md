# fast_anchor_bringup

Launch, configuration, and RViz entry points for FastAnchor.

## Common Commands

```bash
ros2 launch fast_anchor_bringup localization_only.launch.py
ros2 launch fast_anchor_bringup fast_anchor_mid360.launch.py
ros2 launch fast_anchor_bringup bag_localization.launch.py bag_path:=/path/to/bag
ros2 launch fast_anchor_bringup rviz.launch.py
```

`fast_anchor_mid360.launch.py` includes the upstream package names
`livox_ros_driver2` and `fast_lio`. If it fails to include third-party launch
files, verify the real package names and launch file names in the installed
third-party packages.

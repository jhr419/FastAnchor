# fast_anchor_bringup

Launch, configuration, and RViz entry points for FastAnchor.

## Common Commands

```bash
ros2 launch fast_anchor_bringup fast_anchor.launch.py
ros2 launch fast_anchor_bringup localization_only.launch.py
ros2 launch fast_anchor_bringup fast_anchor_mid360.launch.py
ros2 launch fast_anchor_bringup bag_localization.launch.py bag_path:=/path/to/bag
ros2 launch fast_anchor_bringup rviz.launch.py
```

`fast_anchor.launch.py` is the canonical one-click entry. It reads only
`config/fast_anchor.yaml`; by default it starts the MID360 driver and the
bundled FAST-LIO2 frontend, resolves PCD files from `maps/`, and starts
FastAnchor localization and RViz. `fast_anchor_mid360.launch.py` is a
compatibility alias for the same entry.

# fast_anchor_fusion

This package adapts FAST-LIO and optional leg or wheel odometry for the local
EKF used by FastAnchor. It does not change the ICP implementation or the
FastAnchor output interfaces.

## Nodes

### `odom_frame_adapter_node`

Converts FAST-LIO's `camera_init -> body` odometry to
`camera_init -> base_link` before the EKF, then converts the filtered result
back to `camera_init -> body` for the existing FastAnchor localization node.
Pose, twist, pose covariance, and twist covariance are transformed with the
configured rigid extrinsic.

### `unitree_sportmode_to_odom.py`

Optionally converts `unitree_go/msg/SportModeState` into standard
`nav_msgs/msg/Odometry`. The script imports `unitree_go` only at runtime; the
FastAnchor build does not find, link, or compile the Unitree packages.

Unitree reports `velocity` in its odometry frame. The converter rotates that
velocity into `base_link`, as required by the `nav_msgs/Odometry` twist
convention. The Unitree quaternion order is interpreted as `w, x, y, z`.

The converter inserts configurable covariance values because
`SportModeState` does not contain covariance. Tune these values from real bag
data before relying on the EKF for production operation.

# Topic Interface

## Inputs

- FAST-LIO odometry: `/Odometry`
- FAST-LIO registered cloud: `/cloud_registered_body`
- Initial pose: `/initialpose`
- Unitree Go2 state (optional): `/lf/sportmodestate`
- Standard leg odometry (optional): `/leg_odom`
- Standard wheel odometry (optional): `/wheel_odom`

These are configured through `topics.fast_lio_odom`,
`topics.fast_lio_cloud`, and `topics.initial_pose`.

With `fusion.mode: "none"` in the unified YAML (the default), localization
reads `/Odometry` directly and no fusion topics or nodes are created. With
`leg` or `wheel`, bringup selects `/fast_anchor/fusion/fused_body_odom` as its
internal localization odometry input. Internal fusion topics are:

- `/leg_odom`: standard odometry converted from Go2 `SportModeState`.
- `/wheel_odom`: default standard wheel odometry input.
- `/fast_anchor/fusion/fast_lio_base_odom`: adapted EKF input.
- `/fast_anchor/fusion/filtered_base_odom`: raw EKF output.
- `/fast_anchor/fusion/fused_body_odom`: fused odometry with the original
  FAST-LIO body frame contract.

## Outputs

Bringup defaults:

- `/fast_anchor/pose`: corrected pose.
- `/fast_anchor/odom`: corrected odometry-style pose.
- `/fast_anchor/path`: accumulated corrected path.
- `/fast_anchor/status`: `fast_anchor_interfaces/msg/LocalizationStatus`.
- `/fast_anchor/icp_result`: `fast_anchor_interfaces/msg/IcpResult`.
- `/fast_anchor/aligned_cloud`: latest ICP aligned cloud.
- `/fast_anchor/local_map`: ICP target map debug cloud.
- `/fast_anchor/global_map`: visualization map debug cloud.

The node still accepts legacy flat output parameters such as `pose_topic` and
`aligned_cloud_topic`.

The output list, message types, and TF ownership are identical in `none`,
`leg`, and `wheel` modes. Fusion only changes the internal odometry source used
by the existing localization node.

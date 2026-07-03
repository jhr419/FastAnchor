# TF Tree

Recommended FastAnchor TF tree:

```text
map
`-- odom
    `-- base_link
        `-- livox_frame
```

Responsibilities:

- FAST-LIO publishes `odom -> base_link`.
- `fast_anchor_localization_node` publishes `map -> odom`.
- `tf2_ros/static_transform_publisher` publishes `base_link -> livox_frame`.

The migrated node keeps compatibility parameters:

- `publish_tf`
- `publish_base_tf`
- `odom_coincident_with_base`

The bringup config sets `publish_base_tf: false` and
`odom_coincident_with_base: false` for the recommended TF ownership split.

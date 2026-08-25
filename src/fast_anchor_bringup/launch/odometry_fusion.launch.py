from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


LEG_ODOM_CONFIG = [
    False, False, False,
    False, False, False,
    True, True, True,
    False, False, False,
    False, False, False,
]

WHEEL_ODOM_CONFIG = [
    False, False, False,
    False, False, False,
    True, True, False,
    False, False, True,
    False, False, False,
]


def _is_true(value):
    return value.strip().lower() in ("true", "1", "yes", "on")


def _launch_fusion(context):
    mode = LaunchConfiguration("odometry_fusion_mode").perform(context).strip().lower()
    if mode not in ("none", "leg", "wheel"):
        raise RuntimeError(
            "odometry_fusion_mode must be one of: none, leg, wheel "
            f"(got '{mode}')"
        )

    if mode == "none":
        return []

    use_sim_time = LaunchConfiguration("use_sim_time")
    fusion_config_file = LaunchConfiguration("fusion_config_file")
    fast_lio_odom_topic = LaunchConfiguration("fast_lio_odom_topic")
    fused_odom_topic = LaunchConfiguration("fused_odom_topic")
    auxiliary_odom_topic = LaunchConfiguration(
        "leg_odom_topic" if mode == "leg" else "wheel_odom_topic"
    )

    actions = []
    enable_unitree_adapter = _is_true(
        LaunchConfiguration("enable_unitree_sportmode_adapter").perform(context)
    )
    if mode == "leg" and enable_unitree_adapter:
        actions.append(
            Node(
                package="fast_anchor_fusion",
                executable="unitree_sportmode_to_odom.py",
                name="unitree_sportmode_to_odom",
                output="screen",
                parameters=[
                    fusion_config_file,
                    {
                        "use_sim_time": use_sim_time,
                        "input_topic": LaunchConfiguration("unitree_sportmode_topic"),
                        "output_topic": auxiliary_odom_topic,
                    },
                ],
            )
        )

    actions.extend([
        Node(
            package="fast_anchor_fusion",
            executable="odom_frame_adapter_node",
            name="fast_anchor_odom_frame_adapter",
            output="screen",
            parameters=[
                fusion_config_file,
                {
                    "use_sim_time": use_sim_time,
                    "topics.raw_fast_lio_odom": fast_lio_odom_topic,
                    "topics.fused_body_odom": fused_odom_topic,
                },
            ],
        ),
        Node(
            package="robot_localization",
            executable="ekf_node",
            name="fast_anchor_ekf",
            output="screen",
            parameters=[
                fusion_config_file,
                {
                    "use_sim_time": use_sim_time,
                    "odom1": auxiliary_odom_topic,
                    "odom1_config": (
                        LEG_ODOM_CONFIG if mode == "leg" else WHEEL_ODOM_CONFIG
                    ),
                },
            ],
            remappings=[
                (
                    "odometry/filtered",
                    "/fast_anchor/fusion/filtered_base_odom",
                ),
            ],
        ),
    ])
    return actions


def generate_launch_description():

    default_config = PathJoinSubstitution([
        FindPackageShare("fast_anchor_bringup"),
        "config",
        "odometry_fusion_ekf.yaml",
    ])

    return LaunchDescription([
        DeclareLaunchArgument("odometry_fusion_mode", default_value="none"),
        DeclareLaunchArgument("use_sim_time", default_value="false"),
        DeclareLaunchArgument("fusion_config_file", default_value=default_config),
        DeclareLaunchArgument("fast_lio_odom_topic", default_value="/Odometry"),
        DeclareLaunchArgument("leg_odom_topic", default_value="/leg_odom"),
        DeclareLaunchArgument("wheel_odom_topic", default_value="/wheel_odom"),
        DeclareLaunchArgument(
            "fused_odom_topic",
            default_value="/fast_anchor/fusion/fused_body_odom",
        ),
        DeclareLaunchArgument(
            "enable_unitree_sportmode_adapter",
            default_value="true",
        ),
        DeclareLaunchArgument(
            "unitree_sportmode_topic",
            default_value="/lf/sportmodestate",
        ),
        OpaqueFunction(function=_launch_fusion),
    ])

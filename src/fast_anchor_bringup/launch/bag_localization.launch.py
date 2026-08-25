from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution, PythonExpression
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    bag_path = LaunchConfiguration("bag_path")
    use_sim_time = LaunchConfiguration("use_sim_time")
    config_file = LaunchConfiguration("config_file")
    rviz = LaunchConfiguration("rviz")
    rviz_config = LaunchConfiguration("rviz_config")
    odometry_fusion_mode = LaunchConfiguration("odometry_fusion_mode")
    fusion_config_file = LaunchConfiguration("fusion_config_file")
    fast_lio_odom_topic = LaunchConfiguration("fast_lio_odom_topic")
    leg_odom_topic = LaunchConfiguration("leg_odom_topic")
    wheel_odom_topic = LaunchConfiguration("wheel_odom_topic")
    fused_odom_topic = LaunchConfiguration("fused_odom_topic")
    enable_unitree_sportmode_adapter = LaunchConfiguration(
        "enable_unitree_sportmode_adapter"
    )
    unitree_sportmode_topic = LaunchConfiguration("unitree_sportmode_topic")

    default_config = PathJoinSubstitution([
        FindPackageShare("fast_anchor_bringup"),
        "config",
        "fast_anchor_localization.yaml",
    ])
    default_rviz = PathJoinSubstitution([
        FindPackageShare("fast_anchor_bringup"),
        "rviz",
        "fast_anchor.rviz",
    ])
    default_fusion_config = PathJoinSubstitution([
        FindPackageShare("fast_anchor_bringup"),
        "config",
        "odometry_fusion_ekf.yaml",
    ])
    fusion_launch = PathJoinSubstitution([
        FindPackageShare("fast_anchor_bringup"),
        "launch",
        "odometry_fusion.launch.py",
    ])
    localization_odom_topic = PythonExpression([
        "'", fused_odom_topic, "' if '", odometry_fusion_mode,
        "'.lower() in ('leg', 'wheel') else '",
        fast_lio_odom_topic, "'",
    ])

    return LaunchDescription([
        DeclareLaunchArgument("bag_path", default_value=""),
        DeclareLaunchArgument("use_sim_time", default_value="true"),
        DeclareLaunchArgument("config_file", default_value=default_config),
        DeclareLaunchArgument("rviz", default_value="true"),
        DeclareLaunchArgument("rviz_config", default_value=default_rviz),
        DeclareLaunchArgument("odometry_fusion_mode", default_value="none"),
        DeclareLaunchArgument("fusion_config_file", default_value=default_fusion_config),
        DeclareLaunchArgument("fast_lio_odom_topic", default_value="/Odometry"),
        DeclareLaunchArgument("leg_odom_topic", default_value="/leg_odom"),
        DeclareLaunchArgument("wheel_odom_topic", default_value="/wheel_odom"),
        DeclareLaunchArgument(
            "enable_unitree_sportmode_adapter",
            default_value="true",
        ),
        DeclareLaunchArgument(
            "unitree_sportmode_topic",
            default_value="/lf/sportmodestate",
        ),
        DeclareLaunchArgument(
            "fused_odom_topic",
            default_value="/fast_anchor/fusion/fused_body_odom",
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(fusion_launch),
            launch_arguments={
                "odometry_fusion_mode": odometry_fusion_mode,
                "use_sim_time": use_sim_time,
                "fusion_config_file": fusion_config_file,
                "fast_lio_odom_topic": fast_lio_odom_topic,
                "leg_odom_topic": leg_odom_topic,
                "wheel_odom_topic": wheel_odom_topic,
                "fused_odom_topic": fused_odom_topic,
                "enable_unitree_sportmode_adapter": enable_unitree_sportmode_adapter,
                "unitree_sportmode_topic": unitree_sportmode_topic,
            }.items(),
        ),
        Node(
            package="fast_anchor_localization",
            executable="fast_anchor_localization_node",
            name="fast_anchor_localization_node",
            output="screen",
            parameters=[
                config_file,
                {
                    "use_sim_time": use_sim_time,
                    "odom_topic": localization_odom_topic,
                    "topics.fast_lio_odom": localization_odom_topic,
                },
            ],
        ),
        ExecuteProcess(
            cmd=["ros2", "bag", "play", bag_path, "--clock"],
            output="screen",
            condition=IfCondition(PythonExpression(["'", bag_path, "' != ''"])),
        ),
        Node(
            package="rviz2",
            executable="rviz2",
            name="rviz2",
            output="screen",
            arguments=["-d", rviz_config],
            condition=IfCondition(rviz),
        ),
    ])

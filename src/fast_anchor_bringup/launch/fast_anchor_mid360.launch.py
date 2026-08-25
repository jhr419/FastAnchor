from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import (
    LaunchConfiguration,
    PathJoinSubstitution,
    PythonExpression,
)
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    use_sim_time = LaunchConfiguration("use_sim_time")
    start_livox_driver = LaunchConfiguration("start_livox_driver")
    start_fastlio = LaunchConfiguration("start_fastlio")
    start_fastlio_rviz = LaunchConfiguration("start_fastlio_rviz")
    start_rviz = LaunchConfiguration("rviz")
    config_file = LaunchConfiguration("config_file")
    map_pcd_path = LaunchConfiguration("map_pcd_path")
    visualization_map_pcd_path = LaunchConfiguration("visualization_map_pcd_path")
    icp_map_pcd_path = LaunchConfiguration("icp_map_pcd_path")
    fastlio_config_file = LaunchConfiguration("fastlio_config_file")
    fastlio_lidar_topic = LaunchConfiguration("fastlio_lidar_topic")
    fastlio_imu_topic = LaunchConfiguration("fastlio_imu_topic")
    fastlio_lidar_type = LaunchConfiguration("fastlio_lidar_type")
    fastlio_localization_mode = LaunchConfiguration("fastlio_localization_mode")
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

    livox_launch = PathJoinSubstitution([
        FindPackageShare("livox_ros_driver2"),
        "launch_ROS2",
        "msg_MID360_launch.py",
    ])
    fastlio_launch = PathJoinSubstitution([
        FindPackageShare("fast_lio"),
        "launch",
        "mapping.launch.py",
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
        DeclareLaunchArgument("use_sim_time", default_value="false"),
        DeclareLaunchArgument("start_livox_driver", default_value="true"),
        DeclareLaunchArgument("start_fastlio", default_value="true"),
        DeclareLaunchArgument("start_fastlio_rviz", default_value="false"),
        DeclareLaunchArgument("rviz", default_value="true"),
        DeclareLaunchArgument("config_file", default_value=default_config),
        DeclareLaunchArgument("rviz_config", default_value=default_rviz),
        DeclareLaunchArgument("map_pcd_path", default_value="maps/map_preprocessed.pcd"),
        DeclareLaunchArgument(
            "visualization_map_pcd_path",
            default_value="maps/map_visualization.pcd",
        ),
        DeclareLaunchArgument("icp_map_pcd_path", default_value="maps/map_preprocessed.pcd"),
        DeclareLaunchArgument("fastlio_config_file", default_value="mid360_localization.yaml"),
        DeclareLaunchArgument("fastlio_lidar_topic", default_value="/livox/lidar"),
        DeclareLaunchArgument("fastlio_imu_topic", default_value="/livox/imu"),
        DeclareLaunchArgument("fastlio_lidar_type", default_value="1"),
        # The bundled FAST-LIO odom-only branch skips LiDAR map matching and
        # quickly drifts under pure IMU integration. Keep normal scan matching
        # enabled; map publication and PCD saving remain disabled by YAML.
        DeclareLaunchArgument("fastlio_localization_mode", default_value="false"),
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
        GroupAction(
            scoped=True,
            actions=[
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(livox_launch),
                    condition=IfCondition(start_livox_driver),
                ),
            ],
        ),
        GroupAction(
            scoped=True,
            actions=[
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(fastlio_launch),
                    condition=IfCondition(start_fastlio),
                    launch_arguments={
                        "use_sim_time": use_sim_time,
                        "config_path": PathJoinSubstitution([
                            FindPackageShare("fast_lio"),
                            "config",
                        ]),
                        "config_file": fastlio_config_file,
                        "rviz": start_fastlio_rviz,
                        "lid_topic": fastlio_lidar_topic,
                        "imu_topic": fastlio_imu_topic,
                        "lidar_type": fastlio_lidar_type,
                        "localization_mode": fastlio_localization_mode,
                    }.items(),
                ),
            ],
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
                    "map_pcd_path": map_pcd_path,
                    "visualization_map_pcd_path": visualization_map_pcd_path,
                    "icp_map_pcd_path": icp_map_pcd_path,
                    "map.pcd_path": map_pcd_path,
                    "map.visualization_pcd_path": visualization_map_pcd_path,
                    "map.icp_pcd_path": icp_map_pcd_path,
                    "odom_topic": localization_odom_topic,
                    "topics.fast_lio_odom": localization_odom_topic,
                },
            ],
        ),
        Node(
            package="tf2_ros",
            executable="static_transform_publisher",
            name="base_link_to_livox_frame",
            arguments=[
                "--x", "0.3",
                "--y", "0.0",
                "--z", "0.38",
                "--roll", "-0.034101",
                "--pitch", "0.566395",
                "--yaw", "0.0",
                "--frame-id", "base_link",
                "--child-frame-id", "livox_frame",
            ],
        ),
        Node(
            package="rviz2",
            executable="rviz2",
            name="rviz2",
            output="screen",
            arguments=["-d", rviz_config],
            condition=IfCondition(start_rviz),
        ),
    ])

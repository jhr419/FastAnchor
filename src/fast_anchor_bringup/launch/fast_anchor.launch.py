import json
import os
from pathlib import Path
import tempfile

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    LogInfo,
    OpaqueFunction,
    RegisterEventHandler,
)
from launch.event_handlers import OnShutdown
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
import yaml


_TEMPORARY_FILES = set()


def _require_mapping(parent, key):
    value = parent.get(key)
    if not isinstance(value, dict):
        raise RuntimeError(f"'{key}' must be a mapping in the unified config")
    return value


def _require_list(parent, key, length):
    value = parent.get(key)
    if not isinstance(value, list) or len(value) != length:
        raise RuntimeError(
            f"'{key}' must be a list containing exactly {length} values"
        )
    return value


def _as_bool(value, key):
    if not isinstance(value, bool):
        raise RuntimeError(f"'{key}' must be true or false")
    return value


def _as_int(value, key):
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not float(value).is_integer()
    ):
        raise RuntimeError(f"'{key}' must be an integer")
    return int(value)


def _resolve_path(raw_path, config_path, package_share):
    path = Path(str(raw_path)).expanduser()
    if path.is_absolute():
        return path.resolve()

    roots = [config_path.parent]
    roots.extend(config_path.parents)
    roots.extend([package_share, Path.cwd()])
    checked = set()
    for root in roots:
        candidate = (root / path).resolve()
        if candidate in checked:
            continue
        checked.add(candidate)
        if candidate.exists():
            return candidate

    return (config_path.parent / path).resolve()


def _resolve_map_file(map_directory, value):
    path = Path(str(value)).expanduser()
    if path.is_absolute():
        return path.resolve()
    return (map_directory / path).resolve()


def _write_livox_network_config(livox):
    lidar_ports = _require_mapping(livox, "lidar_ports")
    host = _require_mapping(livox, "host")
    lidar = _require_mapping(livox, "lidar")
    extrinsic = _require_mapping(lidar, "extrinsic")

    output = {
        "lidar_summary_info": {
            "lidar_type": _as_int(livox["lidar_type"], "livox_network.lidar_type")
        },
        "MID360": {
            "lidar_net_info": {
                key: _as_int(value, f"livox_network.lidar_ports.{key}")
                for key, value in lidar_ports.items()
            },
            "host_net_info": {
                "cmd_data_ip": host["ip"],
                "cmd_data_port": _as_int(
                    host["cmd_data_port"], "livox_network.host.cmd_data_port"
                ),
                "push_msg_ip": host["ip"],
                "push_msg_port": _as_int(
                    host["push_msg_port"], "livox_network.host.push_msg_port"
                ),
                "point_data_ip": host["ip"],
                "point_data_port": _as_int(
                    host["point_data_port"], "livox_network.host.point_data_port"
                ),
                "imu_data_ip": host["ip"],
                "imu_data_port": _as_int(
                    host["imu_data_port"], "livox_network.host.imu_data_port"
                ),
                "log_data_ip": host.get("log_data_ip", ""),
                "log_data_port": _as_int(
                    host["log_data_port"], "livox_network.host.log_data_port"
                ),
            },
        },
        "lidar_configs": [
            {
                "ip": lidar["ip"],
                "pcl_data_type": _as_int(
                    lidar["pcl_data_type"], "livox_network.lidar.pcl_data_type"
                ),
                "pattern_mode": _as_int(
                    lidar["pattern_mode"], "livox_network.lidar.pattern_mode"
                ),
                "extrinsic_parameter": {
                    "roll": extrinsic["roll"],
                    "pitch": extrinsic["pitch"],
                    "yaw": extrinsic["yaw"],
                    "x": _as_int(
                        extrinsic["x"], "livox_network.lidar.extrinsic.x"
                    ),
                    "y": _as_int(
                        extrinsic["y"], "livox_network.lidar.extrinsic.y"
                    ),
                    "z": _as_int(
                        extrinsic["z"], "livox_network.lidar.extrinsic.z"
                    ),
                },
            }
        ],
    }

    descriptor, path = tempfile.mkstemp(
        prefix="fast_anchor_mid360_", suffix=".json"
    )
    with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
        json.dump(output, stream, indent=2)
        stream.write("\n")
    _TEMPORARY_FILES.add(path)
    return path


def _cleanup_temporary_files(context):
    del context
    for path in tuple(_TEMPORARY_FILES):
        try:
            os.unlink(path)
        except FileNotFoundError:
            pass
        finally:
            _TEMPORARY_FILES.discard(path)
    return []


def _launch_setup(context):
    config_path = Path(
        LaunchConfiguration("config_file").perform(context)
    ).expanduser().resolve()
    if not config_path.is_file():
        raise RuntimeError(f"Unified config does not exist: {config_path}")

    with config_path.open("r", encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    if not isinstance(config, dict):
        raise RuntimeError("Unified config root must be a mapping")

    bringup = _require_mapping(config, "fast_anchor_bringup")
    settings = _require_mapping(bringup, "ros__parameters")
    startup = _require_mapping(settings, "startup")
    maps = _require_mapping(settings, "maps")
    frames = _require_mapping(settings, "frames")
    topics = _require_mapping(settings, "topics")
    extrinsics = _require_mapping(settings, "extrinsics")
    fusion = _require_mapping(settings, "fusion")
    livox = _require_mapping(settings, "livox_network")

    use_sim_time = _as_bool(startup["use_sim_time"], "startup.use_sim_time")
    start_livox = _as_bool(
        startup["start_livox_driver"], "startup.start_livox_driver"
    )
    start_fast_lio2 = _as_bool(
        startup["start_fast_lio2"], "startup.start_fast_lio2"
    )
    start_rviz = _as_bool(startup["start_rviz"], "startup.start_rviz")
    start_static_tf = _as_bool(
        startup["start_static_tf"], "startup.start_static_tf"
    )

    fusion_mode = str(fusion["mode"]).strip().lower()
    if fusion_mode not in ("none", "leg", "wheel"):
        raise RuntimeError(
            "fusion.mode must be one of: none, leg, wheel "
            f"(got '{fusion_mode}')"
        )

    package_share = Path(get_package_share_directory("fast_anchor_bringup"))
    map_directory = _resolve_path(maps["directory"], config_path, package_share)
    icp_map = _resolve_map_file(map_directory, maps["icp_pcd"])
    visualization_map = _resolve_map_file(
        map_directory, maps["visualization_pcd"]
    )
    rviz_config = _resolve_path(
        startup["rviz_config"], config_path, package_share
    )

    base_to_body_xyz = _require_list(extrinsics, "base_to_body_xyz", 3)
    base_to_body_rpy = _require_list(extrinsics, "base_to_body_rpy", 3)
    base_to_livox_xyz = _require_list(extrinsics, "base_to_livox_xyz", 3)
    base_to_livox_rpy = _require_list(extrinsics, "base_to_livox_rpy", 3)

    internal = _require_mapping(topics, "fusion")
    localization_odom_topic = (
        topics["fast_lio_odom"]
        if fusion_mode == "none"
        else internal["fused_body_odom"]
    )

    actions = [
        LogInfo(msg=f"FastAnchor unified config: {config_path}"),
        LogInfo(msg=f"FastAnchor map directory: {map_directory}"),
        LogInfo(
            msg=(
                "Startup: livox_driver=%s fast_lio2=%s fusion=%s rviz=%s"
                % (start_livox, start_fast_lio2, fusion_mode, start_rviz)
            )
        ),
    ]
    if not icp_map.is_file():
        actions.append(LogInfo(msg=f"[WARN] ICP map does not exist: {icp_map}"))
    if not visualization_map.is_file():
        actions.append(
            LogInfo(
                msg=(
                    "[WARN] Visualization map does not exist; localization will "
                    f"fall back to the ICP map: {visualization_map}"
                )
            )
        )

    if start_livox:
        livox_config_path = _write_livox_network_config(livox)
        actions.extend([
            RegisterEventHandler(
                OnShutdown(
                    on_shutdown=[OpaqueFunction(function=_cleanup_temporary_files)]
                )
            ),
            Node(
                package="livox_ros_driver2",
                executable="livox_ros_driver2_node",
                name="livox_lidar_publisher",
                output="screen",
                parameters=[
                    str(config_path),
                    {
                        "use_sim_time": use_sim_time,
                        "frame_id": frames["lidar"],
                        "user_config_path": livox_config_path,
                    },
                ],
            ),
        ])

    if start_fast_lio2:
        actions.append(
            Node(
                package="fast_lio",
                executable="fastlio_mapping",
                name="laser_mapping",
                output="screen",
                parameters=[
                    str(config_path),
                    {
                        "use_sim_time": use_sim_time,
                        "map_file_path": str(icp_map),
                        "common.lid_topic": topics["lidar"],
                        "common.imu_topic": topics["imu"],
                    },
                ],
            )
        )

    if fusion_mode != "none":
        auxiliary_topic = (
            topics["leg_odom"]
            if fusion_mode == "leg"
            else topics["wheel_odom"]
        )
        odom1_config = fusion[
            "leg_odom_config" if fusion_mode == "leg" else "wheel_odom_config"
        ]
        if not isinstance(odom1_config, list) or len(odom1_config) != 15:
            raise RuntimeError(
                f"fusion.{fusion_mode}_odom_config must contain 15 booleans"
            )

        if fusion_mode == "leg" and _as_bool(
            fusion["enable_unitree_adapter"], "fusion.enable_unitree_adapter"
        ):
            actions.append(
                Node(
                    package="fast_anchor_fusion",
                    executable="unitree_sportmode_to_odom.py",
                    name="unitree_sportmode_to_odom",
                    output="screen",
                    parameters=[
                        str(config_path),
                        {
                            "use_sim_time": use_sim_time,
                            "input_topic": topics["unitree_sportmode"],
                            "output_topic": topics["leg_odom"],
                            "odom_frame": frames["unitree_odom"],
                            "base_frame": frames["base"],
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
                    str(config_path),
                    {
                        "use_sim_time": use_sim_time,
                        "frames.body": frames["body"],
                        "frames.base": frames["base"],
                        "topics.raw_fast_lio_odom": topics["fast_lio_odom"],
                        "topics.fast_lio_base_odom": internal["fast_lio_base_odom"],
                        "topics.filtered_base_odom": internal["filtered_base_odom"],
                        "topics.fused_body_odom": internal["fused_body_odom"],
                        "base_to_body_xyz": base_to_body_xyz,
                        "base_to_body_rpy": base_to_body_rpy,
                    },
                ],
            ),
            Node(
                package="robot_localization",
                executable="ekf_node",
                name="fast_anchor_ekf",
                output="screen",
                parameters=[
                    str(config_path),
                    {
                        "use_sim_time": use_sim_time,
                        "map_frame": frames["map"],
                        "odom_frame": frames["odom"],
                        "world_frame": frames["odom"],
                        "base_link_frame": frames["base"],
                        "odom0": internal["fast_lio_base_odom"],
                        "odom1": auxiliary_topic,
                        "odom1_config": odom1_config,
                    },
                ],
                remappings=[
                    ("odometry/filtered", internal["filtered_base_odom"]),
                ],
            ),
        ])

    localization_overrides = {
        "use_sim_time": use_sim_time,
        "map_pcd_path": str(icp_map),
        "visualization_map_pcd_path": str(visualization_map),
        "icp_map_pcd_path": str(icp_map),
        "odom_topic": localization_odom_topic,
        "scan_topic": topics["fast_lio_cloud"],
        "initialpose_topic": topics["initial_pose"],
        "frames.map_frame": frames["map"],
        "frames.odom_frame": frames["odom"],
        "frames.base_frame": frames["base"],
        "frames.lidar_frame": frames["lidar"],
        "topics.fast_lio_odom": localization_odom_topic,
        "topics.fast_lio_cloud": topics["fast_lio_cloud"],
        "topics.initial_pose": topics["initial_pose"],
        "topics.output_pose": topics["output_pose"],
        "topics.output_odom": topics["output_odom"],
        "topics.output_path": topics["output_path"],
        "topics.output_status": topics["output_status"],
        "topics.icp_result": topics["icp_result"],
        "topics.aligned_cloud": topics["aligned_cloud"],
        "topics.local_map": topics["local_map"],
        "topics.global_map": topics["global_map"],
        "map.pcd_path": str(icp_map),
        "map.visualization_pcd_path": str(visualization_map),
        "map.icp_pcd_path": str(icp_map),
        "map.frame_id": frames["map"],
        "base_to_body_xyz": base_to_body_xyz,
        "base_to_body_rpy": base_to_body_rpy,
    }
    actions.append(
        Node(
            package="fast_anchor_localization",
            executable="fast_anchor_localization_node",
            name="fast_anchor_localization_node",
            output="screen",
            parameters=[str(config_path), localization_overrides],
        )
    )

    if start_static_tf:
        actions.append(
            Node(
                package="tf2_ros",
                executable="static_transform_publisher",
                name="base_link_to_livox_frame",
                arguments=[
                    "--x", str(base_to_livox_xyz[0]),
                    "--y", str(base_to_livox_xyz[1]),
                    "--z", str(base_to_livox_xyz[2]),
                    "--roll", str(base_to_livox_rpy[0]),
                    "--pitch", str(base_to_livox_rpy[1]),
                    "--yaw", str(base_to_livox_rpy[2]),
                    "--frame-id", frames["base"],
                    "--child-frame-id", frames["lidar"],
                ],
            )
        )

    if start_rviz:
        actions.append(
            Node(
                package="rviz2",
                executable="rviz2",
                name="rviz2",
                output="screen",
                arguments=["-d", str(rviz_config)],
                parameters=[{"use_sim_time": use_sim_time}],
            )
        )

    return actions


def generate_launch_description():
    package_share = get_package_share_directory("fast_anchor_bringup")
    default_config = str(Path(package_share) / "config" / "fast_anchor.yaml")
    return LaunchDescription([
        DeclareLaunchArgument(
            "config_file",
            default_value=default_config,
            description="Single YAML file containing all FastAnchor parameters",
        ),
        OpaqueFunction(function=_launch_setup),
    ])

./src/
├── FAST_LIO
│   ├── CMakeLists.txt
│   ├── config
│   │   ├── mid360_localization.yaml
│   │   └── mid360.yaml
│   ├── doc
│   │   ├── avia_scan2.png
│   │   ├── avia_scan.png
│   │   ├── overview_fastlio2.svg
│   │   ├── real_exp_2.png
│   │   ├── real_experiment2.gif
│   │   ├── results
│   │   │   ├── HKU_HW.png
│   │   │   ├── HKU_LG_Indoor.png
│   │   │   ├── HKU_MB_001.png
│   │   │   ├── HKU_MB_002.png
│   │   │   ├── HKU_MB_map.png
│   │   │   ├── indoor_loam_imu.png
│   │   │   ├── indoor_loam.png
│   │   │   ├── indoor_our.png
│   │   │   ├── long_corrid.png
│   │   │   ├── Screenshot from 2020-10-15 20-33-35.png
│   │   │   ├── Screenshot from 2020-10-15 20-35-46.png
│   │   │   ├── Screenshot from 2020-10-15 20-37-48.png
│   │   │   ├── uav2_path.png
│   │   │   ├── uav2_test_map.png
│   │   │   ├── uav_lg_0.png
│   │   │   ├── uav_lg_2.png
│   │   │   └── uav_lg.png
│   │   ├── uav01.jpg
│   │   ├── uav_system.png
│   │   └── ulhkwh_fastlio.gif
│   ├── include
│   │   ├── common_lib.h
│   │   ├── Exp_mat.h
│   │   ├── ikd-Tree
│   │   │   ├── ikd_Tree.cpp
│   │   │   ├── ikd_Tree.h
│   │   │   └── README.md
│   │   ├── IKFoM_toolkit
│   │   │   ├── esekfom
│   │   │   │   ├── esekfom.hpp
│   │   │   │   └── util.hpp
│   │   │   └── mtk
│   │   │       ├── build_manifold.hpp
│   │   │       ├── src
│   │   │       │   ├── mtkmath.hpp
│   │   │       │   ├── SubManifold.hpp
│   │   │       │   └── vectview.hpp
│   │   │       ├── startIdx.hpp
│   │   │       └── types
│   │   │           ├── S2.hpp
│   │   │           ├── SOn.hpp
│   │   │           ├── vect.hpp
│   │   │           └── wrapped_cv_mat.hpp
│   │   ├── matplotlibcpp.h
│   │   ├── so3_math.h
│   │   └── use-ikfom.hpp
│   ├── launch
│   │   └── mapping.launch.py
│   ├── LICENSE
│   ├── Log
│   │   ├── dbg.txt
│   │   ├── fast_lio_time_log_analysis.m
│   │   ├── guide.md
│   │   ├── imu.txt
│   │   ├── mat_out.txt
│   │   ├── mat_pre.txt
│   │   ├── plot.py
│   │   └── pos_log.txt
│   ├── msg
│   │   └── Pose6D.msg
│   ├── package.xml
│   ├── PCD
│   │   └── 1
│   ├── README.md
│   ├── rviz
│   │   └── fastlio.rviz
│   ├── rviz_cfg
│   │   └── loam_livox.rviz
│   └── src
│       ├── IMU_Processing.hpp
│       ├── laserMapping.cpp
│       ├── preprocess.cpp
│       └── preprocess.h
├── livox_ros_driver2
│   ├── 3rdparty
│   │   └── rapidjson
│   │       ├── allocators.h
│   │       ├── cursorstreamwrapper.h
│   │       ├── document.h
│   │       ├── encodedstream.h
│   │       ├── encodings.h
│   │       ├── error
│   │       │   ├── en.h
│   │       │   └── error.h
│   │       ├── filereadstream.h
│   │       ├── filewritestream.h
│   │       ├── fwd.h
│   │       ├── internal
│   │       │   ├── biginteger.h
│   │       │   ├── clzll.h
│   │       │   ├── diyfp.h
│   │       │   ├── dtoa.h
│   │       │   ├── ieee754.h
│   │       │   ├── itoa.h
│   │       │   ├── meta.h
│   │       │   ├── pow10.h
│   │       │   ├── regex.h
│   │       │   ├── stack.h
│   │       │   ├── strfunc.h
│   │       │   ├── strtod.h
│   │       │   └── swap.h
│   │       ├── istreamwrapper.h
│   │       ├── license.txt
│   │       ├── memorybuffer.h
│   │       ├── memorystream.h
│   │       ├── msinttypes
│   │       │   ├── inttypes.h
│   │       │   └── stdint.h
│   │       ├── ostreamwrapper.h
│   │       ├── pointer.h
│   │       ├── prettywriter.h
│   │       ├── rapidjson.h
│   │       ├── reader.h
│   │       ├── schema.h
│   │       ├── stream.h
│   │       ├── stringbuffer.h
│   │       └── writer.h
│   ├── build.sh
│   ├── CHANGELOG.md
│   ├── cmake
│   │   └── version.cmake
│   ├── CMakeLists.txt
│   ├── config
│   │   ├── display_point_cloud_ROS1.rviz
│   │   ├── display_point_cloud_ROS2.rviz
│   │   ├── HAP_config.json
│   │   ├── MID360_config.json
│   │   ├── MID360s_config.json
│   │   └── mixed_HAP_MID360_config.json
│   ├── launch_ROS1
│   │   ├── msg_HAP.launch
│   │   ├── msg_MID360.launch
│   │   ├── msg_MID360s.launch
│   │   ├── msg_mixed.launch
│   │   ├── rviz_HAP.launch
│   │   ├── rviz_MID360.launch
│   │   ├── rviz_MID360s.launch
│   │   └── rviz_mixed.launch
│   ├── launch_ROS2
│   │   ├── msg_HAP_launch.py
│   │   ├── msg_MID360_launch.py
│   │   ├── msg_MID360s_launch.py
│   │   ├── rviz_HAP_launch.py
│   │   ├── rviz_MID360_launch.py
│   │   ├── rviz_MID360s_launch.py
│   │   └── rviz_mixed.py
│   ├── LICENSE.txt
│   ├── msg
│   │   ├── CustomMsg.msg
│   │   └── CustomPoint.msg
│   ├── package_ROS1.xml
│   ├── package_ROS2.xml
│   ├── package.xml
│   ├── README.md
│   └── src
│       ├── call_back
│       │   ├── lidar_common_callback.cpp
│       │   ├── lidar_common_callback.h
│       │   ├── livox_lidar_callback.cpp
│       │   └── livox_lidar_callback.h
│       ├── comm
│       │   ├── cache_index.cpp
│       │   ├── cache_index.h
│       │   ├── comm.cpp
│       │   ├── comm.h
│       │   ├── ldq.cpp
│       │   ├── ldq.h
│       │   ├── lidar_imu_data_queue.cpp
│       │   ├── lidar_imu_data_queue.h
│       │   ├── pub_handler.cpp
│       │   ├── pub_handler.h
│       │   ├── semaphore.cpp
│       │   └── semaphore.h
│       ├── driver_node.cpp
│       ├── driver_node.h
│       ├── include
│       │   ├── livox_ros_driver2.h
│       │   ├── ros1_headers.h
│       │   ├── ros2_headers.h
│       │   └── ros_headers.h
│       ├── lddc.cpp
│       ├── lddc.h
│       ├── lds.cpp
│       ├── lds.h
│       ├── lds_lidar.cpp
│       ├── lds_lidar.h
│       ├── livox_ros_driver2.cpp
│       └── parse_cfg_file
│           ├── parse_cfg_file.cpp
│           ├── parse_cfg_file.h
│           ├── parse_livox_lidar_cfg.cpp
│           └── parse_livox_lidar_cfg.h
└── localization
    ├── CMakeLists.txt
    ├── config
    │   └── fastlio_mid360_icp_localization.yaml
    ├── launch
    │   └── fastlio_icp_localization.launch
    ├── package.xml
    ├── README.md
    ├── rviz
    │   └── icp_localization.rviz
    └── src
        └── icp_localization_node.cpp
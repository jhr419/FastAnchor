cmake_minimum_required(VERSION 3.8)
project(fast_anchor_bringup)

find_package(ament_cmake REQUIRED)

install(DIRECTORY
  launch
  config
  rviz
  DESTINATION share/${PROJECT_NAME}
)

# Keep the default map lookup stable after installation. The source workspace
# maps directory remains the canonical place for user-provided PCD files.
install(DIRECTORY
  ${CMAKE_CURRENT_SOURCE_DIR}/../../maps
  DESTINATION share/${PROJECT_NAME}
)

ament_package()

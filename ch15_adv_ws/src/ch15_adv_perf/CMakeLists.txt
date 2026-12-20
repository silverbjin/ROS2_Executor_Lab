cmake_minimum_required(VERSION 3.8)
project(ch15_adv_perf)
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rclcpp_components REQUIRED)
find_package(std_msgs REQUIRED)
add_library(perf_components SHARED src/perf_components.cpp)
target_include_directories(perf_components PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>)
ament_target_dependencies(perf_components rclcpp rclcpp_components std_msgs)
rclcpp_components_register_node(perf_components
  PLUGIN "ch15_adv_perf::PerfPub" EXECUTABLE perf_pub_node)
rclcpp_components_register_node(perf_components
  PLUGIN "ch15_adv_perf::PerfSub" EXECUTABLE perf_sub_node)
install(TARGETS perf_components
  ARCHIVE DESTINATION lib LIBRARY DESTINATION lib RUNTIME DESTINATION bin)
install(DIRECTORY include/ DESTINATION include)
install(DIRECTORY launch DESTINATION share/${PROJECT_NAME})
ament_export_include_directories(include)
ament_export_libraries(perf_components)
ament_package()

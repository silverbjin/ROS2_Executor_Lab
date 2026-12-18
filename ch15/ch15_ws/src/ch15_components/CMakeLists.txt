cmake_minimum_required(VERSION 3.8)
project(ch15_components)
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rclcpp_components REQUIRED)
find_package(std_msgs REQUIRED)
add_library(talker_component SHARED src/talker_component.cpp)
target_include_directories(talker_component PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>)
ament_target_dependencies(talker_component rclcpp rclcpp_components std_msgs)
rclcpp_components_register_node(talker_component
  PLUGIN "ch15_components::TalkerComponent"
  EXECUTABLE talker_component_node)
rclcpp_components_register_node(talker_component
  PLUGIN "ch15_components::ListenerComponent"
  EXECUTABLE listener_component_node)
install(TARGETS talker_component
  ARCHIVE DESTINATION lib LIBRARY DESTINATION lib RUNTIME DESTINATION bin)
install(DIRECTORY include/ DESTINATION include)
ament_export_include_directories(include)
ament_export_libraries(talker_component)
ament_package()

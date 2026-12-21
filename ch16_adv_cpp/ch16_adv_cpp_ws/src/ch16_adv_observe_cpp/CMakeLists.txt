# CH16 심화 C++판 — ch16_adv_observe_cpp (Python 원본 ch16_adv_observe)
cmake_minimum_required(VERSION 3.8)
project(ch16_adv_observe_cpp)
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 17)
endif()
if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(visualization_msgs REQUIRED)
find_package(diagnostic_msgs REQUIRED)

add_library(ch16_adv_observe_rules src/rules.cpp src/exercise.cpp)
target_include_directories(ch16_adv_observe_rules PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>)

foreach(node signal_source marker_array_pub noisy_node)
  add_executable(${node} src/${node}.cpp)
  ament_target_dependencies(${node} rclcpp std_msgs visualization_msgs
    diagnostic_msgs)
  install(TARGETS ${node} DESTINATION lib/${PROJECT_NAME})
endforeach()
install(TARGETS ch16_adv_observe_rules
  ARCHIVE DESTINATION lib LIBRARY DESTINATION lib RUNTIME DESTINATION bin)
install(DIRECTORY include/ DESTINATION include)

if(BUILD_TESTING)
  find_package(ament_cmake_gtest REQUIRED)
  ament_add_gtest(test_rules test/test_rules.cpp)
  target_link_libraries(test_rules ch16_adv_observe_rules)
  ament_add_gtest(test_exercise test/test_exercise.cpp)
  target_link_libraries(test_exercise ch16_adv_observe_rules)
endif()
ament_package()

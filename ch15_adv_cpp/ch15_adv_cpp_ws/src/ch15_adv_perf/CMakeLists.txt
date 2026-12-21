cmake_minimum_required(VERSION 3.8)
# project(): Python판 setup(name=...)에 대응. 이후 ${PROJECT_NAME}으로 참조한다.
project(ch15_adv_perf)
# Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_perf/CMakeLists.txt
# 이 패키지는 원래도 C++였다. 주석만 보강했다.

# C++17 표준 고정. Python 인터프리터 버전(3.12)을 고정하는 것과 같은 역할이다.
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 17)
endif()
if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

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

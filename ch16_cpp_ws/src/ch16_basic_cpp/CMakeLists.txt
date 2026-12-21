# CH16 본편 C++판 — ch16_basic_cpp 빌드 설정
# Python 원본 패키지: ch16_basic (ament_python, setup.py)
# [비교] ament_python은 setup.py에 진입점을 적지만, ament_cmake는
# CMakeLists.txt에 라이브러리·실행 파일·링크를 직접 선언한다.
cmake_minimum_required(VERSION 3.8)
project(ch16_basic_cpp)

# C++17 표준 사용. Python 3.12에 대응하는 언어 버전 지정이다.
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 17)
endif()
if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(visualization_msgs REQUIRED)

# rules·exercise는 ROS 독립 라이브러리로 분리해 gtest가 링크한다.
# Python판 rules.py를 따로 import해 테스트한 것과 같은 구조다.
add_library(ch16_basic_rules src/rules.cpp src/student_exercise.cpp)
target_include_directories(ch16_basic_rules PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>)

# 노드 실행 파일 4종. 이름은 Python판 진입점과 동일하게 유지한다.
foreach(node signal_publisher listener marker_publisher fault_node)
  add_executable(${node} src/${node}.cpp)
  ament_target_dependencies(${node} rclcpp std_msgs geometry_msgs
    visualization_msgs)
  install(TARGETS ${node} DESTINATION lib/${PROJECT_NAME})
endforeach()

install(TARGETS ch16_basic_rules
  ARCHIVE DESTINATION lib LIBRARY DESTINATION lib RUNTIME DESTINATION bin)
install(DIRECTORY include/ DESTINATION include)
install(DIRECTORY launch config DESTINATION share/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_cmake_gtest REQUIRED)
  ament_add_gtest(test_rules test/test_rules.cpp)
  target_link_libraries(test_rules ch16_basic_rules)
  ament_add_gtest(test_exercise test/test_exercise.cpp)
  target_link_libraries(test_exercise ch16_basic_rules)
endif()

ament_package()

# Python 원본 대응: setup.py + setup.cfg (entry_points) 가 하던 일을
# CMakeLists.txt가 한다. Python은 인터프리터가 소스를 바로 읽지만,
# C++은 컴파일 단계가 있어 "무엇을 어떻게 빌드할지"를 선언해야 한다.
cmake_minimum_required(VERSION 3.8)
project(ch13_watchdog)

# C++17 표준 사용 선언. Python 버전 지정(3.12)과 비슷한 역할이다.
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find_package는 Python의 import 가능 여부 확인 + 경로 등록에 해당한다.
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
set(dependencies rclcpp std_msgs)

# rules.hpp는 컴파일할 .cpp가 없는 헤더 전용 라이브러리다.
add_library(ch13_watchdog_rules INTERFACE)
target_include_directories(ch13_watchdog_rules INTERFACE
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>)

add_executable(heartbeat_pub src/heartbeat_pub.cpp)
target_link_libraries(heartbeat_pub ch13_watchdog_rules)
ament_target_dependencies(heartbeat_pub ${dependencies})

add_executable(watchdog_sub src/watchdog_sub.cpp)
target_link_libraries(watchdog_sub ch13_watchdog_rules)
ament_target_dependencies(watchdog_sub ${dependencies})

# qos_design은 Python판처럼 ROS 통신을 하지 않으므로 rclcpp/std_msgs
# 의존성을 링크하지 않는다. rules 헤더만으로 빌드된다.
add_executable(qos_design src/qos_design.cpp)
target_link_libraries(qos_design ch13_watchdog_rules)

# 실행 파일을 lib/<패키지>/ 아래에 설치한다. ros2 run이 여기서 찾는다.
install(TARGETS heartbeat_pub watchdog_sub qos_design
  DESTINATION lib/${PROJECT_NAME})
install(DIRECTORY include/ DESTINATION include)

if(BUILD_TESTING)
  find_package(ament_cmake_gtest REQUIRED)
  # gtest는 Python unittest에 해당하는 C++ 단위 테스트 프레임워크다.
  ament_add_gtest(test_rules test/test_rules.cpp)
  target_link_libraries(test_rules ch13_watchdog_rules)
endif()

ament_package()

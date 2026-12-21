# Python 원본 대응: setup.py + setup.cfg (entry_points) 가 하던 일을
# CMakeLists.txt가 한다. Python은 인터프리터가 소스를 바로 읽지만,
# C++은 컴파일 단계가 있어 "무엇을 어떻게 빌드할지"를 선언해야 한다.
cmake_minimum_required(VERSION 3.8)
project(ch14_adv_fleet)

# C++17 표준 사용 선언. Python 버전 지정(3.12)과 비슷한 역할이다.
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# find_package는 Python의 import 가능 여부 확인 + 경로 등록에 해당한다.
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)\nfind_package(geometry_msgs REQUIRED)\nfind_package(tf2_ros REQUIRED)\n
set(dependencies rclcpp geometry_msgs tf2_ros)

# 헤더(include/) 경로 등록. Python 패키지 디렉터리 구조가 하던 일이다.
include_directories(include)

add_executable(fleet_broadcaster src/fleet_broadcaster.cpp)
ament_target_dependencies(fleet_broadcaster ${dependencies})

add_executable(rotating_broadcaster src/rotating_broadcaster.cpp)
ament_target_dependencies(rotating_broadcaster ${dependencies})

add_executable(stamp_compare src/stamp_compare.cpp)
ament_target_dependencies(stamp_compare ${dependencies})

add_executable(student_exercise src/student_exercise.cpp)
ament_target_dependencies(student_exercise ${dependencies})

# 실행 파일을 lib/<패키지>/ 아래에 설치한다. ros2 run이 여기서 찾는다.
install(TARGETS fleet_broadcaster rotating_broadcaster stamp_compare student_exercise
  DESTINATION lib/${PROJECT_NAME})
install(DIRECTORY launch DESTINATION share/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_cmake_gtest REQUIRED)
  # gtest는 Python unittest에 해당하는 C++ 단위 테스트 프레임워크다.
  ament_add_gtest(test_rules test/test_rules.cpp)
  target_include_directories(test_rules PRIVATE include)
  target_compile_definitions(test_rules PRIVATE
    URDF_DIR="${CMAKE_CURRENT_SOURCE_DIR}/urdf")
endif()

ament_package()

# Python 원본 대응: setup.py + setup.cfg (entry_points) 가 하던 일을
# CMakeLists.txt가 한다. Python은 인터프리터가 소스를 바로 읽지만,
# C++은 컴파일 단계가 있어 "무엇을 어떻게 빌드할지"를 선언해야 한다.
cmake_minimum_required(VERSION 3.8)
project(ch13_adv_profile)

# C++17 표준 사용 선언. Python 버전 지정(3.12)과 비슷한 역할이다.
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# find_package는 Python의 import 가능 여부 확인 + 경로 등록에 해당한다.
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
set(dependencies rclcpp std_msgs)

# 헤더(include/) 경로 등록. Python 패키지 디렉터리 구조가 하던 일이다.
include_directories(include)

add_executable(stream_pub src/stream_pub.cpp)
ament_target_dependencies(stream_pub ${dependencies})

add_executable(stream_sub src/stream_sub.cpp)
ament_target_dependencies(stream_sub ${dependencies})

add_executable(profile_check src/profile_check.cpp)
ament_target_dependencies(profile_check ${dependencies})

add_executable(student_exercise src/student_exercise.cpp)
ament_target_dependencies(student_exercise ${dependencies})

# 실행 파일을 lib/<패키지>/ 아래에 설치한다. ros2 run이 여기서 찾는다.
install(TARGETS stream_pub stream_sub profile_check student_exercise
  DESTINATION lib/${PROJECT_NAME})
# 헤더를 설치하고 내보낸다. ch13_adv_network·ch13_adv_ops가
# Python판처럼 이 패키지의 rules/common 헤더를 가져다 쓴다.
install(DIRECTORY include/ DESTINATION include)
ament_export_include_directories(include)
ament_export_dependencies(rclcpp std_msgs)

if(BUILD_TESTING)
  find_package(ament_cmake_gtest REQUIRED)
  # gtest는 Python unittest에 해당하는 C++ 단위 테스트 프레임워크다.
  ament_add_gtest(test_rules test/test_rules.cpp)
  target_include_directories(test_rules PRIVATE include)
endif()

ament_package()

# Python 원본 대응: setup.py + setup.cfg (entry_points) 가 하던 일을
# CMakeLists.txt가 한다. Python은 인터프리터가 소스를 바로 읽지만,
# C++은 컴파일 단계가 있어 "무엇을 어떻게 빌드할지"를 선언해야 한다.
cmake_minimum_required(VERSION 3.8)
project(ch13_adv_network)

# C++17 표준 사용 선언. Python 버전 지정(3.12)과 비슷한 역할이다.
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# find_package는 Python의 import 가능 여부 확인 + 경로 등록에 해당한다.
# ch13_adv_profile 의존은 Python판 exec_depend와 같은 관계다
# (parse_payload와 공용 인자 파싱 헤더를 가져다 쓴다).
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(ament_index_cpp REQUIRED)
find_package(rmw REQUIRED)
find_package(ch13_adv_profile REQUIRED)
set(dependencies rclcpp std_msgs ament_index_cpp rmw ch13_adv_profile)

# 헤더(include/) 경로 등록. Python 패키지 디렉터리 구조가 하던 일이다.
include_directories(include)

add_executable(loss_proxy src/loss_proxy.cpp)
ament_target_dependencies(loss_proxy ${dependencies})

add_executable(rmw_probe src/rmw_probe.cpp)
ament_target_dependencies(rmw_probe ${dependencies})

add_executable(rmw_check src/rmw_check.cpp)
ament_target_dependencies(rmw_check ${dependencies})

add_executable(student_exercise src/student_exercise.cpp)
ament_target_dependencies(student_exercise ${dependencies})

# 실행 파일을 lib/<패키지>/ 아래에 설치한다. ros2 run이 여기서 찾는다.
install(TARGETS loss_proxy rmw_probe rmw_check student_exercise
  DESTINATION lib/${PROJECT_NAME})
# 벤더 설정 XML을 share/<패키지>/config에 설치한다.
# Python판 setup.py data_files와 같은 위치다.
install(DIRECTORY config DESTINATION share/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_cmake_gtest REQUIRED)
  # gtest는 Python unittest에 해당하는 C++ 단위 테스트 프레임워크다.
  ament_add_gtest(test_rules test/test_rules.cpp)
  target_include_directories(test_rules PRIVATE include)
  target_compile_definitions(test_rules PRIVATE
    CONFIG_DIR="${CMAKE_CURRENT_SOURCE_DIR}/config")
endif()

ament_package()

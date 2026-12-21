cmake_minimum_required(VERSION 3.8)
# Python 원본: docs/ch15/P04/R01/ch15_ws/src/ch15_interfaces/CMakeLists.txt
# 인터페이스 패키지는 원래도 C++(ament_cmake)였다. 주석만 보강했다.
project(ch15_interfaces)
find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
# rosidl_generate_interfaces: .msg 파일에서 C++/Python 메시지 클래스를
# 코드 생성한다. Python의 from ch15_interfaces.msg import ... 와
# C++의 #include "ch15_interfaces/msg/sensor_reading.hpp" 가 같은 정의를 본다.
rosidl_generate_interfaces(${PROJECT_NAME} "msg/SensorReading.msg")
ament_export_dependencies(rosidl_default_runtime)
ament_package()

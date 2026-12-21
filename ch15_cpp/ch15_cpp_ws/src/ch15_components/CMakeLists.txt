cmake_minimum_required(VERSION 3.8)
# project(): Python판 setup(name=...)에 대응. 이후 ${PROJECT_NAME}으로 참조한다.
project(ch15_components)
# Python 원본: docs/ch15/P04/R01/ch15_ws/src/ch15_components/CMakeLists.txt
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
# add_library SHARED: 컴포넌트는 컨테이너 프로세스가 런타임에 불러오는
# 공유 라이브러리(.so)로 만든다. Python 모듈을 import하는 것과 비슷하지만
# 기계어 라이브러리를 dlopen으로 적재한다는 점이 다르다.
add_library(talker_component SHARED src/talker_component.cpp)
target_include_directories(talker_component PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>)
ament_target_dependencies(talker_component rclcpp rclcpp_components std_msgs)
# rclcpp_components_register_node: 컴포넌트 클래스 등록 + 단독 실행 파일 생성.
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

cmake_minimum_required(VERSION 3.8)
# project(): Python판 setup(name=...)에 대응. 이후 ${PROJECT_NAME}으로 참조한다.
project(ch15_adv_lifecycle_cpp)

# C++17 표준 고정. Python 인터프리터 버전(3.12)을 고정하는 것과 같은 역할이다.
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 17)
endif()
if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rclcpp_lifecycle REQUIRED)
find_package(std_msgs REQUIRED)
find_package(lifecycle_msgs REQUIRED)

# add_library: rules.py 모듈을 정적 라이브러리로 컴파일한다.
# Python은 import로 소스를 바로 읽지만, C++은 먼저 기계어(.a)로 번역해야 한다.
add_library(${PROJECT_NAME}_rules src/rules.cpp)
target_include_directories(${PROJECT_NAME}_rules PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>)

# add_executable: setup.py의 console_scripts 진입점 하나에 대응한다.
add_executable(managed_node src/managed_node.cpp)
target_link_libraries(managed_node ${PROJECT_NAME}_rules)
ament_target_dependencies(managed_node rclcpp rclcpp_lifecycle std_msgs lifecycle_msgs)

# add_executable: setup.py의 console_scripts 진입점 하나에 대응한다.
add_executable(lifecycle_manager src/manager.cpp)
target_link_libraries(lifecycle_manager ${PROJECT_NAME}_rules)
ament_target_dependencies(lifecycle_manager rclcpp lifecycle_msgs)

# add_executable: setup.py의 console_scripts 진입점 하나에 대응한다.
add_executable(student_exercise src/student_exercise.cpp)
target_link_libraries(student_exercise ${PROJECT_NAME}_rules)
ament_target_dependencies(student_exercise )

install(TARGETS ${PROJECT_NAME}_rules managed_node lifecycle_manager student_exercise
  ARCHIVE DESTINATION lib LIBRARY DESTINATION lib
  RUNTIME DESTINATION lib/${PROJECT_NAME})
install(DIRECTORY include/ DESTINATION include)
install(DIRECTORY launch config DESTINATION share/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_cmake_gtest REQUIRED)
  # ament_add_gtest: Python unittest discover에 대응하는 gtest 등록이다.
  ament_add_gtest(test_rules test/test_rules.cpp)
  target_link_libraries(test_rules ${PROJECT_NAME}_rules)
endif()
ament_export_include_directories(include)
ament_package()

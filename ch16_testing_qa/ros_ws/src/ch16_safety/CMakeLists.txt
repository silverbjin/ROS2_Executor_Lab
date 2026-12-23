cmake_minimum_required(VERSION 3.20)
project(ch16_safety)
find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)

ament_python_install_package(${PROJECT_NAME})
install(PROGRAMS scripts/safety_node DESTINATION lib/${PROJECT_NAME})

if(BUILD_TESTING)
    find_package(launch_testing_ament_cmake REQUIRED)
    add_launch_test(test/test_safety_launch.py TIMEOUT 45)
endif()
ament_package()

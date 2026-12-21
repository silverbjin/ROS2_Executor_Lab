// Python 원본 대응: ch14_adv_ws/src/ch14_adv_robot/ch14_adv_robot/joint_state_pub.py
// 팬틸트 조인트 상태를 발행한다. robot_state_publisher가 이를 받아
// pan_link/tilt_link 동적 변환을 /tf로 방송한다 (LAB-A2).
#include <chrono>
#include <cmath>
#include <iostream>
#include <memory>
#include <string>
#include <vector>

#include "ch14_adv_robot/common.hpp"
#include "rclcpp/rclcpp.hpp"
#include "sensor_msgs/msg/joint_state.hpp"

namespace {

class JointStatePub : public rclcpp::Node
{
public:
  JointStatePub(double pan_deg, double tilt_deg, double rate_hz)
  : Node("joint_state_pub"),
    pan_rad_(pan_deg * M_PI / 180.0),
    tilt_rad_(tilt_deg * M_PI / 180.0)
  {
    // [문법] 템플릿 create_publisher<메시지타입>: Python은 타입을
    // 인자로 넘기지만(create_publisher(JointState, ...)), C++은
    // 꺾쇠괄호 안에 타입을 적는 템플릿 문법을 쓴다.
    pub_ = create_publisher<sensor_msgs::msg::JointState>("joint_states", 10);
    timer_ = create_wall_timer(
      std::chrono::duration<double>(1.0 / rate_hz),
      [this]() { on_timer(); });
  }

private:
  void on_timer()
  {
    sensor_msgs::msg::JointState msg;
    msg.header.stamp = get_clock()->now();
    msg.name = {"pan_joint", "tilt_joint"};   // vector 초기화 리스트
    msg.position = {pan_rad_, tilt_rad_};
    pub_->publish(msg);
  }

  double pan_rad_;
  double tilt_rad_;
  rclcpp::Publisher<sensor_msgs::msg::JointState>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
};

}  // namespace

int main(int argc, char ** argv)
{
  auto args = ch14_adv_robot::parse_args(argc, argv);
  double pan_deg = ch14_adv_robot::get_double(args, "pan-deg", 30.0);
  double tilt_deg = ch14_adv_robot::get_double(args, "tilt-deg", 0.0);
  double rate_hz = ch14_adv_robot::get_double(args, "rate-hz", 10.0);
  rclcpp::init(argc, argv);
  auto node = std::make_shared<JointStatePub>(pan_deg, tilt_deg, rate_hz);
  std::cout << "Ready joint_state_pub pan_deg="
            << ch14_adv_robot::py_float(pan_deg)
            << " tilt_deg=" << ch14_adv_robot::py_float(tilt_deg)
            << std::endl;
  rclcpp::spin(node);
  std::cout << "DONE joint_state_pub" << std::endl;
  rclcpp::shutdown();
  return 0;
}

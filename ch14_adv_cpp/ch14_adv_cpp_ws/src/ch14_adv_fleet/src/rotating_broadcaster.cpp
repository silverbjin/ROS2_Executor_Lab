// Python 원본 대응: ch14_adv_ws/src/ch14_adv_fleet/ch14_adv_fleet/rotating_broadcaster.py
// LAB-A5/A6/A7 공용: 일정 속도로 회전하는 로봇 TF를 방송한다.
// --stamp-offset-sec 로 헤더 스탬프를 과거로 밀어 시계 오프셋을 주입한다.
#include <chrono>
#include <iostream>
#include <memory>
#include <vector>

#include "ch14_adv_fleet/common.hpp"
#include "ch14_adv_fleet/rules.hpp"
#include "rclcpp/rclcpp.hpp"
#include "tf2_ros/static_transform_broadcaster.h"
#include "tf2_ros/transform_broadcaster.h"

namespace {

class RotatingBroadcaster : public rclcpp::Node
{
public:
  RotatingBroadcaster(double omega, double rate_hz, double stamp_offset_sec)
  : Node("rotating_broadcaster"),
    omega_(omega),
    stamp_offset_(rclcpp::Duration::from_seconds(stamp_offset_sec)),
    started_(std::chrono::steady_clock::now())
  {
    auto now = get_clock()->now();
    static_br_ = std::make_unique<tf2_ros::StaticTransformBroadcaster>(this);
    std::vector<geometry_msgs::msg::TransformStamped> statics;
    statics.push_back(ch14_adv_fleet::make_transform(
      now, "map", "odom", 0.0, 0.0, 0.0, 0.0));
    statics.push_back(ch14_adv_fleet::make_transform(
      now, "base_link", "lidar_link", 0.3, 0.0, 0.2, 0.0));
    static_br_->sendTransform(statics);
    br_ = std::make_unique<tf2_ros::TransformBroadcaster>(this);
    timer_ = create_wall_timer(
      std::chrono::duration<double>(1.0 / rate_hz),
      [this]() { on_timer(); });
  }

private:
  void on_timer()
  {
    double elapsed = std::chrono::duration<double>(
      std::chrono::steady_clock::now() - started_).count();
    double yaw = omega_ * elapsed;
    // rclcpp::Time + rclcpp::Duration 연산은 Python Time + Duration과 같다.
    rclcpp::Time stamp = get_clock()->now() + stamp_offset_;
    br_->sendTransform(ch14_adv_fleet::make_transform(
      stamp, "odom", "base_link", 0.0, 0.0, 0.0, yaw));
  }

  double omega_;
  rclcpp::Duration stamp_offset_;
  std::chrono::steady_clock::time_point started_;
  std::unique_ptr<tf2_ros::StaticTransformBroadcaster> static_br_;
  std::unique_ptr<tf2_ros::TransformBroadcaster> br_;
  rclcpp::TimerBase::SharedPtr timer_;
};

}  // namespace

int main(int argc, char ** argv)
{
  auto args = ch14_adv_fleet::parse_args(argc, argv);
  double omega = ch14_adv_fleet::get_double(
    args, "omega", ch14_adv_fleet::kOmegaRadS);
  double rate_hz = ch14_adv_fleet::get_double(args, "rate-hz", 10.0);
  double offset = ch14_adv_fleet::get_double(args, "stamp-offset-sec", 0.0);
  rclcpp::init(argc, argv);
  auto node = std::make_shared<RotatingBroadcaster>(omega, rate_hz, offset);
  std::cout << "Ready rotating_broadcaster omega="
            << ch14_adv_fleet::py_float(omega)
            << " rate_hz=" << ch14_adv_fleet::py_float(rate_hz)
            << " stamp_offset_sec=" << ch14_adv_fleet::py_float(offset)
            << std::endl;
  rclcpp::spin(node);
  std::cout << "DONE rotating_broadcaster" << std::endl;
  rclcpp::shutdown();
  return 0;
}

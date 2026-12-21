// Python 원본 대응: ch14_adv_ws/src/ch14_adv_calib/ch14_adv_calib/extrinsic_broadcaster.py
// LAB-A3: lidar 외인 오차를 주입/보정하며 TF 체인을 방송한다.
//   정상 --yaw-error-rad 0 / 주입 0.03 / 보정 0.03 --correction-rad -0.03
#include <chrono>
#include <iostream>
#include <memory>
#include <vector>

#include "ch14_adv_calib/common.hpp"
#include "ch14_adv_calib/rules.hpp"
#include "rclcpp/rclcpp.hpp"
#include "tf2_ros/transform_broadcaster.h"

namespace {

class ExtrinsicBroadcaster : public rclcpp::Node
{
public:
  ExtrinsicBroadcaster(double yaw_error_rad, double correction_rad, double x_error_m)
  : Node("extrinsic_broadcaster"),
    lidar_yaw_(yaw_error_rad + correction_rad),
    lidar_x_(ch14_adv_calib::kLidarOffsetXM + x_error_m)
  {
    br_ = std::make_unique<tf2_ros::TransformBroadcaster>(this);
    timer_ = create_wall_timer(
      std::chrono::milliseconds(100), [this]() { on_timer(); });
  }

private:
  void on_timer()
  {
    auto stamp = get_clock()->now();
    std::vector<geometry_msgs::msg::TransformStamped> transforms;
    transforms.push_back(ch14_adv_calib::make_transform(
      stamp, "map", "odom", 0.0, 0.0, 0.0, 0.0));
    transforms.push_back(ch14_adv_calib::make_transform(
      stamp, "odom", "base_link", 0.0, 0.0, 0.0, 0.0));
    transforms.push_back(ch14_adv_calib::make_transform(
      stamp, "base_link", "lidar_link", lidar_x_, 0.0, 0.2, lidar_yaw_));
    br_->sendTransform(transforms);
  }

  double lidar_yaw_;
  double lidar_x_;
  std::unique_ptr<tf2_ros::TransformBroadcaster> br_;
  rclcpp::TimerBase::SharedPtr timer_;
};

}  // namespace

int main(int argc, char ** argv)
{
  auto args = ch14_adv_calib::parse_args(argc, argv);
  double yaw_error = ch14_adv_calib::get_double(args, "yaw-error-rad", 0.0);
  double correction = ch14_adv_calib::get_double(args, "correction-rad", 0.0);
  double x_error = ch14_adv_calib::get_double(args, "x-error-m", 0.0);
  rclcpp::init(argc, argv);
  auto node = std::make_shared<ExtrinsicBroadcaster>(
    yaw_error, correction, x_error);
  std::cout << "Ready extrinsic_broadcaster yaw_error_rad="
            << ch14_adv_calib::py_float(yaw_error)
            << " correction_rad=" << ch14_adv_calib::py_float(correction)
            << std::endl;
  rclcpp::spin(node);
  std::cout << "DONE extrinsic_broadcaster" << std::endl;
  rclcpp::shutdown();
  return 0;
}

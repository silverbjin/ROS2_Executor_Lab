// Python 원본 대응: ch14_adv_ws/src/ch14_adv_fleet/ch14_adv_fleet/stamp_compare.py
// LAB-A5: 측정 시점 조회와 현재(최신) 시점 조회의 yaw 차이를 잰다.
// 회전 속도 0.5 rad/s, 대기 0.4 s이면 차이 0.20 rad가 기대값이다.
#include <chrono>
#include <cmath>
#include <iostream>
#include <memory>
#include <thread>

#include "ch14_adv_fleet/common.hpp"
#include "ch14_adv_fleet/rules.hpp"
#include "rclcpp/rclcpp.hpp"
#include "tf2/exceptions.h"
#include "tf2_ros/buffer.h"
#include "tf2_ros/transform_listener.h"

namespace {

double yaw_of(const geometry_msgs::msg::TransformStamped & transform)
{
  const auto & q = transform.transform.rotation;
  return std::atan2(
    2.0 * (q.w * q.z + q.x * q.y),
    1.0 - 2.0 * (q.y * q.y + q.z * q.z));
}

class StampCompare : public rclcpp::Node
{
public:
  StampCompare()
  : Node("stamp_compare"), buffer_(get_clock())
  {
  }
  void init_listener()
  {
    listener_ = std::make_shared<tf2_ros::TransformListener>(
      buffer_, shared_from_this());
  }
  double lookup_yaw(const tf2::TimePoint & stamp)
  {
    auto transform = buffer_.lookupTransform(
      "map", "lidar_link", stamp, tf2::durationFromSec(2.0));
    return yaw_of(transform);
  }
  void spin_for(double seconds)
  {
    auto end = std::chrono::steady_clock::now() +
      std::chrono::duration<double>(seconds);
    while (std::chrono::steady_clock::now() < end) {
      rclcpp::spin_some(shared_from_this());
      std::this_thread::sleep_for(std::chrono::milliseconds(50));
    }
  }

private:
  tf2_ros::Buffer buffer_;
  std::shared_ptr<tf2_ros::TransformListener> listener_;
};

}  // namespace

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<StampCompare>();
  node->init_listener();
  try {
    auto deadline = std::chrono::steady_clock::now() +
      std::chrono::seconds(15);
    while (true) {
      try {
        node->lookup_yaw(tf2::TimePointZero);
        break;
      } catch (const tf2::TransformException &) {
        if (std::chrono::steady_clock::now() > deadline) {throw;}
        node->spin_for(0.2);
      }
    }
    node->spin_for(0.5);
    rclcpp::Time stamp_past = node->get_clock()->now();
    node->spin_for(ch14_adv_fleet::kStampWaitS);
    tf2::TimePoint past_point(
      std::chrono::nanoseconds(stamp_past.nanoseconds()));
    double past_yaw = node->lookup_yaw(past_point);
    double now_yaw = node->lookup_yaw(tf2::TimePointZero);
    std::cout << "PAST_YAW=" << ch14_adv_fleet::fmt_fixed(past_yaw, 3)
              << std::endl;
    std::cout << "NOW_YAW=" << ch14_adv_fleet::fmt_fixed(now_yaw, 3)
              << std::endl;
    // yaw는 -pi~pi로 감기므로 차이를 같은 범위로 정규화한다.
    double diff = std::atan2(
      std::sin(now_yaw - past_yaw), std::cos(now_yaw - past_yaw));
    std::cout << "DIFF_YAW=" << ch14_adv_fleet::fmt_fixed(diff, 3)
              << std::endl;
  } catch (const tf2::TransformException & exc) {
    std::cout << "LOOKUP_FAILED error=TransformException: " << exc.what()
              << std::endl;
  }
  rclcpp::shutdown();
  return 0;
}

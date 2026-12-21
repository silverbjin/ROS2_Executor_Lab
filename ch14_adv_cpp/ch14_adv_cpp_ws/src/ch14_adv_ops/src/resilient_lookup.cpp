// Python 원본 대응: ch14_adv_ws/src/ch14_adv_ops/ch14_adv_ops/resilient_lookup.py
// LAB-A8: 재시도·폴백·로깅 패턴을 적용한 lookup 노드 (참조 구현).
// 일시 끊김에서는 지수 백오프로 재시도해 살아남고, 끝내 실패하면
// 폴백 프레임으로 조회하며 FALLBACK_USED를 남긴다.
#include <array>
#include <chrono>
#include <iostream>
#include <memory>
#include <string>
#include <thread>
#include <vector>

#include "ch14_adv_ops/common.hpp"
#include "ch14_adv_ops/rules.hpp"
#include "ch14_adv_ops/tf_probe.hpp"
#include "rclcpp/rclcpp.hpp"
#include "tf2/exceptions.h"
#include "tf2_ros/buffer.h"
#include "tf2_ros/transform_listener.h"

namespace {

class ResilientLookup : public rclcpp::Node
{
public:
  ResilientLookup()
  : Node("resilient_lookup"), buffer_(get_clock())
  {
  }
  void init_listener()
  {
    listener_ = std::make_shared<tf2_ros::TransformListener>(
      buffer_, shared_from_this());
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
  geometry_msgs::msg::TransformStamped try_lookup(
    const std::string & target, const std::string & source)
  {
    spin_for(0.2);
    return buffer_.lookupTransform(
      target, source, tf2::TimePointZero, tf2::durationFromSec(0.5));
  }

private:
  tf2_ros::Buffer buffer_;
  std::shared_ptr<tf2_ros::TransformListener> listener_;
};

void print_result(
  const std::string & target, const std::string & source,
  const std::array<double, 3> & xyz, int attempts)
{
  std::cout << "RESULT target=" << target << " source=" << source
            << " x=" << ch14_adv_ops::fmt_fixed(xyz[0], 3)
            << " y=" << ch14_adv_ops::fmt_fixed(xyz[1], 3)
            << " z=" << ch14_adv_ops::fmt_fixed(xyz[2], 3)
            << " attempts=" << attempts << std::endl;
}

}  // namespace

int main(int argc, char ** argv)
{
  auto args = ch14_adv_ops::parse_args(argc, argv);
  std::string target = ch14_adv_ops::get_string(args, "target", "map");
  std::string source = ch14_adv_ops::get_string(args, "source", "lidar_link");
  std::string fallback =
    ch14_adv_ops::get_string(args, "fallback-source", "");
  std::array<double, 3> point{
    ch14_adv_ops::get_double(args, "px", 0.0),
    ch14_adv_ops::get_double(args, "py", 0.0), 0.0};
  int max_attempts = ch14_adv_ops::get_int(args, "max-attempts", 8);
  rclcpp::init(argc, argv);
  auto node = std::make_shared<ResilientLookup>();
  node->init_listener();

  std::vector<double> delays = ch14_adv_ops::backoff_delays(max_attempts);
  for (int attempt = 1; attempt <= max_attempts; ++attempt) {
    try {
      auto transform = node->try_lookup(target, source);
      print_result(
        target, source,
        ch14_adv_ops::transform_point(transform, point), attempt);
      rclcpp::shutdown();
      return 0;
    } catch (const tf2::TransformException &) {
      std::cout << "RETRY attempt=" << attempt << " source=" << source
                << " error=TransformException" << std::endl;
      if (attempt <= static_cast<int>(delays.size())) {
        node->spin_for(delays[attempt - 1]);
      }
    }
  }
  if (!fallback.empty()) {
    try {
      auto transform = node->try_lookup(target, fallback);
      std::cout << "FALLBACK_USED source=" << fallback
                << " original=" << source << std::endl;
      print_result(
        target, fallback,
        ch14_adv_ops::transform_point(transform, point), max_attempts);
      rclcpp::shutdown();
      return 0;
    } catch (const tf2::TransformException &) {
      std::cout << "FALLBACK_FAILED source=" << fallback
                << " error=TransformException" << std::endl;
    }
  }
  std::cout << "LOOKUP_FAILED target=" << target << " source=" << source
            << " attempts=" << max_attempts << std::endl;
  rclcpp::shutdown();
  return 0;
}

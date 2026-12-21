// Python 원본 대응: ch14_adv_ws/src/ch14_adv_ops/ch14_adv_ops/tf_probe.py
// 공통 조회 도구: lookup + 점 변환 결과를 한 줄로 출력한다.
// --stamp-mode latest(최신) | now(노드 시계 현재 시점) | past(과거 시점)
// 실패하면 LOOKUP_FAILED를 출력한다(죽지 않는다).
#include <algorithm>
#include <array>
#include <chrono>
#include <iostream>
#include <memory>
#include <string>
#include <thread>

#include "ch14_adv_ops/common.hpp"
#include "ch14_adv_ops/tf_probe.hpp"
#include "rclcpp/rclcpp.hpp"
#include "tf2/exceptions.h"
#include "tf2_ros/buffer.h"
#include "tf2_ros/transform_listener.h"

namespace {

class TfProbe : public rclcpp::Node
{
public:
  TfProbe()
  : Node("tf_probe"), buffer_(get_clock())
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
  geometry_msgs::msg::TransformStamped lookup(
    const std::string & target, const std::string & source,
    const tf2::TimePoint & stamp, double wait_s = 0.5)
  {
    return buffer_.lookupTransform(
      target, source, stamp, tf2::durationFromSec(wait_s));
  }

private:
  tf2_ros::Buffer buffer_;
  std::shared_ptr<tf2_ros::TransformListener> listener_;
};

}  // namespace

int main(int argc, char ** argv)
{
  auto args = ch14_adv_ops::parse_args(argc, argv);
  std::string target = ch14_adv_ops::get_string(args, "target", "map");
  std::string source = ch14_adv_ops::get_string(args, "source", "lidar_link");
  std::array<double, 3> point{
    ch14_adv_ops::get_double(args, "px", 0.0),
    ch14_adv_ops::get_double(args, "py", 0.0),
    ch14_adv_ops::get_double(args, "pz", 0.0)};
  double timeout = ch14_adv_ops::get_double(args, "timeout", 8.0);
  std::string stamp_mode =
    ch14_adv_ops::get_string(args, "stamp-mode", "latest");
  double past_sec = ch14_adv_ops::get_double(args, "past-sec", 0.4);
  int samples = ch14_adv_ops::get_int(args, "samples", 1);
  double interval = ch14_adv_ops::get_double(args, "interval", 0.25);
  rclcpp::init(argc, argv);
  auto node = std::make_shared<TfProbe>();
  node->init_listener();

  geometry_msgs::msg::TransformStamped transform;
  bool found = false;
  std::string last_error;
  if (stamp_mode == "latest") {
    auto deadline = std::chrono::steady_clock::now() +
      std::chrono::duration<double>(timeout);
    while (std::chrono::steady_clock::now() < deadline) {
      node->spin_for(0.1);
      try {
        transform = node->lookup(target, source, tf2::TimePointZero);
        found = true;
        break;
      } catch (const tf2::TransformException & exc) {
        last_error = exc.what();
      }
    }
    if (!found) {
      std::cout << "LOOKUP_FAILED target=" << target << " source=" << source
                << " error=TransformException: " << last_error << std::endl;
      rclcpp::shutdown();
      return 0;
    }
    for (int i = 0; i < samples; ++i) {
      if (i > 0) {
        node->spin_for(interval);
        try {
          transform = node->lookup(target, source, tf2::TimePointZero);
        } catch (const tf2::TransformException &) {
          std::cout << "SAMPLE " << i
                    << " LOOKUP_FAILED error=TransformException" << std::endl;
          continue;
        }
      }
      auto xyz = ch14_adv_ops::transform_point(transform, point);
      std::cout << "SAMPLE " << i
                << " x=" << ch14_adv_ops::fmt_fixed(xyz[0], 3)
                << " y=" << ch14_adv_ops::fmt_fixed(xyz[1], 3)
                << " z=" << ch14_adv_ops::fmt_fixed(xyz[2], 3) << std::endl;
    }
  } else {
    // 버퍼가 채워질 시간을 준 뒤 노드 시계 기준 시점으로 조회한다.
    node->spin_for(std::min(timeout, 1.5));
    rclcpp::Time stamp = node->get_clock()->now();
    if (stamp_mode == "past") {
      stamp = stamp - rclcpp::Duration::from_seconds(past_sec);
    }
    auto deadline = std::chrono::steady_clock::now() +
      std::chrono::duration<double>(timeout);
    while (std::chrono::steady_clock::now() < deadline) {
      if (stamp_mode == "now") {
        // 현재 시점 조회는 재시도마다 시점을 새로 찍는다. 고정하면
        // 오프셋 주입(LAB-A5)에서도 데이터가 따라잡아 실패가 재현되지
        // 않는다. 발행 주기(10 Hz) 안쪽 근사로 0.15 s를 뺀다.
        stamp = node->get_clock()->now() -
          rclcpp::Duration::from_seconds(0.15);
      }
      try {
        tf2::TimePoint point_stamp(
          std::chrono::nanoseconds(stamp.nanoseconds()));
        transform = node->lookup(target, source, point_stamp, 0.2);
        found = true;
        break;
      } catch (const tf2::TransformException & exc) {
        last_error = exc.what();
        node->spin_for(0.1);
      }
    }
    if (!found) {
      std::cout << "LOOKUP_FAILED target=" << target << " source=" << source
                << " stamp_mode=" << stamp_mode
                << " error=TransformException: " << last_error << std::endl;
      rclcpp::shutdown();
      return 0;
    }
  }
  auto xyz = ch14_adv_ops::transform_point(transform, point);
  std::cout << "RESULT target=" << target << " source=" << source
            << " x=" << ch14_adv_ops::fmt_fixed(xyz[0], 3)
            << " y=" << ch14_adv_ops::fmt_fixed(xyz[1], 3)
            << " z=" << ch14_adv_ops::fmt_fixed(xyz[2], 3)
            << " yaw_deg="
            << ch14_adv_ops::fmt_fixed(ch14_adv_ops::yaw_deg_of(transform), 2)
            << std::endl;
  rclcpp::shutdown();
  return 0;
}

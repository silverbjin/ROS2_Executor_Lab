// Python 원본 대응: ch14_adv_ws/src/ch14_adv_ops/ch14_adv_ops/health_check.py
// LAB-A7: Nav2가 요구하는 TF 조건을 수치로 점검한다.
// 관찰 창 동안 /tf 발행 주기·최신 변환 나이·체인 연결을 측정해
// HEALTH 한 줄로 보고한다. 기준: 주기 5 Hz 이상, 나이 0.5 s 이하.
#include <chrono>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <limits>
#include <memory>
#include <optional>
#include <string>
#include <thread>

#include "ch14_adv_ops/common.hpp"
#include "ch14_adv_ops/rules.hpp"
#include "rclcpp/rclcpp.hpp"
#include "tf2/exceptions.h"
#include "tf2_msgs/msg/tf_message.hpp"
#include "tf2_ros/buffer.h"
#include "tf2_ros/transform_listener.h"

namespace {

class HealthCheck : public rclcpp::Node
{
public:
  HealthCheck(const std::string & parent, const std::string & child)
  : Node("health_check"), parent_(parent), child_(child), buffer_(get_clock())
  {
    // [문법] 구독 콜백 람다: Python self.on_tf 메서드 참조에 해당한다.
    // 메시지 타입을 템플릿 인자로 명시한다.
    sub_ = create_subscription<tf2_msgs::msg::TFMessage>(
      "/tf", 50,
      [this](const tf2_msgs::msg::TFMessage::SharedPtr msg) { on_tf(msg); });
  }
  void init_listener()
  {
    listener_ = std::make_shared<tf2_ros::TransformListener>(
      buffer_, shared_from_this());
  }
  void reset_count() { count_ = 0; }
  int count() const { return count_; }
  std::optional<int64_t> latest_stamp_ns() const { return latest_stamp_ns_; }

  bool chain_connected()
  {
    try {
      buffer_.lookupTransform(
        "map", "odom", tf2::TimePointZero, tf2::durationFromSec(0.5));
      buffer_.lookupTransform(
        "odom", "base_link", tf2::TimePointZero, tf2::durationFromSec(0.5));
      return true;
    } catch (const tf2::TransformException &) {
      return false;
    }
  }

private:
  void on_tf(const tf2_msgs::msg::TFMessage::SharedPtr msg)
  {
    for (const auto & transform : msg->transforms) {
      if (transform.header.frame_id == parent_ &&
        transform.child_frame_id == child_)
      {
        ++count_;
        const auto & stamp = transform.header.stamp;
        latest_stamp_ns_ =
          static_cast<int64_t>(stamp.sec) * 1000000000LL + stamp.nanosec;
      }
    }
  }

  std::string parent_;
  std::string child_;
  int count_ = 0;
  // [문법] std::optional<T>는 "값이 없을 수도 있음"을 타입으로 표현한다.
  // Python의 None 초기화에 해당한다.
  std::optional<int64_t> latest_stamp_ns_;
  rclcpp::Subscription<tf2_msgs::msg::TFMessage>::SharedPtr sub_;
  tf2_ros::Buffer buffer_;
  std::shared_ptr<tf2_ros::TransformListener> listener_;
};

void spin_for(const std::shared_ptr<HealthCheck> & node, double seconds)
{
  auto end = std::chrono::steady_clock::now() +
    std::chrono::duration<double>(seconds);
  while (std::chrono::steady_clock::now() < end) {
    rclcpp::spin_some(node);
    std::this_thread::sleep_for(std::chrono::milliseconds(50));
  }
}

}  // namespace

int main(int argc, char ** argv)
{
  auto args = ch14_adv_ops::parse_args(argc, argv);
  double window = ch14_adv_ops::get_double(args, "window", 3.0);
  std::string parent = ch14_adv_ops::get_string(args, "parent", "odom");
  std::string child = ch14_adv_ops::get_string(args, "child", "base_link");
  double min_rate = ch14_adv_ops::get_double(
    args, "min-rate-hz", ch14_adv_ops::kMinRateHz);
  double max_age = ch14_adv_ops::get_double(
    args, "max-age-s", ch14_adv_ops::kMaxAgeS);
  rclcpp::init(argc, argv);
  auto node = std::make_shared<HealthCheck>(parent, child);
  node->init_listener();

  // 발견 지연이 주기 측정을 깎지 않도록 1 s 예열 후 계수를 리셋한다.
  spin_for(node, 1.0);
  node->reset_count();
  spin_for(node, window);
  double rate_hz = node->count() / window;
  double age_s = std::numeric_limits<double>::infinity();
  if (node->latest_stamp_ns().has_value()) {
    age_s = (node->get_clock()->now().nanoseconds() -
      *node->latest_stamp_ns()) / 1e9;
  }
  bool chain = node->chain_connected();
  auto verdict = ch14_adv_ops::health_verdict(
    rate_hz, age_s, chain, min_rate, max_age);
  std::string age_text = std::isinf(age_s) ?
    "inf" : ch14_adv_ops::fmt_fixed(age_s, 3);
  std::string reasons = "none";
  if (!verdict.reasons.empty()) {
    reasons = verdict.reasons[0];
    for (std::size_t i = 1; i < verdict.reasons.size(); ++i) {
      reasons += "," + verdict.reasons[i];
    }
  }
  std::cout << "HEALTH edge=" << parent << "->" << child
            << " rate_hz=" << ch14_adv_ops::fmt_fixed(rate_hz, 2)
            << " age_s=" << age_text
            << " chain_ok=" << (chain ? "true" : "false")
            << " verdict=" << (verdict.ok ? "PASS" : "FAIL")
            << " reasons=" << reasons << std::endl;
  rclcpp::shutdown();
  return 0;
}

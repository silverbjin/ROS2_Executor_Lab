// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_perf/include/
//             ch15_adv_perf/perf_components.hpp (원래도 C++였다. 주석 보강)
// 합성/분리 성능 측정용 발행·구독 컴포넌트 쌍. intra-process 제로 카피가
// 핵심이라 Python 대응물이 없는 부분이다.
#pragma once

#include <chrono>   // steady_clock 시간 타입
#include <cstdint>  // int64_t 같은 고정 폭 정수 타입
#include <string>
#include <vector>

#include <rclcpp/rclcpp.hpp>
#include <std_msgs/msg/string.hpp>

namespace ch15_adv_perf
{
class PerfPub : public rclcpp::Node
{
public:
  explicit PerfPub(const rclcpp::NodeOptions & options);

private:
  void tick();
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  // [문법] int64_t: 64비트 부호 정수. ROS 파라미터 정수 타입과 맞춘다.
  int64_t size_bytes_ = 0;
  int64_t count_ = 0;
  int64_t sent_ = 0;
  std::chrono::steady_clock::time_point matched_at_;
  bool matched_ = false;
};

class PerfSub : public rclcpp::Node
{
public:
  explicit PerfSub(const rclcpp::NodeOptions & options);

private:
  void on_msg(std_msgs::msg::String::ConstSharedPtr msg);
  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr sub_;
  int64_t expected_ = 0;
  std::vector<double> latencies_ms_;  // Python list[float]에 대응
  std::chrono::steady_clock::time_point first_at_;
  std::chrono::steady_clock::time_point last_at_;
  bool reported_ = false;
};
}  // namespace ch15_adv_perf

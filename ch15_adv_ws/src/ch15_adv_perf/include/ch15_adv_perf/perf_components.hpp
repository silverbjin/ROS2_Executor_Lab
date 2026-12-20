#pragma once
#include <chrono>
#include <cstdint>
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
  int64_t size_bytes_, count_, sent_ = 0;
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
  int64_t expected_;
  std::vector<double> latencies_ms_;
  std::chrono::steady_clock::time_point first_at_, last_at_;
  bool reported_ = false;
};
}  // namespace ch15_adv_perf

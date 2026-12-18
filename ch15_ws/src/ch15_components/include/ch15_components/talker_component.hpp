#pragma once
#include <rclcpp/rclcpp.hpp>
#include <std_msgs/msg/string.hpp>
namespace ch15_components {
class TalkerComponent : public rclcpp::Node {
public:
  explicit TalkerComponent(const rclcpp::NodeOptions & options);
private:
  void tick();
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  int count_ = 0;
};
class ListenerComponent : public rclcpp::Node {
public:
  explicit ListenerComponent(const rclcpp::NodeOptions & options);
private:
  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr sub_;
};
}  // namespace ch15_components

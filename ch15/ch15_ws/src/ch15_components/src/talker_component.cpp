#include "ch15_components/talker_component.hpp"
#include <chrono>
#include <cstdio>
namespace ch15_components {
TalkerComponent::TalkerComponent(const rclcpp::NodeOptions & options)
: Node("component_talker", rclcpp::NodeOptions(options).use_intra_process_comms(true)) {
  pub_ = create_publisher<std_msgs::msg::String>("chatter", 10);
  timer_ = create_wall_timer(std::chrono::milliseconds(200),
    std::bind(&TalkerComponent::tick, this));
  std::printf("READY node=component_talker\n"); std::fflush(stdout);
}
void TalkerComponent::tick() {
  auto msg = std::make_unique<std_msgs::msg::String>();
  msg->data = "component " + std::to_string(++count_);
  pub_->publish(std::move(msg));
}
ListenerComponent::ListenerComponent(const rclcpp::NodeOptions & options)
: Node("component_listener", rclcpp::NodeOptions(options).use_intra_process_comms(true)) {
  sub_ = create_subscription<std_msgs::msg::String>("chatter", 10,
    [](std_msgs::msg::String::ConstSharedPtr msg) {
      std::printf("RECEIVED data=%s\n", msg->data.c_str()); std::fflush(stdout);
    });
  std::printf("READY node=component_listener\n"); std::fflush(stdout);
}
}  // namespace ch15_components
#include <rclcpp_components/register_node_macro.hpp>
RCLCPP_COMPONENTS_REGISTER_NODE(ch15_components::TalkerComponent)
RCLCPP_COMPONENTS_REGISTER_NODE(ch15_components::ListenerComponent)

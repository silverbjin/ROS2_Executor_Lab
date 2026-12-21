// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_lifecycle/
//             ch15_adv_lifecycle/managed_node.py
// 대응 관계: ManagedNode(LifecycleNode) -> 같은 이름 클래스.
//            fail_configure 파라미터로 전이 실패를 주입하는 계약 동일.
#include <chrono>
#include <cstdio>
#include <memory>
#include <string>

#include <rclcpp/rclcpp.hpp>
#include <rclcpp_lifecycle/lifecycle_node.hpp>
#include <std_msgs/msg/string.hpp>

namespace
{
using CallbackReturn =
  rclcpp_lifecycle::node_interfaces::LifecycleNodeInterface::CallbackReturn;
using rclcpp_lifecycle::State;

class ManagedNode : public rclcpp_lifecycle::LifecycleNode
{
public:
  ManagedNode()
  : LifecycleNode("managed_node"), count_(0)
  {
    // [문법] declare_parameter<bool>: Python declare_parameter("fail_configure",
    //        False)의 타입 추론을 C++에서는 템플릿 인자로 명시한다.
    fail_configure_ = declare_parameter<bool>("fail_configure", false);
    std::printf("READY node=%s state=unconfigured\n", get_name());
    std::fflush(stdout);
  }

  CallbackReturn on_configure(const State & /*state*/) override
  {
    if (fail_configure_) {
      std::printf(
        "TRANSITION_FAILURE node=%s transition=configure injected=true\n",
        get_name());
      std::fflush(stdout);
      return CallbackReturn::FAILURE;
    }
    pub_ = create_publisher<std_msgs::msg::String>("heartbeat", 10);
    timer_ = create_wall_timer(std::chrono::milliseconds(500),
      [this]() { tick(); });
    std::printf("STATE node=%s state=inactive\n", get_name());
    std::fflush(stdout);
    return CallbackReturn::SUCCESS;
  }

  CallbackReturn on_activate(const State & state) override
  {
    std::printf("STATE node=%s state=active\n", get_name());
    std::fflush(stdout);
    return LifecycleNode::on_activate(state);
  }

  CallbackReturn on_deactivate(const State & state) override
  {
    std::printf("STATE node=%s state=inactive\n", get_name());
    std::fflush(stdout);
    return LifecycleNode::on_deactivate(state);
  }

  CallbackReturn on_cleanup(const State & /*state*/) override
  {
    timer_.reset();
    pub_.reset();
    std::printf("STATE node=%s state=unconfigured\n", get_name());
    std::fflush(stdout);
    return CallbackReturn::SUCCESS;
  }

  CallbackReturn on_shutdown(const State & /*state*/) override
  {
    std::printf("STATE node=%s state=finalized\n", get_name());
    std::fflush(stdout);
    return CallbackReturn::SUCCESS;
  }

private:
  void tick()
  {
    if (pub_ && pub_->is_activated()) {
      ++count_;
      std_msgs::msg::String msg;
      msg.data = std::string(get_name()) + " " + std::to_string(count_);
      pub_->publish(msg);
    }
  }

  rclcpp_lifecycle::LifecyclePublisher<std_msgs::msg::String>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  bool fail_configure_ = false;
  int count_;
};
}  // namespace

int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<ManagedNode>();
  rclcpp::spin(node->get_node_base_interface());
  rclcpp::shutdown();
  return 0;
}

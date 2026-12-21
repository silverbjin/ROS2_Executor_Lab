// Python 원본: docs/ch15/P04/R01/ch15_ws/src/ch15_basic/ch15_basic/lifecycle_talker.py
// 대응 관계: LifecycleTalker(LifecycleNode) -> rclcpp_lifecycle::LifecycleNode 상속,
//            on_configure 등 전이 콜백 -> 같은 이름의 가상 함수 재정의(override).
// 출력 계약(READY/STATE), 토픽(lifecycle_chatter), 주기 0.2초는 동일하다.
#include <chrono>
#include <cstdio>
#include <memory>
#include <string>

#include <rclcpp/rclcpp.hpp>
// [문법] rclcpp_lifecycle 헤더: Python from rclpy.lifecycle import ...에 대응.
#include <rclcpp_lifecycle/lifecycle_node.hpp>
#include <std_msgs/msg/string.hpp>

namespace
{
// [문법] using 별칭: 긴 타입 이름에 짧은 별명을 붙인다.
//        Python의 from ... import TransitionCallbackReturn 과 같은 효과.
using CallbackReturn =
  rclcpp_lifecycle::node_interfaces::LifecycleNodeInterface::CallbackReturn;
// [문법] using 선언: 네임스페이스 안의 이름을 현재 범위로 가져온다.
using rclcpp_lifecycle::State;

class LifecycleTalker : public rclcpp_lifecycle::LifecycleNode
{
public:
  LifecycleTalker()
  : LifecycleNode("lifecycle_talker"), count_(0)
  {
    std::printf("READY node=lifecycle_talker state=unconfigured\n");
    std::fflush(stdout);
  }

  // [문법] override: 부모 가상 함수를 재정의한다는 표시. Python은 같은 이름
  //        메서드를 다시 쓰면 되지만, C++은 시그니처가 정확히 같아야 하며
  //        override를 붙이면 컴파일러가 불일치를 잡아 준다.
  CallbackReturn on_configure(const State & /*state*/) override
  {
    // create_publisher: rclcpp_lifecycle에서는 lifecycle 전용 발행자를 만든다.
    // Python create_lifecycle_publisher에 대응한다.
    pub_ = create_publisher<std_msgs::msg::String>("lifecycle_chatter", 10);
    timer_ = create_wall_timer(std::chrono::milliseconds(200),
      [this]() { tick(); });
    std::printf("STATE inactive\n");
    std::fflush(stdout);
    return CallbackReturn::SUCCESS;
  }

  CallbackReturn on_activate(const State & state) override
  {
    std::printf("STATE active\n");
    std::fflush(stdout);
    // [문법] 부모 구현 호출: LifecycleNode::on_activate(state).
    //        Python super().on_activate(state)에 대응한다. 발행자 활성화는
    //        부모 구현이 수행하므로 반드시 호출해야 한다.
    return LifecycleNode::on_activate(state);
  }

  CallbackReturn on_deactivate(const State & state) override
  {
    std::printf("STATE inactive\n");
    std::fflush(stdout);
    return LifecycleNode::on_deactivate(state);
  }

  CallbackReturn on_cleanup(const State & /*state*/) override
  {
    // [문법] reset(): shared_ptr 참조를 놓는다. Python self.timer = None과
    //        destroy_timer 호출을 합친 효과(마지막 참조면 자동 소멸).
    timer_.reset();
    pub_.reset();
    std::printf("STATE unconfigured\n");
    std::fflush(stdout);
    return CallbackReturn::SUCCESS;
  }

  CallbackReturn on_shutdown(const State & /*state*/) override
  {
    std::printf("STATE finalized\n");
    std::fflush(stdout);
    return CallbackReturn::SUCCESS;
  }

private:
  void tick()
  {
    // is_activated(): Python pub.is_activated 속성에 대응하는 메서드.
    if (pub_ && pub_->is_activated()) {
      ++count_;
      std_msgs::msg::String msg;
      msg.data = "lifecycle " + std::to_string(count_);
      pub_->publish(msg);
    }
  }

  // [문법] LifecyclePublisher 타입: Python LifecyclePublisher에 대응.
  rclcpp_lifecycle::LifecyclePublisher<std_msgs::msg::String>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  int count_;
};
}  // namespace

int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<LifecycleTalker>();
  // [문법] spin은 Node 인터페이스 포인터를 받는다. lifecycle 노드도
  //        get_node_base_interface()로 같은 실행 루프에 올린다.
  rclcpp::spin(node->get_node_base_interface());
  rclcpp::shutdown();
  return 0;
}

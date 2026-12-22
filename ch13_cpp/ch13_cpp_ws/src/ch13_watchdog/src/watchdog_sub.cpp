// Python 원본 대응: ch13_ws/src/ch13_watchdog/ch13_watchdog/watchdog_sub.py
// deadline QoS 이벤트 콜백으로 heartbeat의 침묵을 감지한다.
//
// 메시지가 오지 않는 것은 콜백이 오지 않는 것과 같아서, 일반 수신
// 콜백만으로는 "조용함"을 알아챌 수 없다. 그래서 QoS 사건 콜백을 쓴다.
#include <iostream>
#include <memory>
#include <string>

#include "ch13_watchdog/common.hpp"
#include "ch13_watchdog/rules.hpp"
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

namespace {

// [문법] class 상속: Python class WatchdogSubscriber(Node): 에 해당한다.
class WatchdogSubscriber : public rclcpp::Node
{
public:
  WatchdogSubscriber()
  : Node("watchdog_sub", "/ch13"), received_(0), missed_(0)
  {
    // 발행자와 같은 deadline을 요구한다. 이 간격 안에 새 메시지가
    // 오지 않으면 미들웨어가 deadline 이벤트를 발생시킨다.
    rclcpp::QoS qos(rclcpp::KeepLast(10));
    qos.reliable();
    qos.durability_volatile();
    qos.deadline(rclcpp::Duration::from_seconds(ch13_watchdog::kDeadlineS));
    // Python SubscriptionEventCallbacks(deadline=self.on_deadline_missed,
    // incompatible_qos=self.on_incompatible_qos) 대응. C++은
    // SubscriptionOptions.event_callbacks의 deadline_callback /
    // incompatible_qos_callback에 람다를 넣는다. 구독자 쪽 deadline
    // 이벤트 타입은 QOSDeadlineRequestedInfo(요구한 쪽)다.
    rclcpp::SubscriptionOptions options;
    options.event_callbacks.deadline_callback =
      [this](rclcpp::QOSDeadlineRequestedInfo & info) {
        on_deadline_missed(info);
      };
    options.event_callbacks.incompatible_qos_callback =
      [this](rclcpp::QOSRequestedIncompatibleQoSInfo & info) {
        ch13_watchdog::print_incompatible_qos(info);
      };
    // [문법] 람다 [this](...) { ... }는 Python 콜백(self.on_heartbeat)
    // 처럼 나중에 호출될 익명 함수다. [this] 캡처로 멤버에 접근한다.
    subscription_ = create_subscription<std_msgs::msg::String>(
      "heartbeat", qos,
      [this](const std_msgs::msg::String::SharedPtr msg) {
        on_heartbeat(msg);
      },
      options);
  }

  int received() const { return received_; }
  int missed() const { return missed_; }

  // 실제 적용된 QoS의 deadline을 나노초로 돌려준다. Python
  // node.subscription.qos_profile.deadline.nanoseconds 대응으로,
  // C++은 get_actual_qos()로 엔드포인트에 적용된 값을 읽는다.
  long long qos_deadline_ns() const
  {
    return subscription_->get_actual_qos().deadline().nanoseconds();
  }

private:
  void on_heartbeat(const std_msgs::msg::String::SharedPtr msg)
  {
    ++received_;
    std::cout << "RX " << received_ << " " << msg->data << std::endl;
  }

  void on_deadline_missed(rclcpp::QOSDeadlineRequestedInfo & info)
  {
    missed_ = info.total_count;
    std::cout << "DEADLINE_MISSED total_count=" << info.total_count
              << " change=" << info.total_count_change << std::endl;
  }

  int received_;
  int missed_;
  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr subscription_;
};

}  // namespace

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<WatchdogSubscriber>();
  std::cout << "Ready /ch13/heartbeat deadline="
            << ch13_watchdog::py_float(ch13_watchdog::kDeadlineS)
            << "s qos_deadline_ns=" << node->qos_deadline_ns() << std::endl;
  // Python판은 spin_once 루프로 돌지만, C++판은 spin으로 같은 계약을
  // 지킨다: Ctrl+C로 spin이 반환되면 DONE 줄을 찍는다.
  rclcpp::spin(node);
  std::cout << "DONE received=" << node->received()
            << " missed=" << node->missed() << std::endl;
  rclcpp::shutdown();
  return 0;
}

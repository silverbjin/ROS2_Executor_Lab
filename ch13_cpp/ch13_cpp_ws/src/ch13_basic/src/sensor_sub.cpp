// Python 원본 대응: ch13_ws/src/ch13_basic/ch13_basic/sensor_sub.py
// 인자로 고른 Reliability로 스캔 요약을 구독한다.
//
// reliable로 띄우면 Best-Effort 발행자와 연결되지 않아 수신이 0건이 된다.
// 그 실패를 눈으로 확인하는 것이 이 노드의 목적이다.
#include <iostream>
#include <memory>
#include <string>

#include "ch13_basic/common.hpp"
#include "ch13_basic/rules.hpp"
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

namespace {

class SensorSubscriber : public rclcpp::Node
{
public:
  // [문법] explicit은 암묵적 타입 변환을 막는 표시다. Python에는 없는
  // 개념으로, SensorSubscriber("reliable")처럼 명시적으로만 만들게 한다.
  explicit SensorSubscriber(const std::string & reliability)
  : Node("sensor_sub", "/ch13"), reliability_(reliability), received_(0)
  {
    rclcpp::QoS qos(rclcpp::KeepLast(ch13_basic::kSensorDepth));
    qos.reliability(ch13_basic::reliability_policy(reliability_));
    qos.durability_volatile();
    // QoS 이벤트 콜백 등록. Python SubscriptionEventCallbacks(
    // incompatible_qos=self.on_incompatible_qos) 대응이다. C++은
    // SubscriptionOptions의 event_callbacks에 람다를 넣고 구독 생성 시
    // 함께 넘긴다. 구독자 쪽 이벤트 타입은 QOSRequestedIncompatibleQoSInfo
    // (요구한 쪽), 발행자 쪽은 QOSOffered...로 이름이 갈린다.
    rclcpp::SubscriptionOptions options;
    options.event_callbacks.incompatible_qos_callback =
      [this](rclcpp::QOSRequestedIncompatibleQoSInfo & info) {
        ch13_basic::print_incompatible_qos(info);
      };
    // [문법] 콜백 매개변수 String::SharedPtr는 메시지 공유 포인터다.
    // Python on_scan(self, msg)의 msg에 해당하며, 필드는 msg->data로 읽는다.
    subscription_ = create_subscription<std_msgs::msg::String>(
      "scan_summary", qos,
      [this](const std_msgs::msg::String::SharedPtr msg) { on_scan(msg); },
      options);
  }

  // [문법] 멤버 함수 뒤 const는 "이 함수는 객체를 바꾸지 않는다"는 약속이다.
  int received() const { return received_; }

private:
  void on_scan(const std_msgs::msg::String::SharedPtr msg)
  {
    ++received_;
    std::cout << "RX " << received_ << " " << msg->data << std::endl;
  }

  std::string reliability_;
  int received_;
  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr subscription_;
};

}  // namespace

int main(int argc, char ** argv)
{
  // Python argparse(choices=['reliable', 'best_effort']) 대응.
  // 잘못된 인자는 노드를 띄우기 전에 usage를 찍고 종료 코드 2로 끝낸다
  // (argparse의 기본 동작과 같다).
  auto args = ch13_basic::positional_args(argc, argv);
  if (args.size() != 1 ||
    (args[0] != "reliable" && args[0] != "best_effort"))
  {
    // [문법] std::cerr는 표준 오류 출력이다. Python print(..., file=sys.stderr)
    // 에 해당한다. ||는 or, &&는 and, !=는 Python과 같은 "같지 않다"다.
    std::cerr << "usage: sensor_sub {reliable,best_effort}" << std::endl;
    return 2;
  }
  rclcpp::init(argc, argv);
  auto node = std::make_shared<SensorSubscriber>(args[0]);
  std::cout << "Ready /ch13/scan_summary reliability=" << args[0]
            << std::endl;
  rclcpp::spin(node);
  // 종료 시 누적 수신을 남겨야 0건이었는지 증거로 쓸 수 있다.
  // Python은 KeyboardInterrupt를 잡아 finally에서 찍고, C++은 Ctrl+C로
  // spin이 반환된 뒤 여기서 찍는다. 출력 계약은 같다.
  std::cout << "DONE received=" << node->received() << std::endl;
  rclcpp::shutdown();
  return 0;
}

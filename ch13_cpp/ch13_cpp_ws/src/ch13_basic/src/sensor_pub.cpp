// Python 원본 대응: ch13_ws/src/ch13_basic/ch13_basic/sensor_pub.py
// 합성 스캔 요약을 Best-Effort로 주기 발행한다.
//
// 센서 스트림은 최신값이 중요하므로 유실된 옛 값을 재전송하지 않는다.
#include <chrono>
#include <iostream>
#include <memory>
#include <string>

#include "ch13_basic/common.hpp"
#include "ch13_basic/rules.hpp"
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

// [문법] 이름 없는 namespace는 "이 파일 안에서만 쓰는" 표시다.
// Python 모듈의 _접두사 관례와 비슷한 역할이다.
namespace {

// rules.hpp의 문자열 설정을 rclcpp QoS로 바꾼다. Python sensor_qos() 대응.
// Python QoSProfile(reliability=..., durability=..., history=KEEP_LAST,
// depth=...) 키워드 인자 대신, C++은 KeepLast(depth)로 만들고 정책
// 메서드를 이어 붙인다. Reliability가 Best-Effort인 것이 이 실습의 핵심:
// Reliable 구독자는 이 발행자와 연결 자체가 맺어지지 않는다.
rclcpp::QoS sensor_qos()
{
  rclcpp::QoS qos(rclcpp::KeepLast(ch13_basic::kSensorDepth));
  qos.reliability(ch13_basic::reliability_policy(ch13_basic::kSensorReliability));
  qos.durability(ch13_basic::durability_policy(ch13_basic::kSensorDurability));
  return qos;
}

// [문법] class 상속: Python class SensorPublisher(Node): 에 해당한다.
// public 상속이라고 명시해야 부모의 public 멤버를 그대로 쓸 수 있다.
class SensorPublisher : public rclcpp::Node
{
public:
  // 생성자. Node("sensor_pub", "/ch13")는 Python
  // super().__init__('sensor_pub', namespace='/ch13')에 해당한다.
  // 상대 토픽 이름 'scan_summary'가 네임스페이스와 합쳐져
  // /ch13/scan_summary가 된다.
  // 멤버 이름 뒤 밑줄(seq_)은 Python self.seq와 구분하는 관례 표기다.
  SensorPublisher()
  : Node("sensor_pub", "/ch13"), seq_(0)
  {
    // [문법] create_publisher<메시지타입>의 <...>는 템플릿 인자다.
    // Python create_publisher(String, ...)처럼 타입을 인자로 넘기는 대신
    // 컴파일 시점에 타입을 박아 넣는다.
    publisher_ = create_publisher<std_msgs::msg::String>(
      "scan_summary", sensor_qos());
    // [문법] 람다 [this]() { ... }는 Python 콜백(self.on_timer)처럼
    // 나중에 호출될 익명 함수다. [this]는 캡처 목록으로, 람다 안에서
    // 멤버에 접근할 수 있게 this 포인터를 붙잡아 둔다.
    // std::chrono::duration<double>(0.5)는 "0.5초"라는 시간 길이다.
    // Python create_timer(PUBLISH_PERIOD_S, ...)의 초 단위 float 대응.
    timer_ = create_wall_timer(
      std::chrono::duration<double>(ch13_basic::kPublishPeriodS),
      [this]() { on_timer(); });
  }

private:
  void on_timer()
  {
    ++seq_;
    std_msgs::msg::String msg;
    msg.data = ch13_basic::scan_summary(seq_);
    // [문법] 포인터 접근은 . 대신 -> 를 쓴다. publisher_는 스마트
    // 포인터(SharedPtr)라서 ->publish(...)로 메서드를 부른다.
    publisher_->publish(msg);
    // 발행 횟수를 따로 찍어야 구독자 수신 횟수와 비교할 수 있다.
    std::cout << "TX " << msg.data << std::endl;
  }

  // [문법] 멤버 변수 선언부. Python은 __init__에서 self.x로 만들지만,
  // C++은 클래스 안에 타입과 함께 미리 선언해야 한다.
  // SharedPtr은 공유 소유 스마트 포인터다. Python 가비지 컬렉터와 달리
  // C++은 소유자를 타입으로 명시한다.
  int seq_;
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr publisher_;
  rclcpp::TimerBase::SharedPtr timer_;
};

}  // namespace

// [문법] main 함수가 프로그램 진입점이다. Python의 if __name__ == '__main__'
// 블록에 해당하며, 반환값 int가 종료 코드다.
int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);  // Python rclpy.init()
  // [문법] std::make_shared는 공유 소유 객체를 만든다. rclcpp 노드는
  // 실행기(executor)와 함께 소유권을 나눠야 해서 shared_ptr가 표준이다.
  auto node = std::make_shared<SensorPublisher>();
  std::cout << "Ready /ch13/scan_summary reliability="
            << ch13_basic::kSensorReliability
            << " durability=" << ch13_basic::kSensorDurability
            << " depth=" << ch13_basic::kSensorDepth << std::endl;
  // Python rclpy.spin(node) 대응. Ctrl+C를 누르면 spin이 반환된다.
  rclcpp::spin(node);
  rclcpp::shutdown();  // Python rclpy.try_shutdown() 대응
  return 0;
}

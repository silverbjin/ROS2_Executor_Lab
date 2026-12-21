// =====================================================================
// CH16 본편 C++판 — signal_publisher.cpp (D-01 기준 신호 발행)
// Python 원본: docs/ch16/P04/R01/ch16_ws/src/ch16_basic/ch16_basic/signal_publisher.py
// 합성 데이터만 사용한다. 토픽 "signal", 출력 계약 READY/DONE 동일.
// =====================================================================
#include <chrono>   // 시간 간격 타입(std::chrono::milliseconds 등).
#include <cstdio>   // std::printf — Python print 대응(형식 지정 출력).
#include <memory>   // std::shared_ptr, std::make_shared.
#include <string>

#include "rclcpp/rclcpp.hpp"     // rclpy 대응 C++ 클라이언트 라이브러리.
#include "std_msgs/msg/string.hpp"  // Python std_msgs.msg.String 대응.
                                    // C++ 메시지 타입 이름은 snake_case다.

// [문법] 클래스 상속: class 자식 : public 부모 { ... };
// Python class SignalPublisher(Node): 대응. public 상속이어야 부모의
// public 멤버(create_publisher 등)를 그대로 쓸 수 있다.
class SignalPublisher : public rclcpp::Node {
 public:  // [문법] 접근 지정자. Python은 관례(_접두사)로 구분하지만
          // C++은 public/private를 컴파일러가 강제한다.
  // [문법] 생성자: 클래스 이름과 같고 반환 타입이 없다.
  // : Node("signal_publisher")는 멤버 초기화 리스트로, Python
  // super().__init__("signal_publisher")에 대응한다. 본문이 실행되기
  // 전에 부모 생성자와 멤버들을 초기화한다.
  SignalPublisher() : Node("signal_publisher"), count_(0) {
    // declare_parameter: Python과 같은 이름·역할. 템플릿이라 타입은
    // 기본값 10.0(double)에서 추론된다.
    declare_parameter("rate_hz", 10.0);
    const double rate = get_parameter("rate_hz").as_double();
    // [문법] create_publisher<메시지타입>(토픽, 큐깊이) — 템플릿
    // 인자 < > 로 타입을 지정한다. Python은 타입 객체를 인자로 넘겼다.
    // 반환값은 shared_ptr(공유 소유 스마트 포인터)다. Python의 참조
    // 카운팅과 비슷하게, 마지막 shared_ptr가 사라지면 객체가 해제된다.
    pub_ = create_publisher<std_msgs::msg::String>("signal", 10);
    // [문법] 람다: [this]() { on_timer(); } — 이름 없는 함수.
    // Python lambda 대응. [this]는 캡처 목록으로, 멤버 함수 호출에
    // 필요한 this 포인터를 람다 안으로 가져온다.
    // std::chrono::duration<double>(초)는 Python의 float 초 단위
    // 대신 타입이 있는 시간 간격이다.
    timer_ = create_wall_timer(std::chrono::duration<double>(1.0 / rate),
                               [this]() { on_timer(); });
    std::printf("READY node=signal_publisher\n");
    std::fflush(stdout);  // Python print(flush=True) 대응.
  }

  // 소멸자에서 DONE을 찍으면 Python finally 블록과 같은 위치가 된다.
  // [문법] ~클래스이름()이 소멸자다. 객체가 파괴될 때 자동 호출된다.
  ~SignalPublisher() override {
    std::printf("DONE node=signal_publisher published=%d\n", count_);
    std::fflush(stdout);
  }

 private:
  void on_timer() {
    std_msgs::msg::String msg;  // Python msg = String() 대응.
    // [문법] std::to_string: 숫자를 문자열로. Python f"signal={count}"
    // 대신 문자열 연결(+)을 쓴다.
    msg.data = "signal=" + std::to_string(count_);
    pub_->publish(msg);  // [문법] 포인터 멤버 접근은 . 대신 -> 를 쓴다.
    // RCLCPP_DEBUG: Python get_logger().debug(...) 대응 매크로.
    RCLCPP_DEBUG(get_logger(), "published %s", msg.data.c_str());
    ++count_;  // [문법] 전위 증가. Python count += 1 대응.
  }

  // [문법] 멤버 변수 선언. 이름 뒤 _는 멤버임을 표시하는 관례다
  // (Python self.count의 self. 역할을 이름 규칙으로 대신한다).
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  int count_;  // int는 Python int와 달리 크기 고정(보통 32비트).
};

// [문법] C++ 프로그램 진입점: int main(int argc, char* argv[])
// Python if __name__ == "__main__": main() 대응. 반환값이 종료 코드다.
int main(int argc, char* argv[]) {
  rclcpp::init(argc, argv);  // Python rclpy.init() 대응.
  // [문법] std::make_shared<T>()는 shared_ptr로 객체를 만든다.
  // Python node = SignalPublisher()처럼 참조로 관리된다.
  auto node = std::make_shared<SignalPublisher>();
  // spin: 콜백을 계속 처리한다. Python의 spin_once 루프와 달리
  // 종료 신호(Ctrl-C)까지 블로킹하며, 종료 시 정상 반환한다.
  rclcpp::spin(node);
  rclcpp::shutdown();  // Python rclpy.try_shutdown() 대응.
  return 0;
}  // node shared_ptr가 범위를 벗어나며 소멸자(DONE 출력)가 호출된다.

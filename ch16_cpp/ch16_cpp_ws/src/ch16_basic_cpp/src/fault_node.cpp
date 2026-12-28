// =====================================================================
// CH16 본편 C++판 — fault_node.cpp (D-04 콜백 예외와 안전 정지)
// Python 원본: docs/ch16/P04/R01/ch16_ws/src/ch16_basic/ch16_basic/fault_node.py
// 합성 속도 명령(cmd_synth, 실장비 연결 금지, 최대 0.5 m/s)을 발행하고
// fault_after_sec 뒤 예외를 주입한다. handle_exception=true면 좁게
// 잡아 정지 명령(0)을 먼저 발행하고 ERROR 로그를 남긴다(REQ-13/14).
// false면 예외가 전파돼 executor 거동을 관찰할 수 있다(E-04/F-04).
// TODO-2(학생): 처리 경로를 student_exercise.cpp에 다시 구현하라.
// 힌트(TODO-2): 예외가 났을 때 안전 동작과 기록 중 무엇이 먼저여야 하는지, 그리고 예외를 어디까지 좁게 잡아야 콜백 밖으로 번지지 않는지 순서로 생각하라.
// 관련 슬라이드: 본편 S-17 「콜백 예외는 어디까지 번질까요?」, S-32 「재생 무수신과 노드 사망 — 조건을 나눠 봅니다」
// =====================================================================
#include <algorithm>  // std::min
#include <chrono>
#include <cstdio>
#include <memory>
#include <stdexcept>

#include "geometry_msgs/msg/twist.hpp"
#include "rclcpp/rclcpp.hpp"

class FaultNode : public rclcpp::Node {
 public:
  FaultNode() : Node("fault_node"), fault_done_(false) {
    declare_parameter("handle_exception", true);
    declare_parameter("fault_after_sec", 2.0);
    declare_parameter("speed", 0.3);
    handle_fault_ = get_parameter("handle_exception").as_bool();
    fault_after_ = get_parameter("fault_after_sec").as_double();
    // [문법] std::min(a, b) — Python min(a, b) 대응. 템플릿이라
    // 두 인자 타입이 같아야 한다(둘 다 double).
    speed_ = std::min(get_parameter("speed").as_double(), 0.5);
    pub_ = create_publisher<geometry_msgs::msg::Twist>("cmd_synth", 10);
    started_ = std::chrono::steady_clock::now();  // Python time.monotonic()
    timer_ = create_wall_timer(std::chrono::milliseconds(200),
                               [this]() { on_timer(); });
    // [문법] bool을 %s로 찍으려면 문자열로 바꿔야 한다.
    // Python f"{self.handle_fault}"는 True/False로 찍힌다.
    std::printf("READY node=fault_node handle_exception=%s\n",
                handle_fault_ ? "True" : "False");
    std::fflush(stdout);
  }

  ~FaultNode() override {
    std::printf("DONE node=fault_node\n");
    std::fflush(stdout);
  }

 private:
  void publish_cmd(double speed) {
    geometry_msgs::msg::Twist msg;
    msg.linear.x = speed;
    pub_->publish(msg);
  }

  // [문법] [[noreturn]]은 "이 함수는 정상 반환하지 않는다"는 표시다.
  [[noreturn]] void inject_fault() {
    throw std::runtime_error("synthetic callback fault");
  }

  void on_timer() {
    // [문법] 시간 차이는 duration 타입으로 계산하고 .count()로
    // 숫자를 꺼낸다. Python의 float 뺄셈보다 타입이 엄격하다.
    const double elapsed = std::chrono::duration<double>(
                               std::chrono::steady_clock::now() - started_)
                               .count();
    RCLCPP_DEBUG(get_logger(), "tick elapsed=%.1f", elapsed);
    if (!fault_done_ && elapsed >= fault_after_) {
      fault_done_ = true;
      std::printf("FAULT_INJECTED handle=%s\n",
                  handle_fault_ ? "True" : "False");
      std::fflush(stdout);
      if (handle_fault_) {
        // [문법] try/catch — Python try/except 대응. 잡을 예외 타입을
        // 명시하고, const 참조로 받아 복사 없이 읽는다.
        try {
          inject_fault();
        } catch (const std::runtime_error& exc) {
          publish_cmd(0.0);  // 정지 명령을 먼저 발행한다(안전 우선).
          // exc.what()은 Python str(exc) 대응.
          RCLCPP_ERROR(get_logger(),
                       "FAULT handled: stop command published (%s)",
                       exc.what());
          std::printf("FAULT_HANDLED stop=0.0\n");
          std::fflush(stdout);
        }
        return;
      }
      inject_fault();  // 미처리: 예외가 spin 밖으로 전파된다.
    }
    publish_cmd(fault_done_ ? 0.0 : speed_);
  }

  rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  bool handle_fault_;
  double fault_after_;
  double speed_;
  bool fault_done_;
  std::chrono::steady_clock::time_point started_;
};

int main(int argc, char* argv[]) {
  rclcpp::init(argc, argv);
  auto node = std::make_shared<FaultNode>();
  try {
    rclcpp::spin(node);
  } catch (const std::runtime_error& exc) {
    // Python판의 FAULT_UNHANDLED + os._exit(1) 대응.
    std::printf("FAULT_UNHANDLED error=%s\n", exc.what());
    std::fflush(stdout);
    rclcpp::shutdown();
    return 1;
  }
  rclcpp::shutdown();
  return 0;
}

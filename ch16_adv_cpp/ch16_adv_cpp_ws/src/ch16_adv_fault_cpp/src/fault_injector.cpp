// =====================================================================
// CH16 심화 C++판 — fault_injector.cpp (fault injection LAB-A5)
// Python 원본: docs/ch16/ADV/R01/ch16_adv_ws/src/ch16_adv_fault/ch16_adv_fault/fault_injector.py
// 예외(처리) 또는 프로세스 종료(미처리)를 주입한다.
// =====================================================================
#include <chrono>
#include <cstdio>
#include <cstdlib>  // std::_Exit (Python os._exit 대응)
#include <memory>
#include <stdexcept>
#include <string>

#include "geometry_msgs/msg/twist.hpp"
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

class FaultInjector : public rclcpp::Node {
 public:
  FaultInjector() : Node("fault_injector"), count_(0), faulted_(false) {
    declare_parameter("mode", "none");  // none | exception | exit
    declare_parameter("trigger_after", 2.0);
    mode_ = get_parameter("mode").as_string();
    const double trigger = get_parameter("trigger_after").as_double();
    heartbeat_pub_ =
        create_publisher<std_msgs::msg::String>("heartbeat", 10);
    cmd_pub_ = create_publisher<geometry_msgs::msg::Twist>("cmd_synth", 10);
    timer_ = create_wall_timer(std::chrono::milliseconds(100),
                               [this]() { tick(); });
    if (mode_ != "none") {
      // 일회성 타이머: Python create_timer(trigger, inject) 대응.
      // C++에서는 타이머 객체를 보관하고 콜백에서 cancel()한다.
      inject_timer_ = create_wall_timer(
          std::chrono::duration<double>(trigger), [this]() { inject(); });
    }
    std::printf("READY fault_injector mode=%s\n", mode_.c_str());
    std::fflush(stdout);
  }

  ~FaultInjector() override {
    std::printf("DONE fault_injector\n");
    std::fflush(stdout);
  }

 private:
  void tick() {
    ++count_;
    std_msgs::msg::String hb;
    hb.data = "heartbeat=" + std::to_string(count_);
    heartbeat_pub_->publish(hb);
    if (!faulted_) {
      geometry_msgs::msg::Twist cmd;
      cmd.linear.x = 0.5;
      cmd_pub_->publish(cmd);
    }
  }

  void inject() {
    if (faulted_) {
      return;
    }
    faulted_ = true;
    if (inject_timer_) {
      inject_timer_->cancel();
    }
    if (mode_ == "exit") {
      std::printf("FAULT exit injected\n");
      std::fflush(stdout);
      std::_Exit(1);  // 정리 없이 즉시 종료(Python os._exit 대응).
    }
    // exception 모드: 콜백 예외를 잡아 안전 정지 명령을 내고 생존한다.
    try {
      throw std::runtime_error("injected callback fault");
    } catch (const std::runtime_error& exc) {
      RCLCPP_ERROR(get_logger(), "callback fault handled: %s", exc.what());
      geometry_msgs::msg::Twist stop;
      stop.linear.x = 0.0;
      cmd_pub_->publish(stop);
      std::printf("FAULT exception handled stop_cmd=0.0\n");
      std::fflush(stdout);
    }
  }

  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr heartbeat_pub_;
  rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr cmd_pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  rclcpp::TimerBase::SharedPtr inject_timer_;
  std::string mode_;
  int count_;
  bool faulted_;
};

int main(int argc, char* argv[]) {
  rclcpp::init(argc, argv);
  auto node = std::make_shared<FaultInjector>();
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}

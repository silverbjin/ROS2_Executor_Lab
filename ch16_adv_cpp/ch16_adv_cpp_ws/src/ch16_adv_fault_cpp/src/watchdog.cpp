// =====================================================================
// CH16 심화 C++판 — watchdog.cpp (watchdog 안전 정지 LAB-A5)
// Python 원본: docs/ch16/ADV/R01/ch16_adv_ws/src/ch16_adv_fault/ch16_adv_fault/watchdog.py
// heartbeat가 끊기면 정지 명령을 발행한다.
// =====================================================================
#include <chrono>
#include <cstdio>
#include <memory>

#include "geometry_msgs/msg/twist.hpp"
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

class Watchdog : public rclcpp::Node {
 public:
  Watchdog() : Node("watchdog"), stopped_(false) {
    declare_parameter("stale_sec", 1.0);
    stale_sec_ = get_parameter("stale_sec").as_double();
    last_seen_ = std::chrono::steady_clock::now();
    sub_ = create_subscription<std_msgs::msg::String>(
        "heartbeat", 10,
        // [문법] 인자를 쓰지 않는 람다는 인자 이름을 생략할 수 있다.
        [this](const std_msgs::msg::String&) { on_hb(); });
    safe_pub_ = create_publisher<geometry_msgs::msg::Twist>("safe_cmd", 10);
    timer_ = create_wall_timer(std::chrono::milliseconds(200),
                               [this]() { check(); });
    std::printf("READY watchdog\n");
    std::fflush(stdout);
  }

  ~Watchdog() override {
    std::printf("DONE watchdog\n");
    std::fflush(stdout);
  }

 private:
  void on_hb() { last_seen_ = std::chrono::steady_clock::now(); }

  void check() {
    const double stale = std::chrono::duration<double>(
                             std::chrono::steady_clock::now() - last_seen_)
                             .count();
    geometry_msgs::msg::Twist cmd;
    if (stale > stale_sec_) {
      cmd.linear.x = 0.0;
      if (!stopped_) {
        stopped_ = true;
        RCLCPP_ERROR(get_logger(), "heartbeat stale %.2fs: safe stop",
                     stale);
        std::printf("SAFE_STOP stale=%.2f\n", stale);
        std::fflush(stdout);
      }
    } else {
      cmd.linear.x = 0.5;
    }
    safe_pub_->publish(cmd);
  }

  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr sub_;
  rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr safe_pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  double stale_sec_;
  bool stopped_;
  std::chrono::steady_clock::time_point last_seen_;
};

int main(int argc, char* argv[]) {
  rclcpp::init(argc, argv);
  auto node = std::make_shared<Watchdog>();
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}

// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_launch/
//             ch15_adv_launch/watchdog_node.py
// 대응 관계: Watchdog(Node) -> 같은 이름 클래스, argparse -> 수동 파싱,
//            time.monotonic -> std::chrono::steady_clock. 출력 계약 동일.
#include <chrono>
#include <cstdio>
#include <memory>
#include <optional>
#include <string>
#include <vector>

#include <rclcpp/rclcpp.hpp>
#include <std_msgs/msg/string.hpp>

namespace
{
class Watchdog : public rclcpp::Node
{
public:
  Watchdog(const std::string & topic, double timeout_sec)
  : Node("watchdog"), timeout_sec_(timeout_sec)
  {
    sub_ = create_subscription<std_msgs::msg::String>(topic, 10,
      [this](std_msgs::msg::String::ConstSharedPtr) { on_msg(); });
    stop_pub_ = create_publisher<std_msgs::msg::String>("/safety_stop", 10);
    timer_ = create_wall_timer(std::chrono::milliseconds(200),
      [this]() { check(); });
    std::printf("READY node=/watchdog topic=%s timeout_sec=%g\n",
      topic.c_str(), timeout_sec_);
    std::fflush(stdout);
  }

  int received() const { return received_; }  // [문법] const 메서드: 읽기 전용
  int alarms() const { return alarms_; }

private:
  void on_msg()
  {
    // [문법] steady_clock::now(): Python time.monotonic()에 대응하는 단조 시계.
    last_ = std::chrono::steady_clock::now();
    ++received_;
    alarmed_ = false;
  }

  void check()
  {
    if (!last_.has_value() || alarmed_) { return; }
    const double stale = std::chrono::duration<double>(
      std::chrono::steady_clock::now() - *last_).count();
    if (stale > timeout_sec_) {
      alarmed_ = true;
      ++alarms_;
      std_msgs::msg::String msg;
      msg.data = "STOP heartbeat stale";
      stop_pub_->publish(msg);
      std::printf(
        "WATCHDOG_ALARM stale_sec=%.2f action=safety_stop_published\n",
        stale);
      std::fflush(stdout);
    }
  }

  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr sub_;
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr stop_pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  double timeout_sec_;
  // [문법] optional<time_point>: Python self.last = None 초기화에 대응.
  std::optional<std::chrono::steady_clock::time_point> last_;
  int received_ = 0;
  int alarms_ = 0;
  bool alarmed_ = false;
};
}  // namespace

int main(int argc, char * argv[])
{
  std::string topic = "/core/heartbeat";
  double timeout_sec = 2.0;
  double duration = 10.0;
  std::vector<char *> ros_argv;
  ros_argv.push_back(argv[0]);
  bool in_ros_args = false;
  for (int i = 1; i < argc; ++i) {
    const std::string arg = argv[i];
    if (arg == "--ros-args") { in_ros_args = true; }
    if (in_ros_args) { ros_argv.push_back(argv[i]); continue; }
    if (arg == "--topic" && i + 1 < argc) { topic = argv[++i]; }
    else if (arg == "--timeout-sec" && i + 1 < argc) {
      timeout_sec = std::stod(argv[++i]);  // std::stod: Python float() 변환
    } else if (arg == "--duration" && i + 1 < argc) {
      duration = std::stod(argv[++i]);
    }
  }
  rclcpp::init(static_cast<int>(ros_argv.size()), ros_argv.data());
  auto node = std::make_shared<Watchdog>(topic, timeout_sec);
  const auto end = std::chrono::steady_clock::now() +
    std::chrono::duration_cast<std::chrono::steady_clock::duration>(
      std::chrono::duration<double>(duration));
  // [문법] spin_some + sleep 루프: Python spin_once(timeout_sec=0.2) 반복에 대응.
  while (rclcpp::ok() && std::chrono::steady_clock::now() < end) {
    rclcpp::spin_some(node);
    rclcpp::sleep_for(std::chrono::milliseconds(50));
  }
  std::printf("RESULT watchdog received=%d alarms=%d\n",
    node->received(), node->alarms());
  std::fflush(stdout);
  rclcpp::shutdown();
  return 0;
}

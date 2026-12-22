// Python 원본 대응: ch13_ws/src/ch13_watchdog/ch13_watchdog/heartbeat_pub.py
// 주기적으로 heartbeat를 발행한다. --stop-after로 침묵을 재현할 수 있다.
//
// 노드를 죽이는 대신 발행만 멈추면, "노드는 살아 있는데 데이터가 없는"
// 상황을 deadline 감지가 어떻게 잡는지 분리해서 볼 수 있다.
#include <chrono>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>

#include "ch13_watchdog/common.hpp"
#include "ch13_watchdog/rules.hpp"
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

namespace {

// [문법] class 상속: Python class HeartbeatPublisher(Node): 에 해당한다.
class HeartbeatPublisher : public rclcpp::Node
{
public:
  explicit HeartbeatPublisher(double stop_after_s)
  : Node("heartbeat_pub", "/ch13"),
    seq_(0),
    stop_after_s_(stop_after_s),
    // [문법] std::chrono::steady_clock은 단조 시계다.
    // Python time.monotonic()에 해당한다.
    started_(std::chrono::steady_clock::now()),
    stopped_(false)
  {
    // Python QoSProfile(reliability=RELIABLE, durability=VOLATILE,
    // history=KEEP_LAST, depth=10, deadline=Duration(...)) 대응.
    // deadline은 발행자가 약속하는 최대 갱신 간격이다. 구독자 요구보다
    // 길면 호환되지 않으므로 양쪽이 같은 값(kDeadlineS)을 쓴다.
    // rclcpp::Duration::from_seconds(0.5)는 Python
    // Duration(nanoseconds=int(DEADLINE_S * 1e9))와 같은 0.5초다.
    rclcpp::QoS qos(rclcpp::KeepLast(10));
    qos.reliable();
    qos.durability_volatile();
    qos.deadline(rclcpp::Duration::from_seconds(ch13_watchdog::kDeadlineS));
    publisher_ = create_publisher<std_msgs::msg::String>("heartbeat", qos);
    timer_ = create_wall_timer(
      std::chrono::duration<double>(ch13_watchdog::kHeartbeatPeriodS),
      [this]() { on_timer(); });
  }

private:
  void on_timer()
  {
    if (stopped_) {
      return;
    }
    // 경과 시간을 초 단위 double로 얻는다. Python
    // time.monotonic() - self.started 에 해당한다.
    const double elapsed = std::chrono::duration<double>(
      std::chrono::steady_clock::now() - started_).count();
    if (stop_after_s_ > 0 && elapsed >= stop_after_s_) {
      stopped_ = true;
      std::cout << "STOPPED seq=" << seq_ << " (node still alive)"
                << std::endl;
      return;
    }
    ++seq_;
    std_msgs::msg::String msg;
    // Python f'heartbeat seq={self.seq}' 대응. std::to_string이
    // 숫자를 문자열로 바꾼다.
    msg.data = "heartbeat seq=" + std::to_string(seq_);
    publisher_->publish(msg);
    std::cout << "TX " << msg.data << std::endl;
  }

  int seq_;
  double stop_after_s_;
  std::chrono::steady_clock::time_point started_;
  bool stopped_;
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr publisher_;
  rclcpp::TimerBase::SharedPtr timer_;
};

}  // namespace

int main(int argc, char ** argv)
{
  // Python argparse(--stop-after, type=float, default=0.0) 대응.
  auto args = ch13_watchdog::parse_args(argc, argv);
  double stop_after = 0.0;
  try {
    // 모르는 옵션은 argparse처럼 오류로 처리한다.
    for (const auto & [key, value] : args) {
      (void)value;
      if (key != "stop-after") {
        std::cerr << "usage: heartbeat_pub [--stop-after SECONDS]"
                  << std::endl;
        return 2;
      }
    }
    stop_after = ch13_watchdog::get_double(args, "stop-after", 0.0);
  } catch (const std::invalid_argument &) {
    std::cerr << "usage: heartbeat_pub [--stop-after SECONDS]" << std::endl;
    return 2;
  }
  rclcpp::init(argc, argv);
  auto node = std::make_shared<HeartbeatPublisher>(stop_after);
  std::cout << "Ready /ch13/heartbeat period="
            << ch13_watchdog::py_float(ch13_watchdog::kHeartbeatPeriodS)
            << "s deadline="
            << ch13_watchdog::py_float(ch13_watchdog::kDeadlineS)
            << "s stop_after=" << ch13_watchdog::py_float(stop_after) << "s"
            << std::endl;
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}

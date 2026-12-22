// Python 원본 대응: ch13_adv_ws/src/ch13_adv_network/ch13_adv_network/loss_proxy.py
// 애플리케이션 계층 손실·지연 프록시 (LAB-A2).
//
// 실제망 대신 결정적 패턴으로 드롭하고, 지연 큐로 늦게 전달한다.
// --retry-ms를 주면 드롭된 메시지를 그 시간 뒤 재전달해 Reliable 재전송의
// 지연 효과를 모사한다(실제 DDS 타이밍과 동일하다는 주장이 아니다).
#include <chrono>
#include <iostream>
#include <memory>
#include <string>
#include <utility>
#include <vector>

#include "ch13_adv_network/rules.hpp"
#include "ch13_adv_profile/common.hpp"
#include "ch13_adv_profile/rules.hpp"
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

namespace {

struct Args {
  std::string in_topic = "/ch13_adv/raw";
  std::string out_topic = "/ch13_adv/stream";
  int drop_pct = 30;
  int delay_ms = 50;
  int retry_ms = 0;
};

// [문법] 클래스 상속은 Python class LossProxy(Node): 와 같지만
// 접근 지정자(public)를 적어야 한다.
class LossProxy : public rclcpp::Node
{
public:
  explicit LossProxy(const Args & args)
  : Node("loss_proxy"), args_(args)
  {
    rclcpp::QoS in_qos(rclcpp::KeepLast(50));
    in_qos.reliability(rclcpp::ReliabilityPolicy::Reliable);
    rclcpp::QoS out_qos(rclcpp::KeepLast(50));
    out_qos.reliability(rclcpp::ReliabilityPolicy::BestEffort);
    pub_ = create_publisher<std_msgs::msg::String>(args_.out_topic, out_qos);
    sub_ = create_subscription<std_msgs::msg::String>(
      args_.in_topic, in_qos,
      [this](const std_msgs::msg::String & msg) { on_msg(msg); });
    timer_ = create_wall_timer(
      std::chrono::milliseconds(5), [this]() { on_timer(); });
  }

  long long forwarded = 0;
  long long dropped = 0;
  long long retried = 0;

private:
  void on_msg(const std_msgs::msg::String & msg)
  {
    auto payload = ch13_adv_profile::parse_payload(msg.data);
    double now = ch13_adv_profile::epoch_now();
    if (payload.seq &&
      ch13_adv_network::deterministic_drop(*payload.seq, args_.drop_pct))
    {
      if (args_.retry_ms) {
        queue_.push_back({now + args_.retry_ms / 1000.0, msg.data});
        ++retried;
      } else {
        ++dropped;
      }
      return;
    }
    queue_.push_back({now + args_.delay_ms / 1000.0, msg.data});
  }

  void on_timer()
  {
    double now = ch13_adv_profile::epoch_now();
    // Python 리스트 컴프리헨션 두 개(ready/남은 큐) 대응.
    std::vector<std::pair<double, std::string>> ready;
    std::vector<std::pair<double, std::string>> pending;
    for (const auto & item : queue_) {
      if (item.first <= now) {
        ready.push_back(item);
      } else {
        pending.push_back(item);
      }
    }
    queue_ = pending;
    for (const auto & item : ready) {
      std_msgs::msg::String msg;
      msg.data = item.second;
      pub_->publish(msg);
      ++forwarded;
    }
  }

  Args args_;
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr pub_;
  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr sub_;
  rclcpp::TimerBase::SharedPtr timer_;
  // [문법] std::pair<double, std::string>은 (float, str) 튜플에 해당한다.
  std::vector<std::pair<double, std::string>> queue_;  // (release_time, data)
};

}  // namespace

int main(int argc, char ** argv)
{
  auto arg_map = ch13_adv_profile::parse_args(argc, argv);
  Args args;
  args.in_topic =
    ch13_adv_profile::get_string(arg_map, "in-topic", args.in_topic);
  args.out_topic =
    ch13_adv_profile::get_string(arg_map, "out-topic", args.out_topic);
  args.drop_pct =
    ch13_adv_profile::get_int(arg_map, "drop-pct", args.drop_pct);
  args.delay_ms =
    ch13_adv_profile::get_int(arg_map, "delay-ms", args.delay_ms);
  args.retry_ms =
    ch13_adv_profile::get_int(arg_map, "retry-ms", args.retry_ms);

  rclcpp::init(argc, argv);
  auto node = std::make_shared<LossProxy>(args);
  std::cout << "Ready proxy " << args.in_topic << " -> " << args.out_topic
            << " drop_pct=" << args.drop_pct
            << " delay_ms=" << args.delay_ms
            << " retry_ms=" << args.retry_ms << std::endl;
  rclcpp::spin(node);  // Python rclpy.spin(node) 대응. Ctrl-C까지 돈다
  std::cout << "DONE forwarded=" << node->forwarded
            << " dropped=" << node->dropped
            << " retried=" << node->retried << std::endl;
  rclcpp::shutdown();
  return 0;
}

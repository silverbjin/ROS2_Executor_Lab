// Python 원본 대응: ch13_adv_ws/src/ch13_adv_ops/ch13_adv_ops/event_monitor.py
// QoS 이벤트 모니터 — 알람 로그로 연결한다 (LAB-A6).
//
// rclpy의 SubscriptionEventCallbacks(deadline=..., incompatible_qos=...,
// liveliness=..., message_lost=...)는 rclcpp에서
// rclcpp::SubscriptionOptions의 event_callbacks 필드로 대응한다.
// 각 콜백은 이벤트 정보 구조체 참조를 받는다:
//   deadline_callback          -> rclcpp::QOSDeadlineRequestedInfo
//                                 (total_count, total_count_change)
//   incompatible_qos_callback  -> rclcpp::QOSRequestedIncompatibleQoSInfo
//                                 (total_count, total_count_change,
//                                  last_policy_kind)
//   liveliness_callback        -> rclcpp::QOSLivelinessChangedInfo
//                                 (alive_count, not_alive_count, ...)
//   message_lost_callback      -> rclcpp::QOSMessageLostInfo
//                                 (total_count, total_count_change)
#include <chrono>
#include <iostream>
#include <memory>
#include <set>
#include <string>
#include <thread>
#include <vector>

#include "ch13_adv_ops/rules.hpp"
#include "ch13_adv_profile/common.hpp"
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

namespace {

struct Args {
  std::string topic = "/ch13_adv/stream";
  double duration = 8.0;
  int process_ms = 0;
  ch13_adv_profile::QosArgs qos;
};

class EventMonitor : public rclcpp::Node
{
public:
  explicit EventMonitor(const Args & args)
  : Node("event_monitor"), args_(args)
  {
    // Python SubscriptionEventCallbacks(...) 대응.
    // [문법] 구조체 필드에 람다를 대입한다. 람다 매개변수는 이벤트
    // 정보 구조체 참조이며, Python info.total_count처럼 필드를 읽는다.
    rclcpp::SubscriptionOptions options;
    options.event_callbacks.deadline_callback =
      [this](rclcpp::QOSDeadlineRequestedInfo & info) {
        alarm(
          "deadline_missed",
          "total_count=" + std::to_string(info.total_count));
      };
    options.event_callbacks.incompatible_qos_callback =
      [this](rclcpp::QOSRequestedIncompatibleQoSInfo & info) {
        // last_policy_kind는 rmw_qos_policy_kind_t 열거값이다.
        // Python판 f-string이 찍는 정수값과 맞추려고 int로 변환한다.
        alarm(
          "incompatible_qos",
          "total_count=" + std::to_string(info.total_count) +
          " last_policy_kind=" +
          std::to_string(static_cast<int>(info.last_policy_kind)));
      };
    options.event_callbacks.liveliness_callback =
      [this](rclcpp::QOSLivelinessChangedInfo & info) {
        alarm(
          "liveliness_changed",
          "alive_count=" + std::to_string(info.alive_count) +
          " not_alive_count=" + std::to_string(info.not_alive_count));
      };
    options.event_callbacks.message_lost_callback =
      [this](rclcpp::QOSMessageLostInfo & info) {
        alarm(
          "message_lost",
          "total_count=" + std::to_string(info.total_count));
      };
    sub_ = create_subscription<std_msgs::msg::String>(
      args_.topic, ch13_adv_profile::make_qos(args_.qos),
      [this](const std_msgs::msg::String & msg) { on_msg(msg); },
      options);
  }

  long long received = 0;
  std::vector<std::string> alarms;

private:
  void alarm(const std::string & kind, const std::string & detail)
  {
    alarms.push_back(kind);
    std::cout << "ALARM event=" << kind << " topic=" << args_.topic
              << " " << detail
              << " action=" << ch13_adv_ops::event_action(kind)
              << std::endl;
  }

  void on_msg(const std_msgs::msg::String & /*msg*/)
  {
    ++received;
    if (args_.process_ms) {
      std::this_thread::sleep_for(
        std::chrono::milliseconds(args_.process_ms));
    }
  }

  Args args_;
  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr sub_;
};

}  // namespace

int main(int argc, char ** argv)
{
  auto arg_map = ch13_adv_profile::parse_args(argc, argv);
  Args args;
  args.topic = ch13_adv_profile::get_string(arg_map, "topic", args.topic);
  args.duration =
    ch13_adv_profile::get_double(arg_map, "duration", args.duration);
  args.process_ms =
    ch13_adv_profile::get_int(arg_map, "process-ms", args.process_ms);
  args.qos = ch13_adv_profile::parse_qos_args(arg_map);
  if (!ch13_adv_profile::valid_qos_args(args.qos)) {
    std::cerr << "usage: event_monitor [--reliability best_effort|reliable] "
                 "[--durability volatile|transient_local] [--depth N] ..."
              << std::endl;
    return 2;
  }

  rclcpp::init(argc, argv);
  auto node = std::make_shared<EventMonitor>(args);
  std::cout << "Ready monitor topic=" << args.topic
            << " reliability=" << args.qos.reliability
            << " depth=" << args.qos.depth
            << " deadline_ms=" << args.qos.deadline_ms
            << " liveliness_lease_ms=" << args.qos.liveliness_lease_ms
            << std::endl;

  rclcpp::executors::SingleThreadedExecutor executor;
  executor.add_node(node);
  double end = ch13_adv_profile::epoch_now() + args.duration;
  while (rclcpp::ok() && ch13_adv_profile::epoch_now() < end) {
    executor.spin_once(std::chrono::milliseconds(50));
  }
  executor.remove_node(node);

  // Python ",".join(sorted(set(alarms))) or "none" 대응.
  // std::set은 중복 제거와 정렬을 한 번에 한다.
  // [문법] begin()/end() 반복자 쌍은 컨테이너 전체 구간을 뜻한다.
  std::set<std::string> kinds(node->alarms.begin(), node->alarms.end());
  std::string kinds_text;
  for (const auto & kind : kinds) {
    if (!kinds_text.empty()) {
      kinds_text += ",";
    }
    kinds_text += kind;
  }
  if (kinds_text.empty()) {
    kinds_text = "none";
  }
  std::cout << "RESULT topic=" << args.topic
            << " received=" << node->received
            << " alarms=" << node->alarms.size()
            << " kinds=" << kinds_text << std::endl;
  rclcpp::shutdown();
  return 0;
}

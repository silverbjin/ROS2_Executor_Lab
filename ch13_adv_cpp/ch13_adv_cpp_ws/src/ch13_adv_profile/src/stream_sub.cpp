// Python 원본 대응: ch13_adv_ws/src/ch13_adv_profile/ch13_adv_profile/stream_sub.py
// 수신율·데이터 나이 측정 구독자 (LAB-A1/A2/A5/A7 공용).
#include <chrono>
#include <iostream>
#include <memory>
#include <set>
#include <string>
#include <thread>
#include <vector>

#include "ch13_adv_profile/common.hpp"
#include "ch13_adv_profile/rules.hpp"
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

namespace {

struct Args {
  std::string topic = "/ch13_adv/stream";
  double duration = 8.0;
  int process_ms = 0;
  ch13_adv_profile::QosArgs qos;
};

class StreamSub : public rclcpp::Node
{
public:
  explicit StreamSub(const Args & args)
  : Node("stream_sub"), args_(args)
  {
    // Python create_subscription(String, topic, self.on_msg, qos) 대응.
    // 콜백은 람다로 감싸 멤버 함수를 호출한다.
    sub_ = create_subscription<std_msgs::msg::String>(
      args_.topic, ch13_adv_profile::make_qos(args_.qos),
      [this](const std_msgs::msg::String & msg) { on_msg(msg); });
  }

  std::vector<long long> seqs;
  std::vector<double> ages;

private:
  void on_msg(const std_msgs::msg::String & msg)
  {
    auto payload = ch13_adv_profile::parse_payload(msg.data);
    if (payload.seq) {  // optional 검사 = Python seq is not None
      seqs.push_back(*payload.seq);  // [문법] *는 optional 안의 값을 꺼낸다
    }
    if (payload.t) {
      ages.push_back((ch13_adv_profile::epoch_now() - *payload.t) * 1000.0);
    }
    if (args_.process_ms) {
      // Python time.sleep(process_ms / 1000.0) 대응. 콜백을 점유해
      // 처리 지연 상황을 재현한다.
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
    std::cerr << "usage: stream_sub [--reliability best_effort|reliable] "
                 "[--durability volatile|transient_local] [--depth N] ..."
              << std::endl;
    return 2;
  }

  rclcpp::init(argc, argv);
  auto node = std::make_shared<StreamSub>(args);
  std::cout << "Ready topic=" << args.topic
            << " reliability=" << args.qos.reliability
            << " durability=" << args.qos.durability
            << " depth=" << args.qos.depth << std::endl;

  rclcpp::executors::SingleThreadedExecutor executor;
  executor.add_node(node);
  double end = ch13_adv_profile::epoch_now() + args.duration;
  while (rclcpp::ok() && ch13_adv_profile::epoch_now() < end) {
    executor.spin_once(std::chrono::milliseconds(50));
  }
  executor.remove_node(node);

  auto summary = ch13_adv_profile::summarize(
    node->ages, static_cast<long long>(node->seqs.size()));
  // Python len(set(seqs)) 대응: std::set은 중복을 제거한 집합이다.
  std::set<long long> unique(node->seqs.begin(), node->seqs.end());
  long long max_seq = 0;
  for (long long seq : node->seqs) {
    if (seq > max_seq) {
      max_seq = seq;
    }
  }
  std::cout << "RESULT topic=" << args.topic
            << " received=" << node->seqs.size()
            << " unique=" << unique.size()
            << " max_seq=" << max_seq
            << " mean_age_ms=" << ch13_adv_profile::fmt_fixed(
    summary.mean_age_ms, 1)
            << " p95_age_ms=" << ch13_adv_profile::fmt_fixed(
    summary.p95_age_ms, 1)
            << " stale=" << summary.stale << std::endl;
  rclcpp::shutdown();
  return 0;
}

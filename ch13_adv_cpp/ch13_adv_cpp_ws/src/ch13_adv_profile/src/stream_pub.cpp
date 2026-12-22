// Python 원본 대응: ch13_adv_ws/src/ch13_adv_profile/ch13_adv_profile/stream_pub.py
// 주기·크기·QoS 가변 합성 스트림 발행자 (LAB-A1/A2/A5/A6/A7 공용).
#include <algorithm>
#include <chrono>
#include <iostream>
#include <memory>
#include <string>

#include "ch13_adv_profile/common.hpp"
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

namespace {

// CLI 인자 묶음. Python판은 argparse Namespace 객체 하나에 담았다.
struct Args {
  std::string topic = "/ch13_adv/stream";
  double rate = 20.0;
  int count = 100;
  int size = 0;
  double warmup_sec = 0.0;  // 발행 시작 전 발견 예열 시간
  double hold_sec = 0.0;    // 발행 완료 후 노드를 유지하는 시간(침묵 재현)
  ch13_adv_profile::QosArgs qos;
};

// [문법] 클래스 상속은 Python class StreamPub(Node): 와 같지만,
// 접근 지정자(public)를 적어야 한다. rclcpp::Node를 public 상속한다.
class StreamPub : public rclcpp::Node
{
public:
  // [문법] 생성자 초기화 리스트(: Node(...), args_(args))는 멤버를
  // 본문 실행 전에 초기화한다. Python super().__init__("stream_pub") 대응.
  explicit StreamPub(const Args & args)
  : Node("stream_pub"), args_(args)
  {
    // [문법] 템플릿 create_publisher<메시지타입>: Python은 타입을
    // 인자로 넘기지만(create_publisher(String, ...)), C++은
    // 꺾쇠괄호 안에 타입을 적는 템플릿 문법을 쓴다.
    pub_ = create_publisher<std_msgs::msg::String>(
      args_.topic, ch13_adv_profile::make_qos(args_.qos));
    // 발견·매칭이 끝난 뒤 발행 시작 (컨테이너 발견 지연 실측 대응)
    start_at_ = ch13_adv_profile::epoch_now() + args_.warmup_sec;
    // [문법] 람다 [this]() { ... }는 Python lambda에 해당한다.
    // [this]는 캡처로, 람다 안에서 멤버에 접근할 수 있게 한다.
    // Python판 self.on_timer 바운드 메서드를 넘기던 자리다.
    timer_ = create_wall_timer(
      std::chrono::duration<double>(1.0 / args_.rate),
      [this]() { on_timer(); });
  }

  bool finished(double now) const
  {
    return done_at_ > 0.0 && now - done_at_ >= args_.hold_sec;
  }

private:
  void on_timer()
  {
    double now = ch13_adv_profile::epoch_now();
    if (now < start_at_) {
      return;
    }
    if (seq_ >= args_.count) {
      if (done_at_ == 0.0) {
        done_at_ = now;
        std::cout << "DONE sent=" << seq_ << " topic=" << args_.topic
                  << std::endl;
      }
      return;
    }
    ++seq_;
    std_msgs::msg::String msg;
    // Python "x" * size 대응: 같은 문자를 size개 채운 문자열을 만든다.
    std::string pad(static_cast<std::size_t>(std::max(0, args_.size)), 'x');
    msg.data = "seq=" + std::to_string(seq_) +
      " t=" + ch13_adv_profile::fmt_fixed(now, 6) + " pad=" + pad;
    pub_->publish(msg);
  }

  Args args_;
  // [문법] 멤버 변수 선언에는 타입이 필요하고, 이름 끝 _는 관례 표시다.
  // SharedPtr는 참조 카운트로 수명을 관리하는 스마트 포인터로,
  // Python 객체 참조와 비슷하게 동작한다.
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  int seq_ = 0;
  double start_at_ = 0.0;
  double done_at_ = 0.0;
};

}  // namespace

int main(int argc, char ** argv)
{
  auto arg_map = ch13_adv_profile::parse_args(argc, argv);
  Args args;
  args.topic = ch13_adv_profile::get_string(arg_map, "topic", args.topic);
  args.rate = ch13_adv_profile::get_double(arg_map, "rate", args.rate);
  args.count = ch13_adv_profile::get_int(arg_map, "count", args.count);
  args.size = ch13_adv_profile::get_int(arg_map, "size", args.size);
  args.warmup_sec =
    ch13_adv_profile::get_double(arg_map, "warmup-sec", args.warmup_sec);
  args.hold_sec =
    ch13_adv_profile::get_double(arg_map, "hold-sec", args.hold_sec);
  args.qos = ch13_adv_profile::parse_qos_args(arg_map);
  if (!ch13_adv_profile::valid_qos_args(args.qos)) {
    std::cerr << "usage: stream_pub [--reliability best_effort|reliable] "
                 "[--durability volatile|transient_local] [--depth N] ..."
              << std::endl;
    return 2;  // argparse choices 위반 시 종료 코드와 같다
  }

  rclcpp::init(argc, argv);  // Python rclpy.init() 대응
  // [문법] std::make_shared<T>(...)는 객체를 힙에 만들고 SharedPtr로 감싼다.
  auto node = std::make_shared<StreamPub>(args);
  std::cout << "Ready topic=" << args.topic
            << " rate=" << ch13_adv_profile::py_float(args.rate)
            << " count=" << args.count
            << " reliability=" << args.qos.reliability
            << " durability=" << args.qos.durability
            << " depth=" << args.qos.depth << std::endl;

  // Python spin_once(node, timeout_sec=0.05) 반복 대응.
  // rclcpp::spin_some에는 타임아웃이 없어 executor의 spin_once를 쓴다.
  rclcpp::executors::SingleThreadedExecutor executor;
  executor.add_node(node);
  while (rclcpp::ok() &&
    !node->finished(ch13_adv_profile::epoch_now()))
  {
    executor.spin_once(std::chrono::milliseconds(50));
  }
  executor.remove_node(node);
  rclcpp::shutdown();  // Python rclpy.try_shutdown() 대응
  return 0;
}

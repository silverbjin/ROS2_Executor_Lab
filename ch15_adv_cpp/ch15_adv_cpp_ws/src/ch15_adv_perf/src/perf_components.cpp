// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_perf/src/
//             perf_components.cpp (원래도 C++였다. 주석 보강)
#include "ch15_adv_perf/perf_components.hpp"

#include <algorithm>  // std::sort, std::min
#include <cstdio>
#include <memory>
#include <numeric>    // std::accumulate: Python sum()에 대응
#include <string>
#include <utility>

namespace ch15_adv_perf
{
namespace
{
// [문법] 이름 없는 네임스페이스 헬퍼: 파일 내부 전용 함수.
int64_t now_ns()
{
  // duration_cast: 시간 단위 변환. Python int(time.monotonic()*1e9)에 대응.
  return std::chrono::duration_cast<std::chrono::nanoseconds>(
    std::chrono::steady_clock::now().time_since_epoch()).count();
}
}  // namespace

PerfPub::PerfPub(const rclcpp::NodeOptions & options)
: Node("perf_pub", rclcpp::NodeOptions(options).use_intra_process_comms(true))
{
  size_bytes_ = declare_parameter<int64_t>("size_bytes", 200);
  count_ = declare_parameter<int64_t>("count", 100);
  const double rate = declare_parameter<double>("rate_hz", 50.0);
  pub_ = create_publisher<std_msgs::msg::String>("perf_stream", 50);
  const auto period = std::chrono::duration<double>(1.0 / rate);
  timer_ = create_wall_timer(
    std::chrono::duration_cast<std::chrono::nanoseconds>(period),
    std::bind(&PerfPub::tick, this));
  std::printf("READY node=/perf_pub size_bytes=%ld count=%ld rate_hz=%.1f\n",
    static_cast<long>(size_bytes_), static_cast<long>(count_), rate);
  std::fflush(stdout);
}

void PerfPub::tick()
{
  if (sent_ >= count_) { return; }
  if (!matched_) {
    if (pub_->get_subscription_count() == 0) { return; }
    matched_ = true;
    matched_at_ = std::chrono::steady_clock::now();
    return;
  }
  // 매칭 후 1초 예열: 발견·매칭 지연이 측정에 섞이지 않게 한다.
  if (std::chrono::steady_clock::now() - matched_at_ <
    std::chrono::seconds(1))
  {
    return;
  }
  auto msg = std::make_unique<std_msgs::msg::String>();
  msg->data = "t=" + std::to_string(now_ns()) + " pad=";
  if (static_cast<int64_t>(msg->data.size()) < size_bytes_) {
    // append(개수, 문자): Python "x" * n 패딩에 대응.
    msg->data.append(
      static_cast<std::size_t>(size_bytes_) - msg->data.size(), 'x');
  }
  pub_->publish(std::move(msg));  // 소유권 이동: intra-process 제로 카피
  if (++sent_ == count_) {
    std::printf("SENT count=%ld size_bytes=%ld\n",
      static_cast<long>(sent_), static_cast<long>(size_bytes_));
    std::fflush(stdout);
  }
}

PerfSub::PerfSub(const rclcpp::NodeOptions & options)
: Node("perf_sub", rclcpp::NodeOptions(options).use_intra_process_comms(true))
{
  expected_ = declare_parameter<int64_t>("count", 100);
  sub_ = create_subscription<std_msgs::msg::String>("perf_stream", 50,
    std::bind(&PerfSub::on_msg, this, std::placeholders::_1));
  std::printf("READY node=/perf_sub expected=%ld\n",
    static_cast<long>(expected_));
  std::fflush(stdout);
}

void PerfSub::on_msg(std_msgs::msg::String::ConstSharedPtr msg)
{
  int64_t sent_ns = 0;
  // rfind("t=", 0) == 0: Python data.startswith("t=")에 대응.
  if (msg->data.rfind("t=", 0) == 0) {
    sent_ns = std::stoll(msg->data.substr(2));  // int(문자열) 변환
  }
  const double latency_ms = (now_ns() - sent_ns) / 1e6;
  if (latencies_ms_.empty()) {
    first_at_ = std::chrono::steady_clock::now();
  }
  last_at_ = std::chrono::steady_clock::now();
  latencies_ms_.push_back(latency_ms);  // Python list.append
  if (!reported_ &&
    static_cast<int64_t>(latencies_ms_.size()) >= expected_)
  {
    reported_ = true;
    auto sorted = latencies_ms_;  // 복사본 정렬(Python sorted(list))
    std::sort(sorted.begin(), sorted.end());
    const double mean =
      std::accumulate(sorted.begin(), sorted.end(), 0.0) / sorted.size();
    const double p95 = sorted[std::min(sorted.size() - 1,
      static_cast<std::size_t>(sorted.size() * 0.95))];
    const double span =
      std::chrono::duration<double>(last_at_ - first_at_).count();
    const double tput = span > 0 ? sorted.size() / span : 0.0;
    std::printf(
      "RESULT perf received=%zu mean_latency_ms=%.4f "
      "p95_latency_ms=%.4f max_latency_ms=%.4f throughput_msg_sec=%.1f\n",
      sorted.size(), mean, p95, sorted.back(), tput);
    std::fflush(stdout);
  }
}
}  // namespace ch15_adv_perf

#include <rclcpp_components/register_node_macro.hpp>
RCLCPP_COMPONENTS_REGISTER_NODE(ch15_adv_perf::PerfPub)
RCLCPP_COMPONENTS_REGISTER_NODE(ch15_adv_perf::PerfSub)

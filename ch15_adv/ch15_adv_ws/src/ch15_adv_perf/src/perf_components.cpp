#include "ch15_adv_perf/perf_components.hpp"
#include <algorithm>
#include <cstdio>
#include <numeric>

namespace ch15_adv_perf
{
static int64_t now_ns()
{
  return std::chrono::duration_cast<std::chrono::nanoseconds>(
    std::chrono::steady_clock::now().time_since_epoch()).count();
}
PerfPub::PerfPub(const rclcpp::NodeOptions & options)
: Node("perf_pub", rclcpp::NodeOptions(options).use_intra_process_comms(true))
{
  size_bytes_ = declare_parameter<int64_t>("size_bytes", 200);
  count_ = declare_parameter<int64_t>("count", 100);
  double rate = declare_parameter<double>("rate_hz", 50.0);
  pub_ = create_publisher<std_msgs::msg::String>("perf_stream", 50);
  auto period = std::chrono::duration<double>(1.0 / rate);
  timer_ = create_wall_timer(
    std::chrono::duration_cast<std::chrono::nanoseconds>(period),
    std::bind(&PerfPub::tick, this));
  std::printf("READY node=/perf_pub size_bytes=%ld count=%ld rate_hz=%.1f\n",
    (long)size_bytes_, (long)count_, rate);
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
      std::chrono::seconds(1)) { return; }
  auto msg = std::make_unique<std_msgs::msg::String>();
  std::string head = "t=" + std::to_string(now_ns()) + " pad=";
  msg->data = head;
  if ((int64_t)msg->data.size() < size_bytes_) {
    msg->data.append(size_bytes_ - msg->data.size(), 'x');
  }
  pub_->publish(std::move(msg));
  if (++sent_ == count_) {
    std::printf("SENT count=%ld size_bytes=%ld\n", (long)sent_,
      (long)size_bytes_);
    std::fflush(stdout);
  }
}
PerfSub::PerfSub(const rclcpp::NodeOptions & options)
: Node("perf_sub", rclcpp::NodeOptions(options).use_intra_process_comms(true))
{
  expected_ = declare_parameter<int64_t>("count", 100);
  sub_ = create_subscription<std_msgs::msg::String>("perf_stream", 50,
    std::bind(&PerfSub::on_msg, this, std::placeholders::_1));
  std::printf("READY node=/perf_sub expected=%ld\n", (long)expected_);
  std::fflush(stdout);
}
void PerfSub::on_msg(std_msgs::msg::String::ConstSharedPtr msg)
{
  int64_t sent_ns = 0;
  if (msg->data.rfind("t=", 0) == 0) {
    sent_ns = std::stoll(msg->data.substr(2));
  }
  double latency_ms = (now_ns() - sent_ns) / 1e6;
  if (latencies_ms_.empty()) { first_at_ = std::chrono::steady_clock::now(); }
  last_at_ = std::chrono::steady_clock::now();
  latencies_ms_.push_back(latency_ms);
  if (!reported_ && (int64_t)latencies_ms_.size() >= expected_) {
    reported_ = true;
    auto sorted = latencies_ms_;
    std::sort(sorted.begin(), sorted.end());
    double mean = std::accumulate(sorted.begin(), sorted.end(), 0.0) /
      sorted.size();
    double p95 = sorted[std::min(sorted.size() - 1,
      (size_t)(sorted.size() * 0.95))];
    double span = std::chrono::duration<double>(last_at_ - first_at_).count();
    double tput = span > 0 ? sorted.size() / span : 0.0;
    std::printf("RESULT perf received=%zu mean_latency_ms=%.4f "
      "p95_latency_ms=%.4f max_latency_ms=%.4f throughput_msg_sec=%.1f\n",
      sorted.size(), mean, p95, sorted.back(), tput);
    std::fflush(stdout);
  }
}
}  // namespace ch15_adv_perf
#include <rclcpp_components/register_node_macro.hpp>
RCLCPP_COMPONENTS_REGISTER_NODE(ch15_adv_perf::PerfPub)
RCLCPP_COMPONENTS_REGISTER_NODE(ch15_adv_perf::PerfSub)

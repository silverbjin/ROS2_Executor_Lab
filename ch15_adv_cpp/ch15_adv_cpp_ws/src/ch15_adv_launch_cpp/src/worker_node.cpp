// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_launch/
//             ch15_adv_launch/worker_node.py
// 대응 관계: Worker(Node) -> 같은 이름 클래스, on_set 콜백 -> 같은 이름 메서드,
//            os._exit(3) -> std::_Exit(3). 파라미터·출력 계약 동일.
#include <chrono>
#include <cstdio>
#include <cstdlib>  // std::_Exit
#include <memory>
#include <string>
#include <vector>

#include <rcl_interfaces/msg/set_parameters_result.hpp>
#include <rclcpp/rclcpp.hpp>
#include <std_msgs/msg/string.hpp>

#include "ch15_adv_launch_cpp/rules.hpp"

namespace
{
using ch15_adv_launch_cpp::validate_gain;

class Worker : public rclcpp::Node
{
public:
  Worker()
  : Node("worker"), count_(0)
  {
    declare_parameter<double>("gain", 1.0);
    declare_parameter<double>("period_sec", 0.5);
    declare_parameter<double>("crash_after_sec", 0.0);
    // add_on_set_parameters_callback: Python 동명 메서드에 대응.
    // [문법] 반환 핸들을 멤버에 보관해야 콜백이 유지된다(수명 관리).
    //        Python은 참조를 내부에 보관해 주지만 C++은 명시적이다.
    param_cb_ = add_on_set_parameters_callback(
      [this](const std::vector<rclcpp::Parameter> & params) {
        return on_set(params);
      });
    pub_ = create_publisher<std_msgs::msg::String>("heartbeat", 10);
    const double period = get_parameter("period_sec").as_double();
    timer_ = create_wall_timer(
      std::chrono::duration_cast<std::chrono::nanoseconds>(
        std::chrono::duration<double>(period)),
      [this]() { tick(); });
    const double crash = get_parameter("crash_after_sec").as_double();
    if (crash > 0) {
      crash_timer_ = create_wall_timer(
        std::chrono::duration_cast<std::chrono::nanoseconds>(
          std::chrono::duration<double>(crash)),
        [this]() { crash_now(); });
    }
    std::printf("READY node=%s gain=%g period_sec=%g\n",
      get_fully_qualified_name(), get_parameter("gain").as_double(),
      period);
    std::fflush(stdout);
  }

private:
  // [문법] 반환형 SetParametersResult: Python 동명 메시지 객체에 대응.
  rcl_interfaces::msg::SetParametersResult on_set(
    const std::vector<rclcpp::Parameter> & params)
  {
    for (const auto & p : params) {
      if (p.get_name() == "gain") {
        const double value = p.as_double();
        // [문법] 구조적 바인딩 auto [ok, reason]: Python 튜플 언패킹
        //        ok, reason = validate_gain(...)에 대응한다(C++17).
        const auto [ok, reason] = validate_gain(value);
        std::printf("PARAM_SET name=gain value=%g accepted=%s reason=%s\n",
          value, ok ? "true" : "false", reason.c_str());
        std::fflush(stdout);
        if (!ok) {
          rcl_interfaces::msg::SetParametersResult result;
          result.successful = false;
          result.reason = reason;
          return result;
        }
      }
      if (p.get_name() == "period_sec" && p.as_double() <= 0) {
        std::printf(
          "PARAM_SET name=period_sec accepted=false "
          "reason=period must be positive\n");
        std::fflush(stdout);
        rcl_interfaces::msg::SetParametersResult result;
        result.successful = false;
        result.reason = "period must be positive";
        return result;
      }
    }
    rcl_interfaces::msg::SetParametersResult result;
    result.successful = true;
    return result;
  }

  void tick()
  {
    ++count_;
    std_msgs::msg::String msg;
    msg.data = std::string(get_fully_qualified_name()) + " " +
      std::to_string(count_);
    pub_->publish(msg);
  }

  void crash_now()
  {
    std::printf("PROCESS_EXIT node=%s reason=injected_crash\n",
      get_fully_qualified_name());
    std::fflush(stdout);
    std::_Exit(3);  // Python os._exit(3): 정리 없이 즉시 종료
  }

  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  rclcpp::TimerBase::SharedPtr crash_timer_;
  // [문법] 콜백 핸들 타입: OnSetParametersCallbackHandle의 SharedPtr.
  rclcpp::node_interfaces::OnSetParametersCallbackHandle::SharedPtr param_cb_;
  int count_;
};
}  // namespace

int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<Worker>();
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}

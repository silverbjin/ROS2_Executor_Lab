// Python 원본 대응: ch14_adv_ws/src/ch14_adv_fleet/ch14_adv_fleet/fleet_broadcaster.py
// LAB-A4: 2로봇 TF 분리 vs 이름 공유(간섭 재현).
// separated: robot1/base_link, robot2/base_link 로 이름을 나눈다.
// shared: 같은 이름을 번갈아 발행해 lookup이 오가는 간섭을 재현한다.
#include <algorithm>
#include <chrono>
#include <iostream>
#include <memory>
#include <string>
#include <utility>
#include <vector>

#include "ch14_adv_fleet/common.hpp"
#include "ch14_adv_fleet/rules.hpp"
#include "rclcpp/rclcpp.hpp"
#include "tf2_ros/static_transform_broadcaster.h"
#include "tf2_ros/transform_broadcaster.h"

namespace {

// (네임스페이스, base x) 쌍 목록. Python 튜플 리스트 ROBOTS 대응.
const std::vector<std::pair<std::string, double>> kRobots{
  {"robot1", 0.0}, {"robot2", 5.0}};

class FleetBroadcaster : public rclcpp::Node
{
public:
  FleetBroadcaster(const std::string & mode, double rate_hz)
  : Node("fleet_broadcaster"), mode_(mode), tick_(0)
  {
    static_br_ = std::make_unique<tf2_ros::StaticTransformBroadcaster>(this);
    static_br_->sendTransform(ch14_adv_fleet::make_transform(
      get_clock()->now(), "map", "odom", 0.0, 0.0, 0.0, 0.0));
    br_ = std::make_unique<tf2_ros::TransformBroadcaster>(this);
    timer_ = create_wall_timer(
      std::chrono::duration<double>(1.0 / rate_hz),
      [this]() { on_timer(); });
  }

private:
  std::vector<geometry_msgs::msg::TransformStamped> robot_transforms(
    const std::string & name_space, double base_x)
  {
    std::string prefix = mode_ == "separated" ? name_space : "";
    std::string base = ch14_adv_fleet::frame_name(prefix, "base_link");
    std::string lidar = ch14_adv_fleet::frame_name(prefix, "lidar_link");
    auto stamp = get_clock()->now();
    return {
      ch14_adv_fleet::make_transform(stamp, "odom", base, base_x, 0.0, 0.0, 0.0),
      ch14_adv_fleet::make_transform(stamp, base, lidar, 0.3, 0.0, 0.2, 0.0)};
  }

  void on_timer()
  {
    auto robots = kRobots;  // 복사본. Python list(ROBOTS)와 같은 의도
    if (tick_ % 2 == 1) {
      std::reverse(robots.begin(), robots.end());
    }
    // [문법] 구조적 바인딩 auto& [name, x]는 Python 튜플 언패킹
    // for namespace, base_x in robots: 에 해당한다(C++17).
    for (const auto & [name_space, base_x] : robots) {
      br_->sendTransform(robot_transforms(name_space, base_x));
    }
    ++tick_;
  }

  std::string mode_;
  int tick_;
  std::unique_ptr<tf2_ros::StaticTransformBroadcaster> static_br_;
  std::unique_ptr<tf2_ros::TransformBroadcaster> br_;
  rclcpp::TimerBase::SharedPtr timer_;
};

}  // namespace

int main(int argc, char ** argv)
{
  auto args = ch14_adv_fleet::parse_args(argc, argv);
  std::string mode = ch14_adv_fleet::get_string(args, "mode", "separated");
  double rate_hz = ch14_adv_fleet::get_double(args, "rate-hz", 10.0);
  rclcpp::init(argc, argv);
  auto node = std::make_shared<FleetBroadcaster>(mode, rate_hz);
  std::cout << "Ready fleet_broadcaster mode=" << mode << std::endl;
  rclcpp::spin(node);
  std::cout << "DONE fleet_broadcaster" << std::endl;
  rclcpp::shutdown();
  return 0;
}

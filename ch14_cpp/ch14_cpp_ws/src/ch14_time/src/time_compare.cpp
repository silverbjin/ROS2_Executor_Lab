// Python 원본 대응: ch14_ws/src/ch14_time/ch14_time/time_compare.py
// 측정 시점 변환과 현재 시점 변환의 차이를 잰다.
// 이동 모드 tree_broadcaster와 함께 실행한다.
#include <chrono>
#include <iostream>
#include <memory>
#include <thread>

#include "ch14_time/common.hpp"
#include "ch14_time/rules.hpp"
#include "rclcpp/rclcpp.hpp"
#include "tf2/exceptions.h"
#include "tf2_ros/buffer.h"
#include "tf2_ros/transform_listener.h"

namespace {

class TimeCompare : public rclcpp::Node
{
public:
  TimeCompare()
  : Node("time_compare"), buffer_(get_clock())
  {
  }
  void init_listener()
  {
    listener_ = std::make_shared<tf2_ros::TransformListener>(
      buffer_, shared_from_this());
  }

  // map 기준 lidar_link 원점의 x 좌표를 주어진 시점으로 조회한다.
  // [문법] tf2::TimePoint는 std::chrono 시간점 타입이다. Python
  // rclpy.time.Time() 객체에 해당하며, TimePointZero가 "최신"을 뜻한다.
  double lookup_x(const tf2::TimePoint & stamp)
  {
    auto transform = buffer_.lookupTransform(
      "map", "lidar_link", stamp, tf2::durationFromSec(2.0));
    return transform.transform.translation.x;
  }

  void spin_for(double seconds)
  {
    auto end = std::chrono::steady_clock::now() +
      std::chrono::duration<double>(seconds);
    while (std::chrono::steady_clock::now() < end) {
      rclcpp::spin_some(shared_from_this());
      std::this_thread::sleep_for(std::chrono::milliseconds(50));
    }
  }

private:
  tf2_ros::Buffer buffer_;
  std::shared_ptr<tf2_ros::TransformListener> listener_;
};

}  // namespace

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<TimeCompare>();
  node->init_listener();
  try {
    // 발견이 끝나 변환이 실제로 버퍼에 들어온 뒤에야 기준 시각을 찍는다.
    auto deadline = std::chrono::steady_clock::now() +
      std::chrono::seconds(15);
    while (true) {
      try {
        node->lookup_x(tf2::TimePointZero);
        break;
      } catch (const tf2::TransformException &) {
        if (std::chrono::steady_clock::now() > deadline) {throw;}
        node->spin_for(0.2);
      }
    }
    node->spin_for(0.5);
    rclcpp::Time stamp_past = node->get_clock()->now();
    node->spin_for(ch14_time::kWaitS);
    // rclcpp::Time -> tf2::TimePoint 변환: 나노초 카운트를 chrono로 감싼다.
    tf2::TimePoint past_point(
      std::chrono::nanoseconds(stamp_past.nanoseconds()));
    double past_x = node->lookup_x(past_point);
    double now_x = node->lookup_x(tf2::TimePointZero);
    std::cout << "PAST x=" << ch14_time::fmt_fixed(past_x, 2) << std::endl;
    std::cout << "NOW x=" << ch14_time::fmt_fixed(now_x, 2) << std::endl;
    std::cout << "DIFF=" << ch14_time::fmt_fixed(now_x - past_x, 2) << std::endl;
  } catch (const tf2::TransformException & exc) {
    std::cout << "LOOKUP_FAILED error=TransformException: " << exc.what()
              << std::endl;
  }
  rclcpp::shutdown();
  return 0;
}

// Python 원본 대응: ch14_ws/src/ch14_basic/ch14_basic/point_lookup.py
// 한 프레임의 점을 다른 프레임으로 옮긴다: lookup + 점 변환.
// 실패하면 예외로 죽지 않고 LOOKUP_FAILED로 출력해 진단을 돕는다.
#include <chrono>
#include <cmath>
#include <iostream>
#include <memory>
#include <string>
#include <thread>

#include "ch14_basic/common.hpp"
#include "ch14_basic/rules.hpp"
#include "rclcpp/rclcpp.hpp"
#include "tf2/exceptions.h"
#include "tf2_ros/buffer.h"
#include "tf2_ros/transform_listener.h"

namespace {

// TransformStamped의 병진·회전으로 2D 점을 옮긴다 (Python transform_point).
ch14_basic::Point2D transform_point(
  const geometry_msgs::msg::TransformStamped & transform, double px, double py)
{
  const auto & q = transform.transform.rotation;  // const& = 복사 없는 별명
  double yaw = 2.0 * std::atan2(q.z, q.w);
  const auto & t = transform.transform.translation;
  return ch14_basic::apply_transform({t.x, t.y, yaw}, {px, py});
}

class PointLookup : public rclcpp::Node
{
public:
  PointLookup()
  : Node("point_lookup"), buffer_(get_clock())
  {
  }
  // TransformListener는 노드의 shared_ptr가 필요해 생성 후 따로 붙인다.
  // Python에서는 __init__ 안에서 self를 바로 넘길 수 있었지만, C++에서는
  // shared_ptr가 완성된 뒤에야 shared_from_this()를 쓸 수 있다.
  void init_listener()
  {
    listener_ = std::make_shared<tf2_ros::TransformListener>(
      buffer_, shared_from_this());
  }
  tf2_ros::Buffer & buffer() { return buffer_; }  // 참조 반환: 원본을 그대로 노출

private:
  tf2_ros::Buffer buffer_;
  std::shared_ptr<tf2_ros::TransformListener> listener_;
};

}  // namespace

int main(int argc, char ** argv)
{
  auto args = ch14_basic::parse_args(argc, argv);
  std::string target = ch14_basic::get_string(args, "target", "map");
  std::string source = ch14_basic::get_string(args, "source", "lidar_link");
  double px = ch14_basic::get_double(args, "px", 2.3);
  double py = ch14_basic::get_double(args, "py", 0.0);
  double timeout = ch14_basic::get_double(args, "timeout", 5.0);
  rclcpp::init(argc, argv);
  auto node = std::make_shared<PointLookup>();
  node->init_listener();

  // 발견(discovery)이 끝나 변환이 버퍼에 들어올 시간을 준다.
  auto deadline = std::chrono::steady_clock::now() +
    std::chrono::duration<double>(timeout);
  bool found = false;
  geometry_msgs::msg::TransformStamped transform;
  std::string last_error;
  while (std::chrono::steady_clock::now() < deadline) {
    rclcpp::spin_some(node);  // Python rclpy.spin_once(timeout_sec=0.1) 대응
    // [문법] try/catch는 Python try/except와 같다. 예외 타입을 명시한다.
    try {
      transform = node->buffer().lookupTransform(
        target, source, tf2::TimePointZero,
        tf2::durationFromSec(0.5));
      found = true;
      break;
    } catch (const tf2::TransformException & exc) {
      last_error = exc.what();  // Python str(exc)에 해당
    }
    std::this_thread::sleep_for(std::chrono::milliseconds(100));
  }
  if (!found) {
    std::cout << "LOOKUP_FAILED target=" << target << " source=" << source
              << " error=TransformException: " << last_error << std::endl;
    rclcpp::shutdown();
    return 0;
  }
  ch14_basic::Point2D result = transform_point(transform, px, py);
  std::cout << "RESULT target=" << target << " source=" << source
            << " x=" << ch14_basic::fmt_fixed(result.x, 2)
            << " y=" << ch14_basic::fmt_fixed(result.y, 2) << std::endl;
  rclcpp::shutdown();
  return 0;
}

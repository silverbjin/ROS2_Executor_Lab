// Python 원본 대응: ch14_ws/src/ch14_basic/ch14_basic/tree_broadcaster.py
// TF 트리를 방송한다: map -> odom -> base_link -> lidar/camera.
// 정적 변환은 한 번만 발행해 /tf_static에 남기고, 동적 변환은 매 주기
// 새로 발행한다. 합성 데이터만 사용하며 실제 로봇과 연결되지 않는다.
#include <chrono>
#include <cmath>
#include <iostream>
#include <memory>
#include <string>
#include <vector>

#include "ch14_basic/common.hpp"
#include "ch14_basic/rules.hpp"
#include "rclcpp/rclcpp.hpp"
#include "tf2_ros/static_transform_broadcaster.h"
#include "tf2_ros/transform_broadcaster.h"

namespace {
constexpr double kMovingSpeedMps = 0.5;
}  // namespace

// [문법] class 상속: Python class TreeBroadcaster(Node): 에 해당한다.
// public 상속이라고 명시해야 부모의 public 멤버를 그대로 쓸 수 있다.
class TreeBroadcaster : public rclcpp::Node
{
public:
  // [문법] 생성자는 클래스와 같은 이름의 함수다. Python __init__에 해당.
  // 콜론 뒤의 멤버 초기화 목록(: mode_(mode), ...)은 Python의
  // self.mode = mode 대입을 생성 시점에 하는 C++ 관례다.
  // 멤버 이름 뒤 밑줄(mode_)은 Python self.mode와 구분하는 관례 표기다.
  TreeBroadcaster(const std::string & mode, double x, double y, double yaw_deg)
  : Node("tree_broadcaster"),  // Python super().__init__('tree_broadcaster')
    mode_(mode),
    fixed_pose_{x, y, yaw_deg * M_PI / 180.0},
    started_(std::chrono::steady_clock::now())
  {
    // [문법] std::make_unique<T>(...)는 힙에 객체를 만들고 소유권을
    // unique_ptr에 맡긴다. Python은 가비지 컬렉터가 수명을 관리하지만,
    // C++은 소유자를 타입으로 명시한다. unique_ptr는 소유자가 하나뿐인
    // 스마트 포인터다.
    static_br_ = std::make_unique<tf2_ros::StaticTransformBroadcaster>(this);
    // [문법] std::vector는 Python list에 해당하는 가변 길이 배열이다.
    // 중괄호로 원소를 나열해 초기화한다.
    std::vector<geometry_msgs::msg::TransformStamped> statics;
    statics.push_back(make_transform(now(), "map", "odom", 0.0, 0.0, 0.0, 0.0));
    statics.push_back(make_transform(
      now(), "base_link", "lidar_link",
      ch14_basic::kLidarOffset[0], ch14_basic::kLidarOffset[1], 0.2, 0.0));
    statics.push_back(make_transform(
      now(), "base_link", "camera_link",
      ch14_basic::kCameraOffset[0], ch14_basic::kCameraOffset[1], 0.3, 0.0));
    static_br_->sendTransform(statics);  // [문법] 포인터 접근은 . 대신 -> 를 쓴다

    br_ = std::make_unique<tf2_ros::TransformBroadcaster>(this);
    // [문법] 람다 [this]() { ... }는 Python의 콜백 함수(self.on_timer)처럼
    // 나중에 호출될 익명 함수다. [this]는 캡처 목록으로, 람다 안에서
    // 멤버에 접근할 수 있게 this 포인터를 붙잡아 둔다.
    timer_ = create_wall_timer(
      std::chrono::milliseconds(100), [this]() { on_timer(); });
  }

private:
  rclcpp::Time now() { return get_clock()->now(); }

  // 공용 헤더의 make_transform을 짧게 부르기 위한 래퍼.
  geometry_msgs::msg::TransformStamped make_transform(
    const rclcpp::Time & stamp, const std::string & parent,
    const std::string & child, double x, double y, double z, double yaw)
  {
    return ch14_basic::make_transform(stamp, parent, child, x, y, z, yaw);
  }

  void on_timer()
  {
    ch14_basic::Transform2D pose = fixed_pose_;
    if (mode_ == "moving") {
      // [문법] chrono는 시간 타입 안전 라이브러리다. Python
      // time.monotonic() 차이에 해당하는 경과 시간을 duration으로 얻는다.
      double elapsed = std::chrono::duration<double>(
        std::chrono::steady_clock::now() - started_).count();
      pose = {kMovingSpeedMps * elapsed, 0.0, 0.0};
    }
    br_->sendTransform(make_transform(
      now(), "odom", "base_link", pose.x, pose.y, 0.0, pose.yaw));
  }

  // [문법] 멤버 변수 선언부. Python은 __init__에서 self.x로 만들지만,
  // C++은 클래스 안에 타입과 함께 미리 선언해야 한다.
  std::string mode_;
  ch14_basic::Transform2D fixed_pose_;
  std::chrono::steady_clock::time_point started_;
  std::unique_ptr<tf2_ros::StaticTransformBroadcaster> static_br_;
  std::unique_ptr<tf2_ros::TransformBroadcaster> br_;
  rclcpp::TimerBase::SharedPtr timer_;  // SharedPtr = 공유 소유 스마트 포인터
};

// [문법] main 함수가 프로그램 진입점이다. Python의 if __name__ == '__main__'
// 블록에 해당하며, 반환값 int가 종료 코드다.
int main(int argc, char ** argv)
{
  auto args = ch14_basic::parse_args(argc, argv);
  std::string mode = ch14_basic::get_string(args, "mode", "fixed");
  double x = ch14_basic::get_double(args, "x", 1.0);
  double y = ch14_basic::get_double(args, "y", 2.0);
  double yaw_deg = ch14_basic::get_double(args, "yaw-deg", 90.0);
  rclcpp::init(argc, argv);  // Python rclpy.init()
  // [문법] std::make_shared는 공유 소유 객체를 만든다. rclcpp 노드는
  // 실행기(executor)와 함께 소유권을 나눠야 해서 shared_ptr가 표준이다.
  auto node = std::make_shared<TreeBroadcaster>(mode, x, y, yaw_deg);
  // [문법] std::cout << ... << '\n' 이 Python print()에 해당한다.
  // std::endl 대신 '\n' + flush로 Python flush=True와 같은 효과를 낸다.
  std::cout << "Ready tree mode=" << mode << " x=" << ch14_basic::py_float(x)
            << " y=" << ch14_basic::py_float(y)
            << " yaw_deg=" << ch14_basic::py_float(yaw_deg) << std::endl;
  rclcpp::spin(node);  // Python spin_once 반복 루프에 해당. Ctrl-C까지 돈다.
  std::cout << "DONE tree_broadcaster" << std::endl;
  rclcpp::shutdown();
  return 0;
}

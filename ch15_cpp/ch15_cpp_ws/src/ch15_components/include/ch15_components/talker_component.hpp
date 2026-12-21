// Python 원본: docs/ch15/P04/R01/ch15_ws/src/ch15_components/include/
//             ch15_components/talker_component.hpp (원래도 C++였다. 주석 보강)
// 대응 관계: Python판에는 컴포넌트 노드가 없고, 이 패키지가 Composition의
//            C++ 전용 부분이다. talker.py/listener.py와 같은 토픽(chatter)을 쓴다.
#pragma once
#include <rclcpp/rclcpp.hpp>
#include <std_msgs/msg/string.hpp>

// [문법] 네임스페이스 블록: Python 패키지 이름 공간에 대응.
namespace ch15_components
{
// [문법] 컴포넌트 클래스: 생성자가 NodeOptions를 받는 것이 규약이다.
//        Python 노드 __init__이 인자를 받지 않는 것과 다르다. 컨테이너가
//        이름·네임스페이스·파라미터를 NodeOptions로 주입한다.
class TalkerComponent : public rclcpp::Node
{
public:
  // [문법] explicit: 암시적 타입 변환을 막는다. Python에는 없는 개념으로,
  //        NodeOptions 하나짜리 생성자가 실수로 변환에 쓰이는 것을 방지한다.
  explicit TalkerComponent(const rclcpp::NodeOptions & options);

private:
  void tick();
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  int count_ = 0;  // [문법] 멤버 기본값: Python __init__의 self.count = 0
};

class ListenerComponent : public rclcpp::Node
{
public:
  explicit ListenerComponent(const rclcpp::NodeOptions & options);

private:
  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr sub_;
};
}  // namespace ch15_components

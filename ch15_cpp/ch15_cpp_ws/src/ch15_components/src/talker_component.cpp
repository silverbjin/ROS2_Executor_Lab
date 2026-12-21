// Python 원본: docs/ch15/P04/R01/ch15_ws/src/ch15_components/src/
//             talker_component.cpp (원래도 C++였다. 주석 보강)
#include "ch15_components/talker_component.hpp"

#include <chrono>
#include <cstdio>
#include <memory>
#include <string>
#include <utility>  // std::move

namespace ch15_components
{
// [문법] 생성자 정의 문법: 클래스이름::생성자(인자) : 초기화목록 { 본문 }
//        Python def __init__(self, options): super().__init__(...)에 대응.
TalkerComponent::TalkerComponent(const rclcpp::NodeOptions & options)
: Node("component_talker",
    rclcpp::NodeOptions(options).use_intra_process_comms(true))
{
  pub_ = create_publisher<std_msgs::msg::String>("chatter", 10);
  // [문법] std::bind(&클래스::메서드, this): Python self.tick에 대응.
  timer_ = create_wall_timer(std::chrono::milliseconds(200),
    std::bind(&TalkerComponent::tick, this));
  std::printf("READY node=component_talker\n");
  std::fflush(stdout);
}

void TalkerComponent::tick()
{
  // [문법] std::make_unique<T>(): 소유권이 하나뿐인 스마트 포인터 생성.
  //        intra-process 통신에서는 이 포인터를 그대로 넘겨 복사를 피한다
  //        (제로 카피). Python 객체 전달과 달리 소유권 이동이 명시적이다.
  auto msg = std::make_unique<std_msgs::msg::String>();
  msg->data = "component " + std::to_string(++count_);
  // [문법] std::move: 소유권을 발행자에게 넘긴다. 이후 msg는 비어 있다.
  //        Python에는 없는 개념으로, 복사 대신 이동으로 비용을 줄인다.
  pub_->publish(std::move(msg));
}

ListenerComponent::ListenerComponent(const rclcpp::NodeOptions & options)
: Node("component_listener",
    rclcpp::NodeOptions(options).use_intra_process_comms(true))
{
  sub_ = create_subscription<std_msgs::msg::String>("chatter", 10,
    // [문법] 람다 캡처 []: 외부 변수를 쓰지 않는다는 표시.
    //        Python lambda msg: print(...)에 대응한다.
    [](std_msgs::msg::String::ConstSharedPtr msg) {
      std::printf("RECEIVED data=%s\n", msg->data.c_str());
      std::fflush(stdout);
    });
  std::printf("READY node=component_listener\n");
  std::fflush(stdout);
}
}  // namespace ch15_components

#include <rclcpp_components/register_node_macro.hpp>
// [문법] 매크로: 컴파일 전에 코드로 펼쳐지는 등록 지시자.
//        Python 데코레이터(@register)와 비슷한 역할이지만 전처리 단계에서 동작한다.
RCLCPP_COMPONENTS_REGISTER_NODE(ch15_components::TalkerComponent)
RCLCPP_COMPONENTS_REGISTER_NODE(ch15_components::ListenerComponent)

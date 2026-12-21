// Python 원본: docs/ch15/P04/R01/ch15_ws/src/ch15_basic/ch15_basic/talker.py
// 대응 관계: Talker(Node) 클래스 -> Talker : public rclcpp::Node,
//            tick() 메서드 -> tick(), main() -> main().
// 출력 계약(READY ...), 파라미터(message_prefix, period_sec), 토픽(chatter)은 동일하다.
// [문법] rclcpp 헤더: Python의 import rclpy / from rclpy.node import Node에 대응.
#include <rclcpp/rclcpp.hpp>
#include <std_msgs/msg/string.hpp>
#include <chrono>   // 시간 단위 타입. Python float 초 대신 타입으로 표현한다.
#include <cstdio>   // std::printf: Python print(flush=True) 출력 계약 유지용.
#include <string>

namespace
{
// [문법] 클래스 상속: class Talker : public rclcpp::Node
//        Python의 class Talker(Node): 에 대응한다. public 상속이어야
//        부모의 공개 메서드를 그대로 쓸 수 있다.
class Talker : public rclcpp::Node
{
public:  // [문법] 접근 지정자: Python에는 없고 이름 관례(_x)로 대신한다.
  // [문법] 생성자: Python __init__에 대응. 멤버 초기화 목록(: Node("talker"))은
  //        Python super().__init__("talker")에 대응하며 본문보다 먼저 실행된다.
  Talker()
  : Node("talker"), count_(0)
  {
    // declare_parameter<T>: Python declare_parameter와 같지만 타입을
    // 템플릿 인자(<std::string>)로 명시한다. 반환값이 곧 파라미터 값이다.
    prefix_ = declare_parameter<std::string>("message_prefix", "hello");
    const double period = declare_parameter<double>("period_sec", 0.5);
    // [문법] 템플릿 함수 create_publisher<메시지타입>: Python은 타입 객체를
    //        인자로 넘기지만(create_publisher(String, ...)), C++은 <...>로 준다.
    pub_ = create_publisher<std_msgs::msg::String>("chatter", 10);
    // create_wall_timer(주기, 콜백): Python create_timer(period, self.tick).
    // [문법] 람다 [this]() { ... }: 이름 없는 함수. Python lambda에 대응하되
    //        본문을 여러 줄 쓸 수 있고 [this]로 멤버 접근을 캡처한다.
    //        Python의 self.tick 바운드 메서드 전달과 같은 역할이다.
    timer_ = create_wall_timer(
      std::chrono::duration_cast<std::chrono::nanoseconds>(
        std::chrono::duration<double>(period)),
      [this]() { tick(); });
    std::printf("READY node=talker prefix=%s period=%g\n",
      prefix_.c_str(), period);  // c_str(): std::string -> C 문자열 포인터
    std::fflush(stdout);
  }

private:
  void tick()
  {
    // [문법] 전위 증가 ++count_: 값을 먼저 올리고 쓴다. Python count += 1 후 사용.
    ++count_;
    std_msgs::msg::String msg;  // 스택 객체. Python String() 생성에 대응.
    // std::to_string: Python str(count) / f-string 변환에 대응.
    msg.data = prefix_ + " " + std::to_string(count_);
    pub_->publish(msg);  // [문법] -> : 포인터(shared_ptr) 너머 멤버 접근.
  }

  // [문법] 멤버 변수 선언: Python은 __init__에서 self.x로 만들지만,
  //        C++은 클래스 안에 타입과 함께 미리 선언해야 한다.
  // [문법] SharedPtr: 참조 카운트로 수명을 관리하는 스마트 포인터.
  //        Python 객체 참조와 비슷하게 마지막 참조가 사라지면 소멸한다.
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  std::string prefix_;
  int count_;  // [문법] int: 고정 크기 정수. Python int는 임의 정밀도다.
};
}  // namespace

// [문법] main(argc, argv): 프로그램 진입점. Python if __name__ == "__main__"에 대응.
//        반환 int가 프로세스 종료 코드다(Python sys.exit 코드).
int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);  // Python rclpy.init(args=args)
  // [문법] std::make_shared<T>(): 힙에 객체를 만들고 shared_ptr로 감싼다.
  //        Python node = Talker()의 참조 의미와 가장 가깝다.
  auto node = std::make_shared<Talker>();
  rclcpp::spin(node);  // Python rclpy.spin(node): 콜백 실행 루프
  rclcpp::shutdown();  // Python rclpy.shutdown()
  return 0;
}

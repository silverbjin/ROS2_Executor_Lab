// =====================================================================
// CH16 본편 C++판 — marker_publisher.cpp (D-02 Marker 발행)
// Python 원본: docs/ch16/P04/R01/ch16_ws/src/ch16_basic/ch16_basic/marker_publisher.py
// TODO-1(학생): 기본 scale이 0.0이라 RViz2에서 보이지 않는다(F-02).
// frame_id "map", scale>0, alpha>0, 적절한 lifetime으로 고쳐라.
// 파라미터로 표시 조건을 하나씩 주입해 실험 E-02를 수행한다.
// 힌트(TODO-1): 화면 표시 문제와 발행 문제를 먼저 분리하라. 토픽으로 나가는 필드를 직접 확인하고, 표시 조건을 한 번에 하나씩만 바꿔 어느 기본값이 표시를 막는지 좁혀 가라.
// 관련 슬라이드: 본편 S-14 「Marker 발행 — 계산 결과를 토픽으로 내보냅니다」, S-15 「마커가 안 보이는 조건 다섯 가지」, S-31 「마커가 안 보일 때 — 조건 순서로 좁힙니다」
// =====================================================================
#include <chrono>
#include <cmath>
#include <cstdio>
#include <memory>
#include <string>

#include "rclcpp/rclcpp.hpp"
#include "visualization_msgs/msg/marker.hpp"

class MarkerPublisher : public rclcpp::Node {
 public:
  MarkerPublisher() : Node("marker_publisher") {
    declare_parameter("frame_id", "map");
    declare_parameter("scale", 0.0);  // TODO-1: 보이지 않는 기본값
    declare_parameter("alpha", 1.0);
    declare_parameter("lifetime_sec", 0.0);
    declare_parameter("reliability", "reliable");
    declare_parameter("rate_hz", 2.0);
    const std::string reliability =
        get_parameter("reliability").as_string();
    // [문법] 삼항 연산자 조건 ? 참값 : 거짓값 — Python의
    // A if 조건 else B 대응. QoSProfile은 Python판과 같은 구조다.
    rclcpp::QoS qos(10);
    qos.reliability(reliability == "best_effort"
                        ? rclcpp::ReliabilityPolicy::BestEffort
                        : rclcpp::ReliabilityPolicy::Reliable);
    pub_ = create_publisher<visualization_msgs::msg::Marker>(
        "obstacle_marker", qos);
    const double rate = get_parameter("rate_hz").as_double();
    timer_ = create_wall_timer(std::chrono::duration<double>(1.0 / rate),
                               [this]() { on_timer(); });
    std::printf("READY node=marker_publisher\n");
    std::fflush(stdout);
  }

  ~MarkerPublisher() override {
    std::printf("DONE node=marker_publisher\n");
    std::fflush(stdout);
  }

 private:
  void on_timer() {
    // 파라미터를 매 tick 다시 읽어 실행 중 변경을 반영한다(Python판 동일).
    const std::string frame_id = get_parameter("frame_id").as_string();
    const double scale = get_parameter("scale").as_double();
    const double alpha = get_parameter("alpha").as_double();
    const double lifetime = get_parameter("lifetime_sec").as_double();

    visualization_msgs::msg::Marker marker;
    marker.header.frame_id = frame_id;
    marker.header.stamp = now();  // Python get_clock().now().to_msg() 대응.
    marker.ns = "obstacle";
    marker.id = 1;
    // [문법] 상수는 Marker::CUBE처럼 타입 이름으로 접근한다.
    // Python Marker.CUBE 대응.
    marker.type = visualization_msgs::msg::Marker::CUBE;
    marker.action = visualization_msgs::msg::Marker::ADD;
    marker.pose.position.x = 2.3;
    marker.pose.position.y = 0.0;
    marker.pose.position.z = 0.5;
    marker.pose.orientation.w = 1.0;
    marker.scale.x = scale;
    marker.scale.y = scale;
    marker.scale.z = scale;
    marker.color.r = 1.0f;  // [문법] f 접미사는 float 리터럴.
    marker.color.g = 0.2f;  // color 필드는 float32라 double을 넣으면
    marker.color.b = 0.2f;  // 축소 변환 경고가 날 수 있다.
    marker.color.a = static_cast<float>(alpha);
    // [문법] static_cast<int>(x)는 명시적 타입 변환. Python int(x) 대응.
    marker.lifetime.sec = static_cast<int32_t>(lifetime);
    marker.lifetime.nanosec =
        static_cast<uint32_t>((lifetime - static_cast<int>(lifetime)) * 1e9);
    pub_->publish(marker);
    std::printf("MARKER_PUBLISHED frame=%s scale=%g alpha=%g lifetime=%g\n",
                frame_id.c_str(), scale, alpha, lifetime);
    std::fflush(stdout);
  }

  rclcpp::Publisher<visualization_msgs::msg::Marker>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
};

int main(int argc, char* argv[]) {
  rclcpp::init(argc, argv);
  auto node = std::make_shared<MarkerPublisher>();
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}

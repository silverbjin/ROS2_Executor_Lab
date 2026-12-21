// =====================================================================
// CH16 심화 C++판 — marker_array_pub.cpp (관찰 설계 LAB-A3)
// Python 원본: docs/ch16/ADV/R01/ch16_adv_ws/src/ch16_adv_observe/ch16_adv_observe/marker_array_pub.py
// MarkerArray 3개 + 진단 상태 토픽을 함께 발행한다.
// =====================================================================
#include <chrono>
#include <cstdio>
#include <memory>

#include "diagnostic_msgs/msg/diagnostic_array.hpp"
#include "diagnostic_msgs/msg/diagnostic_status.hpp"
#include "rclcpp/rclcpp.hpp"
#include "visualization_msgs/msg/marker.hpp"
#include "visualization_msgs/msg/marker_array.hpp"

class MarkerArrayPub : public rclcpp::Node {
 public:
  MarkerArrayPub() : Node("marker_array_pub") {
    marker_pub_ =
        create_publisher<visualization_msgs::msg::MarkerArray>(
            "obstacle_markers", 10);
    diag_pub_ = create_publisher<diagnostic_msgs::msg::DiagnosticArray>(
        "diagnostics", 10);
    timer_ = create_wall_timer(std::chrono::milliseconds(500),
                               [this]() { tick(); });
    std::printf("READY marker_array_pub\n");
    std::fflush(stdout);
  }

  ~MarkerArrayPub() override {
    std::printf("DONE marker_array_pub\n");
    std::fflush(stdout);
  }

 private:
  void tick() {
    const auto stamp = now();
    visualization_msgs::msg::MarkerArray array;
    // [문법] 고전 for문: 초기화; 조건; 증감. Python range(3) 대응.
    for (int i = 0; i < 3; ++i) {
      visualization_msgs::msg::Marker m;
      m.header.frame_id = "map";
      m.header.stamp = stamp;
      m.ns = "obstacles";
      m.id = i;
      m.type = visualization_msgs::msg::Marker::SPHERE;
      m.action = visualization_msgs::msg::Marker::ADD;
      m.pose.position.x = 1.0 + i;      // int가 double로 승격된다.
      m.pose.position.y = 0.5 * i;
      m.pose.orientation.w = 1.0;
      m.scale.x = m.scale.y = m.scale.z = 0.3;
      m.color.r = 1.0f;
      m.color.g = 0.2f;
      m.color.b = 0.2f;
      m.color.a = 1.0f;
      array.markers.push_back(m);  // Python markers.append(m) 대응.
    }
    marker_pub_->publish(array);

    diagnostic_msgs::msg::DiagnosticArray diag;
    diag.header.stamp = stamp;
    diagnostic_msgs::msg::DiagnosticStatus status;
    status.level = diagnostic_msgs::msg::DiagnosticStatus::OK;
    status.name = "ch16_adv_observe";
    status.message = "markers=3 frame=map";
    diag.status.push_back(status);
    diag_pub_->publish(diag);
  }

  rclcpp::Publisher<visualization_msgs::msg::MarkerArray>::SharedPtr
      marker_pub_;
  rclcpp::Publisher<diagnostic_msgs::msg::DiagnosticArray>::SharedPtr
      diag_pub_;
  rclcpp::TimerBase::SharedPtr timer_;
};

int main(int argc, char* argv[]) {
  rclcpp::init(argc, argv);
  auto node = std::make_shared<MarkerArrayPub>();
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}

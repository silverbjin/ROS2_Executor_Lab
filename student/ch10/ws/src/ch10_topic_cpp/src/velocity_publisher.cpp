#include <chrono>
#include <cstdlib>
#include <cstdio>
#include <fstream>
#include <stdexcept>
#include <string>
#include <unistd.h>
#include <time.h>
#include <rclcpp/rclcpp.hpp>
#include <geometry_msgs/msg/twist.hpp>
using namespace std::chrono_literals;
class VelocityPublisherCpp : public rclcpp::Node {
  using Twist = geometry_msgs::msg::Twist;
  rclcpp::Publisher<Twist>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  std::ofstream trace_;
  std::string run_id_;
public:
  VelocityPublisherCpp() : Node("velocity_publisher_cpp") {
    const std::string topic = "/ch10/lesson/cmd_vel";
    const char *domain = std::getenv("ROS_DOMAIN_ID"), *range = std::getenv("ROS_AUTOMATIC_DISCOVERY_RANGE");
    if (!domain || std::string(domain)!="94" || !range || std::string(range)!="LOCALHOST" ||
        get_node_topics_interface()->resolve_topic_name(topic, false)!=topic ||
        get_parameter("use_sim_time").as_bool()) throw std::runtime_error("Unsafe lesson configuration");
    if (const char *p = std::getenv("CH10_TRACE")) {
      if (std::ifstream(p).good()) throw std::runtime_error("Trace exists");
      trace_.open(p);
      if (!trace_) throw std::runtime_error("Trace open failed");
    }
    run_id_=std::getenv("CH10_RUN_ID") ? std::getenv("CH10_RUN_ID") : "manual";
    if (run_id_.find_first_not_of("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-")!=std::string::npos)
      throw std::runtime_error("Invalid run ID");
    pub_=create_publisher<Twist>(topic,10);
    timer_=create_wall_timer(50ms,[this]{tick();});
    RCLCPP_INFO(get_logger(),"Publisher started: 20 Hz target");
  }
  void tick() {
    Twist msg;
    msg.linear.x=0.2;
    msg.angular.z=0.1;
    pub_->publish(msg);
    if (trace_.is_open()) {
      timespec ts{};
      if (clock_gettime(CLOCK_MONOTONIC,&ts)!=0) throw std::runtime_error("clock failure");
      auto ns=static_cast<long long>(ts.tv_sec)*1000000000LL+ts.tv_nsec;
      trace_ << "{\"schema\":1,\"run_id\":\"" << run_id_ << "\",\"role\":\"velocity_cpp\",\"pid\":" << getpid()
             << ",\"event\":\"publish_after\",\"ns\":" << ns << ",\"linear\":[0.2,0,0],\"angular\":[0,0,0.1]}\n" << std::flush;
    }
  }
};
int main(int argc,char **argv) {
  rclcpp::init(argc,argv);
  try { rclcpp::spin(std::make_shared<VelocityPublisherCpp>()); }
  catch (const std::exception &e) { fprintf(stderr,"%s\n",e.what()); rclcpp::shutdown(); return 1; }
  rclcpp::shutdown();
  return 0;
}

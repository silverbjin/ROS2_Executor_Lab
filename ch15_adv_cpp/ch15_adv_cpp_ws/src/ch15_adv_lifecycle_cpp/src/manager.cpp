// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_lifecycle/
//             ch15_adv_lifecycle/manager.py
// 대응 관계: Manager(Node) -> 같은 이름 클래스, argparse -> 수동 인자 파싱,
//            call_async+spin_until_future_complete -> async_send_request +
//            spin_until_future_complete. 출력 계약(ORDER_CHECK/TRANSITION/
//            RESULT ...)은 Python판과 동일하다.
#include <chrono>
#include <cstdio>
#include <map>
#include <memory>
#include <string>
#include <vector>

#include <lifecycle_msgs/msg/transition.hpp>
#include <lifecycle_msgs/srv/change_state.hpp>
#include <lifecycle_msgs/srv/get_state.hpp>
#include <rclcpp/rclcpp.hpp>

#include "ch15_adv_lifecycle_cpp/rules.hpp"

namespace
{
using namespace ch15_adv_lifecycle_cpp;
// [문법] using 별칭으로 서비스 타입 이름을 줄인다.
//        Python from lifecycle_msgs.srv import ChangeState 에 대응.
using ChangeState = lifecycle_msgs::srv::ChangeState;
using GetState = lifecycle_msgs::srv::GetState;

// [문법] std::map 상수 표: Python dict TRANSITIONS에 대응.
const std::map<std::string, uint8_t> TRANSITIONS = {
  {"configure", lifecycle_msgs::msg::Transition::TRANSITION_CONFIGURE},
  {"cleanup", lifecycle_msgs::msg::Transition::TRANSITION_CLEANUP},
  {"activate", lifecycle_msgs::msg::Transition::TRANSITION_ACTIVATE},
  {"deactivate", lifecycle_msgs::msg::Transition::TRANSITION_DEACTIVATE},
};

// Python dict를 출력하던 states={...} 형식을 재현하는 헬퍼.
std::string format_states(const std::map<std::string, std::string> & states)
{
  std::string out = "{";
  bool first = true;
  for (const auto & kv : states) {
    if (!first) { out += ", "; }
    first = false;
    out += "'" + kv.first + "': '" + kv.second + "'";
  }
  return out + "}";
}

std::string join(const std::vector<std::string> & items)
{
  std::string out;
  for (std::size_t i = 0; i < items.size(); ++i) {
    if (i > 0) { out += ","; }
    out += items[i];
  }
  return out;
}

class Manager : public rclcpp::Node
{
public:
  // [문법] explicit + 값 전달 후 std::move: Python self.nodes = nodes에 대응.
  //        move는 벡터 내부 버퍼 소유권을 넘겨 복사를 피한다.
  explicit Manager(std::vector<std::string> nodes)
  : Node("lifecycle_manager"), nodes_(std::move(nodes))
  {
    for (const auto & n : nodes_) {
      // create_client<서비스타입>: Python create_client(ChangeState, ...) 대응.
      change_[n] = create_client<ChangeState>("/" + n + "/change_state");
      get_[n] = create_client<GetState>("/" + n + "/get_state");
    }
  }

  bool wait_all()
  {
    bool ok = true;
    for (const auto & n : nodes_) {
      ok = change_[n]->wait_for_service(std::chrono::seconds(15)) && ok;
    }
    return ok;
  }

  bool call_change(const std::string & name, const std::string & transition)
  {
    // [문법] std::make_shared<요청타입>: Python ChangeState.Request()에 대응.
    auto req = std::make_shared<ChangeState::Request>();
    req->transition.id = TRANSITIONS.at(transition);  // .at: dict[key] 조회
    // async_send_request: Python call_async에 대응. future를 돌려준다.
    auto fut = change_[name]->async_send_request(req);
    // spin_until_future_complete: Python 동명 함수와 같은 역할.
    const auto rc = rclcpp::spin_until_future_complete(
      get_node_base_interface(), fut, std::chrono::seconds(10));
    const bool ok = rc == rclcpp::FutureReturnCode::SUCCESS &&
      fut.get()->success;
    std::printf("TRANSITION node=%s transition=%s ok=%s\n",
      name.c_str(), transition.c_str(), ok ? "true" : "false");
    std::fflush(stdout);
    return ok;
  }

  std::string state(const std::string & name)
  {
    auto req = std::make_shared<GetState::Request>();
    auto fut = get_[name]->async_send_request(req);
    const auto rc = rclcpp::spin_until_future_complete(
      get_node_base_interface(), fut, std::chrono::seconds(10));
    if (rc == rclcpp::FutureReturnCode::SUCCESS) {
      return fut.get()->current_state.label;
    }
    return "unknown";
  }

  std::map<std::string, std::string> states()
  {
    std::map<std::string, std::string> out;
    for (const auto & n : nodes_) { out[n] = state(n); }
    return out;
  }

  std::vector<std::string> rollback(
    const std::vector<std::string> & configured,
    const std::vector<std::string> & activated)
  {
    std::vector<std::string> rolled;
    for (auto it = activated.rbegin(); it != activated.rend(); ++it) {
      if (call_change(*it, "deactivate")) { rolled.push_back(*it); }
    }
    for (auto it = configured.rbegin(); it != configured.rend(); ++it) {
      call_change(*it, "cleanup");
    }
    return rolled;
  }

  bool bringup()
  {
    std::vector<std::string> configured, activated;
    for (const auto & n : nodes_) {
      if (!call_change(n, "configure")) {
        rollback(configured, activated);
        const auto st = states();
        std::printf(
          "RESULT mode=bringup ok=false failed=%s rolled_back=%s "
          "states=%s verdict=%s\n", n.c_str(),
          configured.empty() ? "none" : join(configured).c_str(),
          format_states(st).c_str(), classify_states(st).c_str());
        std::fflush(stdout);
        return false;
      }
      configured.push_back(n);
    }
    for (const auto & n : nodes_) {
      if (!call_change(n, "activate")) {
        rollback(configured, activated);
        const auto st = states();
        std::printf(
          "RESULT mode=bringup ok=false failed=%s rolled_back=%s "
          "states=%s verdict=%s\n", n.c_str(), join(configured).c_str(),
          format_states(st).c_str(), classify_states(st).c_str());
        std::fflush(stdout);
        return false;
      }
      activated.push_back(n);
    }
    const auto st = states();
    std::printf("RESULT mode=bringup ok=true order=%s states=%s verdict=%s\n",
      join(nodes_).c_str(), format_states(st).c_str(),
      classify_states(st).c_str());
    std::fflush(stdout);
    return classify_states(st) == "ALL_ACTIVE";
  }

  bool shutdown()
  {
    bool ok = true;
    for (auto it = nodes_.rbegin(); it != nodes_.rend(); ++it) {
      if (state(*it) == "active") {
        ok = call_change(*it, "deactivate") && ok;
      }
    }
    for (auto it = nodes_.rbegin(); it != nodes_.rend(); ++it) {
      if (state(*it) == "inactive") {
        ok = call_change(*it, "cleanup") && ok;
      }
    }
    const auto st = states();
    std::printf("RESULT mode=shutdown ok=%s states=%s verdict=%s\n",
      ok ? "true" : "false", format_states(st).c_str(),
      classify_states(st).c_str());
    std::fflush(stdout);
    return ok;
  }

private:
  std::vector<std::string> nodes_;
  // [문법] map<string, Client<...>::SharedPtr>: Python dict[str, client] 대응.
  std::map<std::string, rclcpp::Client<ChangeState>::SharedPtr> change_;
  std::map<std::string, rclcpp::Client<GetState>::SharedPtr> get_;
};

std::vector<std::string> split_csv(const std::string & text)
{
  std::vector<std::string> out;
  std::size_t start = 0;
  while (start <= text.size()) {
    const auto pos = text.find(',', start);
    const auto token = text.substr(start,
      pos == std::string::npos ? std::string::npos : pos - start);
    if (!token.empty()) { out.push_back(token); }
    if (pos == std::string::npos) { break; }
    start = pos + 1;
  }
  return out;
}
}  // namespace

int main(int argc, char * argv[])
{
  // [문법] 수동 인자 파싱: Python argparse에 대응하는 최소 구현.
  //        --ros-args 이후는 rclcpp가 소비하므로 여기서 건너뛴다.
  std::string nodes_arg = "sensor,perception,planner,controller";
  std::string mode = "bringup";
  std::vector<char *> ros_argv;
  ros_argv.push_back(argv[0]);
  bool in_ros_args = false;
  for (int i = 1; i < argc; ++i) {
    const std::string arg = argv[i];
    if (arg == "--ros-args") { in_ros_args = true; }
    if (in_ros_args) { ros_argv.push_back(argv[i]); continue; }
    if (arg == "--nodes" && i + 1 < argc) { nodes_arg = argv[++i]; }
    else if (arg == "--mode" && i + 1 < argc) { mode = argv[++i]; }
  }
  const auto nodes = split_csv(nodes_arg);
  const auto violations = check_order(nodes);
  std::string vtext = "[";
  for (std::size_t i = 0; i < violations.size(); ++i) {
    if (i > 0) { vtext += ", "; }
    vtext += "'" + violations[i] + "'";
  }
  vtext += "]";
  std::printf("ORDER_CHECK nodes=%s violations=%zu %s\n",
    nodes_arg.c_str(), violations.size(), vtext.c_str());
  std::fflush(stdout);

  rclcpp::init(static_cast<int>(ros_argv.size()), ros_argv.data());
  auto mgr = std::make_shared<Manager>(nodes);
  int rc = 2;
  if (!mgr->wait_all()) {
    std::printf("RESULT ok=false reason=service_unavailable\n");
    std::fflush(stdout);
  } else {
    const bool ok = mode == "bringup" ? mgr->bringup() : mgr->shutdown();
    rc = ok ? 0 : 2;
  }
  rclcpp::shutdown();
  return rc;
}

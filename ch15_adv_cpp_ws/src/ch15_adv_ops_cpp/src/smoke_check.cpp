// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_ops/
//             ch15_adv_ops/smoke_check.py
// 대응 관계: Node("smoke_check") + get_node_names_and_namespaces 폴링 동일.
//            출력 계약(SMOKE verdict=...) 동일.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <memory>
#include <set>
#include <string>
#include <vector>

#include <rclcpp/rclcpp.hpp>

#include "ch15_adv_ops_cpp/rules.hpp"

namespace
{
// [문법] 수동 인자 파싱 헬퍼: Python argparse의 --이름 값 형태만 처리한다.
std::string arg_value(int argc, char * argv[], const std::string & name,
  const std::string & fallback = "")
{
  for (int i = 1; i + 1 < argc; ++i) {
    if (name == argv[i]) { return argv[i + 1]; }
  }
  return fallback;
}
}  // namespace

int main(int argc, char * argv[])
{
  const std::string expect_arg = arg_value(argc, argv, "--expect");
  const double timeout = std::stod(arg_value(argc, argv, "--timeout", "10.0"));
  std::vector<std::string> expected;
  std::size_t start = 0;
  while (start <= expect_arg.size()) {
    const auto pos = expect_arg.find(',', start);
    auto token = expect_arg.substr(start,
      pos == std::string::npos ? std::string::npos : pos - start);
    // Python n.strip().lstrip("/")에 대응하는 앞 슬래시 제거.
    while (!token.empty() && token.front() == '/') { token.erase(token.begin()); }
    if (!token.empty()) { expected.push_back(token); }
    if (pos == std::string::npos) { break; }
    start = pos + 1;
  }
  // --ros-args 이후만 rclcpp에 넘긴다(Python parse_known_args에 대응).
  std::vector<char *> ros_argv{argv[0]};
  bool in_ros_args = false;
  for (int i = 1; i < argc; ++i) {
    if (std::string(argv[i]) == "--ros-args") { in_ros_args = true; }
    if (in_ros_args) { ros_argv.push_back(argv[i]); }
  }
  rclcpp::init(static_cast<int>(ros_argv.size()), ros_argv.data());
  auto node = std::make_shared<rclcpp::Node>("smoke_check");
  std::set<std::string> present;
  const auto end = std::chrono::steady_clock::now() +
    std::chrono::duration_cast<std::chrono::steady_clock::duration>(
      std::chrono::duration<double>(timeout));
  while (std::chrono::steady_clock::now() < end) {
    rclcpp::spin_some(node);
    present.clear();
    // get_node_names_and_namespaces: Python 동명 메서드에 대응.
    // C++에서는 노드 그래프 인터페이스를 거쳐 호출하며,
    // 반환은 이름 -> 네임스페이스 목록 map이다.
    for (const auto & [name, namespaces] :
      node->get_node_graph_interface()->get_node_names_and_namespaces())
    {
      (void)namespaces;
      present.insert(name);
    }
    const bool all = std::all_of(expected.begin(), expected.end(),
      [&present](const std::string & n) { return present.count(n) > 0; });
    if (all) { break; }
    rclcpp::sleep_for(std::chrono::milliseconds(300));
  }
  const std::vector<std::string> present_list(present.begin(), present.end());
  const auto [verdict, missing] =
    ch15_adv_ops_cpp::smoke_verdict(expected, present_list);
  auto fmt = [](const std::vector<std::string> & items) {
    std::string out = "[";
    for (std::size_t i = 0; i < items.size(); ++i) {
      if (i > 0) { out += ", "; }
      out += "'" + items[i] + "'";
    }
    return out + "]";
  };
  std::printf("SMOKE verdict=%s expected=%s present=%s missing=%s\n",
    verdict.c_str(), fmt(expected).c_str(), fmt(present_list).c_str(),
    fmt(missing).c_str());
  std::fflush(stdout);
  rclcpp::shutdown();
  return verdict == "PASS" ? 0 : 2;
}

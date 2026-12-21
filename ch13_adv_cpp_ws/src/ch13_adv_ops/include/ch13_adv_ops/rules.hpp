// Python 원본 대응: ch13_adv_ws/src/ch13_adv_ops/ch13_adv_ops/rules.py
// QoS 이벤트 분류와 토픽 설계 리뷰 규칙 (ROS 독립).
#pragma once

#include <cctype>
#include <string>
#include <utility>
#include <vector>

namespace ch13_adv_ops {

// 이벤트 종류 -> 1차 조치. Python EVENT_ACTIONS dict 대응.
inline const std::vector<std::pair<std::string, std::string>> &
event_actions()
{
  static const std::vector<std::pair<std::string, std::string>> kActions{
    {"incompatible_qos", "발행·구독 QoS 호환성 확인 (RxO)"},
    {"deadline_missed", "발행자 침묵·주기 저하 확인"},
    {"liveliness_changed", "발행자 생존·lease 확인"},
    {"message_lost", "손실 구간·depth·처리 지연 확인"},
  };
  return kActions;
}

// Python EVENT_ACTIONS[kind] 조회 대응. 없는 종류면 빈 문자열.
inline std::string event_action(const std::string & kind)
{
  for (const auto & entry : event_actions()) {
    if (entry.first == kind) {
      return entry.second;
    }
  }
  return "";
}

// 토픽 설계표 한 행. Python _topic()이 만들던 dict 대응.
// [문법] 멤버 기본값(= "keep_last" 등)은 Python 함수의 기본 인자와
// 같은 역할이다. 행을 만들 때 바뀐 필드만 지정하면 된다.
struct TopicSpec {
  std::string name;
  std::string pub_reliability;
  std::string sub_reliability;
  std::string history = "keep_last";
  int depth = 10;
  int deadline_ms = 0;
  bool safety = false;
  std::string durability = "volatile";
  bool late_joiner = false;
};

// 위험이 주입된 설계표 (LAB-A8). Python risky_table() 대응.
inline std::vector<TopicSpec> risky_table()
{
  std::vector<TopicSpec> table;
  // [문법] 구조체 멤버를 이름으로 지정하는 C++20 지정 초기화는
  // C++17에서 쓸 수 없어, 행마다 변수로 만들고 필드를 채운다.
  TopicSpec camera;
  camera.name = "/Camera/Image";
  camera.pub_reliability = "best_effort";
  camera.sub_reliability = "reliable";
  camera.depth = 50;
  table.push_back(camera);

  TopicSpec cmd_vel;
  cmd_vel.name = "/cmd_vel";
  cmd_vel.pub_reliability = "reliable";
  cmd_vel.sub_reliability = "reliable";
  cmd_vel.safety = true;
  table.push_back(cmd_vel);

  TopicSpec map;
  map.name = "/map";
  map.pub_reliability = "reliable";
  map.sub_reliability = "reliable";
  map.durability = "volatile";
  map.late_joiner = true;
  table.push_back(map);

  TopicSpec scan;
  scan.name = "/scan";
  scan.pub_reliability = "best_effort";
  scan.sub_reliability = "best_effort";
  scan.history = "keep_all";
  table.push_back(scan);

  TopicSpec odom;
  odom.name = "/odom";
  odom.pub_reliability = "reliable";
  odom.sub_reliability = "reliable";
  odom.depth = 1000;
  table.push_back(odom);
  return table;
}

// Python fixed_table() 대응.
inline std::vector<TopicSpec> fixed_table()
{
  std::vector<TopicSpec> table;
  TopicSpec camera;
  camera.name = "/camera/image";
  camera.pub_reliability = "best_effort";
  camera.sub_reliability = "best_effort";
  camera.depth = 1;
  table.push_back(camera);

  TopicSpec cmd_vel;
  cmd_vel.name = "/cmd_vel";
  cmd_vel.pub_reliability = "reliable";
  cmd_vel.sub_reliability = "reliable";
  cmd_vel.safety = true;
  cmd_vel.deadline_ms = 150;
  table.push_back(cmd_vel);

  TopicSpec map;
  map.name = "/map";
  map.pub_reliability = "reliable";
  map.sub_reliability = "reliable";
  map.durability = "transient_local";
  map.late_joiner = true;
  table.push_back(map);

  TopicSpec scan;
  scan.name = "/scan";
  scan.pub_reliability = "best_effort";
  scan.sub_reliability = "best_effort";
  scan.depth = 5;
  table.push_back(scan);

  TopicSpec odom;
  odom.name = "/odom";
  odom.pub_reliability = "reliable";
  odom.sub_reliability = "reliable";
  odom.depth = 10;
  table.push_back(odom);
  return table;
}

// 설계표를 리뷰 규칙으로 검사해 위반 코드 목록을 돌려준다. Python review() 대응.
inline std::vector<std::string> review(const std::vector<TopicSpec> & table)
{
  std::vector<std::string> violations;
  for (const auto & topic : table) {
    const std::string & name = topic.name;
    // Python name != name.lower() 대응: 대문자가 하나라도 있으면 위반.
    bool has_upper = false;
    for (char c : name) {
      if (std::isupper(static_cast<unsigned char>(c))) {
        has_upper = true;
      }
    }
    if (has_upper) {
      violations.push_back("NAME:" + name);
    }
    if (topic.pub_reliability == "best_effort" &&
      topic.sub_reliability == "reliable")
    {
      violations.push_back("RELIABILITY_MISMATCH:" + name);
    }
    if (topic.history == "keep_all") {
      violations.push_back("UNBOUNDED_HISTORY:" + name);
    }
    if (topic.depth > 100) {
      violations.push_back("DEPTH_EXCESS:" + name);
    }
    if (topic.safety && topic.deadline_ms == 0) {
      violations.push_back("DEADLINE_MISSING:" + name);
    }
    if (topic.late_joiner && topic.durability != "transient_local") {
      violations.push_back("DURABILITY_MISMATCH:" + name);
    }
  }
  return violations;
}

}  // namespace ch13_adv_ops

// Python 원본 대응: ch13_ws/src/ch13_watchdog/ch13_watchdog/rules.py
// 토픽별 권장 QoS와 deadline 초과 판정 규칙. ROS 없이도 시험할 수 있다.
//
// 권장값은 정답 암기가 아니라, 데이터 성격(최신성/확실성/늦은 접속)에서
// 정책을 끌어내는 연습을 위한 기준안이다.
#pragma once

#include <map>
#include <stdexcept>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

namespace ch13_watchdog {

inline constexpr double kHeartbeatPeriodS = 0.2;  // HEARTBEAT_PERIOD_S
inline constexpr double kDeadlineS = 0.5;         // DEADLINE_S

// 토픽별 권장 (reliability, durability, depth, 근거) 한 행.
// Python RECOMMENDED 딕셔너리의 값 튜플에 토픽 이름을 합친 구조다.
// [문법] struct 필드마다 타입을 선언하므로 튜플 인덱스(row[0]) 대신
// row.reliability처럼 이름으로 접근한다.
struct RecommendedTopic
{
  std::string topic;
  std::string reliability;
  std::string durability;
  int depth;
  std::string why;
};

// Python RECOMMENDED 딕셔너리 대응. 딕셔너리 삽입 순서를 출력 계약으로
// 유지하려고 std::map(키 정렬)이 아닌 std::vector에 행 순서대로 담는다.
// 응용 B에서는 여기에 "/odom" 행을 근거와 함께 추가한다.
// [문법] inline 변수는 C++17부터 헤더에 변수를 한 번만 정의할 수 있게
// 한다. Python 모듈 전역 변수와 같은 역할이다.
inline const std::vector<RecommendedTopic> kRecommended{
  {"/scan", "best_effort", "volatile", 5,
   "센서 스트림은 최신값이 중요하고 일부 유실은 무방하다"},
  {"/cmd_vel", "reliable", "volatile", 10,
   "명령은 놓치면 안 되지만 옛 명령을 늦게 받는 것도 위험하다"},
  {"/map", "reliable", "transient_local", 1,
   "한 번 발행되는 상태라 늦게 접속한 노드도 받아야 한다"},
  {"/battery_state", "reliable", "volatile", 10,
   "상태 변경을 놓치지 않는 쪽이 중요하고 주기 발행이라 보관할 필요가 없다"},
  {"/image", "best_effort", "volatile", 5,
   "영상 프레임은 늦게 도착한 옛 프레임의 가치가 낮다"},
};

// 권장 행을 돌려준다. Python recommend(topic) 대응.
// [문법] 반환 타입 const RecommendedTopic&는 복사 없이 원본을 가리키는
// 참조다. kRecommended가 프로그램 내내 살아 있어 참조가 안전하다.
// Python이 튜플 객체를 그대로 돌려주는 것과 비슷하다.
inline const RecommendedTopic & recommend(std::string_view topic)
{
  // [문법] 범위 기반 for는 Python for row in kRecommended: 에 해당한다.
  // const auto&는 원소를 복사하지 않고 읽기 전용으로 받는다.
  for (const auto & row : kRecommended) {
    if (row.topic == topic) {
      return row;
    }
  }
  throw std::invalid_argument("unknown topic: " + std::string(topic));
}

// 설계안(토픽 -> (reliability, durability))의 문제 목록을 돌려준다.
//
// 권장안과 다르면 무조건 틀린 것은 아니지만, 근거를 설명할 수 있어야
// 하므로 차이 자체를 문제로 보고해 검토하게 한다.
// [문법] std::map은 Python dict에 해당하며 키 순서로 정렬돼 있다.
// Python check_design이 sorted(design.items())로 정렬해 도는 것과
// 같은 순서를 map이 보장한다.
inline std::vector<std::string> check_design(
  const std::map<std::string, std::pair<std::string, std::string>> & design)
{
  std::vector<std::string> problems;
  // 구조적 바인딩으로 (토픽, (reliability, durability))를 언패킹한다.
  for (const auto & [topic, choice] : design) {
    const std::string & reliability = choice.first;
    const std::string & durability = choice.second;
    // [문법] try/catch는 Python try/except와 같다. 예외 타입을 명시한다.
    // Python판의 "if topic not in RECOMMENDED" 검사를 recommend의
    // 예외로 대신한다.
    const RecommendedTopic * want = nullptr;  // [문법] nullptr는 Python None
    try {
      want = &recommend(topic);
    } catch (const std::invalid_argument &) {
      problems.push_back(topic + ": 설계 대상 토픽이 아닙니다");
      continue;
    }
    if (reliability != want->reliability) {
      problems.push_back(
        topic + ": reliability=" + reliability +
        " (권장 " + want->reliability + ")");
    }
    if (durability != want->durability) {
      problems.push_back(
        topic + ": durability=" + durability +
        " (권장 " + want->durability + ")");
    }
  }
  return problems;
}

// 마지막 수신 뒤 deadline을 넘겼는지 판정한다.
//
// 경계값(정확히 deadline만큼 지남)은 아직 초과가 아니다. 계약은
// "deadline 안에 갱신"이므로, 넘는 순간부터 위반으로 본다.
inline bool deadline_missed(
  double last_seen_s, double now_s, double deadline_s = kDeadlineS)
{
  return (now_s - last_seen_s) > deadline_s;
}

}  // namespace ch13_watchdog

// Python 원본 대응: ch13_adv_ws/src/ch13_adv_profile/ch13_adv_profile/rules.py
// 센서 스트림 프로파일 설계 규칙 (ROS 독립).
// 주기·크기·최신성 요구로 QoS 프로파일을 정하는 판단 기준을 코드로 고정한다.
//
// Python판은 dict로 스트림 특성과 프로파일을 표현했다. C++판은 필드 이름과
// 타입이 고정된 struct로 표현한다. 오타 난 키를 실행 중에야 발견하는
// dict와 달리, struct 필드 오타는 컴파일 단계에서 잡힌다.
// [문법] #pragma once는 Python에 없는 개념이다. 헤더가 여러 번 include돼도
// 한 번만 읽히게 막는다. Python의 import는 모듈을 한 번만 로딩하므로
// 이런 장치가 필요 없었다.
#pragma once

// [문법] #include는 Python의 import에 해당하지만, 텍스트를 그대로
// 붙여 넣는 전처리 지시자다. <...>는 시스템/라이브러리 헤더, "..."는
// 내 프로젝트 헤더를 뜻한다.
#include <algorithm>
#include <optional>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

// [문법] namespace는 Python의 모듈 이름공간과 비슷하다. 이름 충돌을 막기
// 위해 패키지 이름으로 감싼다. 사용할 때는 ch13_adv_profile::함수 처럼
// ::로 접근한다 (Python의 모듈.함수에서 점(.)이 ::로 바뀐 셈이다).
namespace ch13_adv_profile {

// [문법] struct는 필드를 묶는 타입 선언이다. Python dict의 키가
// 멤버 변수 이름이 되고, 각 멤버마다 타입을 선언해야 한다.
struct StreamSpec {
  int rate_hz;
  int size_kb;
  bool latest_only;
  bool late_joiner;
  bool safety;
};

struct Profile {
  std::string reliability;   // "best_effort" 또는 "reliable"
  std::string durability;    // "volatile" 또는 "transient_local"
  std::string history;       // "keep_last" 또는 "keep_all"
  int depth;
  int deadline_ms;
};

// Python의 STREAMS dict(삽입 순서 유지) 대응. std::map은 키를 정렬해
// 버려 출력 순서가 Python판과 달라지므로, 순서를 지키는 vector를 쓴다.
// [문법] std::vector<T>는 Python list에 해당한다. 원소 타입 T를
// 꺾쇠괄호(템플릿 인자) 안에 적는다. std::pair는 길이 2 튜플이다.
inline const std::vector<std::pair<std::string, StreamSpec>> & streams()
{
  // [문법] 함수 안 static 변수는 처음 호출 때 한 번만 초기화되고
  // 프로그램이 끝날 때까지 유지된다. Python 모듈 전역 상수 대응이다.
  static const std::vector<std::pair<std::string, StreamSpec>> kStreams{
    {"camera", {30, 200, true, false, false}},
    {"lidar", {10, 100, true, false, false}},
    {"imu", {200, 1, true, false, false}},
    {"state", {1, 1, false, true, false}},
    {"command", {20, 1, false, false, true}},
  };
  return kStreams;
}

// 스트림 특성에서 권장 프로파일을 도출한다. Python recommended_profile() 대응.
// [문법] const 참조(const std::string&)는 "복사하지 않고 읽기만 하겠다"는
// 뜻이다. Python은 객체 참조를 넘기므로 복사가 일어나지 않지만, C++에서
// 값으로 넘기면 복사가 일어난다. 그래서 큰 객체는 const&로 받는 것이 관례다.
inline Profile recommended_profile(const std::string & stream)
{
  const StreamSpec * spec = nullptr;  // [문법] nullptr는 Python None에 해당
  // [문법] 범위 기반 for: Python for name, s in STREAMS.items(): 에 해당한다.
  // const auto& 는 원소를 복사하지 않고 읽기 전용으로 빌려 온다.
  // auto는 컴파일러가 타입을 추론하게 한다(Python처럼 타입이 없는 게 아니다).
  for (const auto & entry : streams()) {
    if (entry.first == stream) {
      spec = &entry.second;  // &는 주소 연산자. 포인터에 주소를 담는다
    }
  }
  // Python은 없는 키에서 KeyError를 냈다. C++판은 호출자가 표에 있는
  // 이름만 넘긴다고 가정한다(검사기와 테스트가 그렇게 쓴다).
  Profile profile;
  if (spec->latest_only) {  // [문법] 포인터의 멤버 접근은 . 대신 -> 를 쓴다
    profile.reliability = "best_effort";
    profile.depth = 1;
  } else {
    profile.reliability = "reliable";
    profile.depth = 10;
  }
  // [문법] 삼항 연산자 조건 ? A : B 는 Python의 A if 조건 else B 다.
  profile.durability = spec->late_joiner ? "transient_local" : "volatile";
  profile.history = "keep_last";
  profile.deadline_ms =
    spec->safety ? static_cast<int>(1000.0 / spec->rate_hz * 3) : 0;
  return profile;
}

// 설계표 전체. Python designed_table()의 dict 대신 순서 있는 목록을 쓴다.
inline std::vector<std::pair<std::string, Profile>> designed_table()
{
  std::vector<std::pair<std::string, Profile>> table;
  for (const auto & entry : streams()) {
    table.push_back({entry.first, recommended_profile(entry.first)});
  }
  return table;
}

// 전부 기본값으로 둔 표 — 설계 없는 선택의 대표형. Python default_table() 대응.
inline std::vector<std::pair<std::string, Profile>> default_table()
{
  std::vector<std::pair<std::string, Profile>> table;
  for (const auto & entry : streams()) {
    table.push_back(
      {entry.first, {"reliable", "volatile", "keep_last", 10, 0}});
  }
  return table;
}

// 설계표를 규칙으로 검사해 위반 코드 목록을 돌려준다. Python check_design() 대응.
inline std::vector<std::string> check_design(
  const std::vector<std::pair<std::string, Profile>> & table)
{
  std::vector<std::string> violations;
  for (const auto & entry : streams()) {
    const std::string & name = entry.first;
    const StreamSpec & spec = entry.second;
    const Profile * profile = nullptr;
    for (const auto & row : table) {
      if (row.first == name) {
        profile = &row.second;
      }
    }
    if (profile == nullptr) {
      violations.push_back("MISSING:" + name);
      continue;
    }
    if (spec.latest_only && profile->reliability == "reliable") {
      violations.push_back("RELIABILITY:" + name);
    }
    if (spec.latest_only && profile->depth > 2) {
      violations.push_back("DEPTH:" + name);
    }
    if (spec.late_joiner && profile->durability != "transient_local") {
      violations.push_back("DURABILITY:" + name);
    }
    if (spec.safety && profile->deadline_ms == 0) {
      violations.push_back("DEADLINE:" + name);
    }
    if (profile->history == "keep_all") {
      violations.push_back("HISTORY:" + name);
    }
  }
  return violations;
}

// 'seq=<n> t=<epoch> pad=...' 페이로드를 읽는다. Python parse_payload() 대응.
// Python은 (seq, t) 튜플에 None을 담아 돌려줬다.
// [문법] std::optional<T>는 "값이 있거나 없거나"를 타입으로 표현한다.
// Python의 None 검사는 if (payload.seq) 처럼 optional 자체를 검사한다.
struct Payload {
  std::optional<long long> seq;
  std::optional<double> t;
};

inline Payload parse_payload(const std::string & data)
{
  Payload payload;
  std::istringstream stream(data);  // 문자열을 입력 스트림처럼 읽는다
  std::string token;
  // [문법] stream >> token 은 공백 단위로 토큰을 하나씩 꺼낸다.
  // Python data.split() 순회에 해당한다.
  while (stream >> token) {
    // rfind(prefix, 0) == 0 은 Python token.startswith(prefix) 와 같다.
    if (token.rfind("seq=", 0) == 0) {
      payload.seq = std::stoll(token.substr(4));  // int(문자열) 대응
    } else if (token.rfind("t=", 0) == 0) {
      payload.t = std::stod(token.substr(2));  // float(문자열) 대응
    }
  }
  return payload;
}

struct Summary {
  long long received;
  double mean_age_ms;
  double p95_age_ms;
  long long stale;
};

// Python summarize() 대응. ages가 비면 received도 0으로 돌려주는
// Python판 동작까지 그대로 유지한다.
inline Summary summarize(
  const std::vector<double> & ages_ms, long long received)
{
  if (ages_ms.empty()) {
    return {0, 0.0, 0.0, 0};
  }
  std::vector<double> ordered = ages_ms;
  std::sort(ordered.begin(), ordered.end());  // Python sorted() 대응
  // [문법] static_cast<std::size_t>(...)는 명시적 타입 변환이다.
  // Python int() 변환과 비슷하지만, 변환 대상 타입을 적어야 한다.
  std::size_t index = std::min(
    ordered.size() - 1,
    static_cast<std::size_t>(ordered.size() * 0.95));
  double sum = 0.0;
  long long stale = 0;
  for (double age : ages_ms) {
    sum += age;
    if (age > 500) {
      ++stale;
    }
  }
  return {received, sum / static_cast<double>(ages_ms.size()),
    ordered[index], stale};
}

}  // namespace ch13_adv_profile

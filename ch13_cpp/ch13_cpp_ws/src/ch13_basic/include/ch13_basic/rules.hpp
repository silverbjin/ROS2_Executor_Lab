// Python 원본 대응: ch13_ws/src/ch13_basic/ch13_basic/rules.py
// QoS 호환성 판정 규칙. ROS 없이도 시험할 수 있다.
//
// 호환성은 "양쪽이 같은가"가 아니라 "구독자의 요구를 발행자가 만족하는가"이다.
// 구독자가 발행자보다 엄격한 요구를 하면 연결 자체가 맺어지지 않는다.
//
// [문법] #pragma once는 Python에 없는 개념이다. 헤더가 여러 번 include돼도
// 한 번만 읽히게 막는다. Python의 import는 모듈을 한 번만 로딩하므로
// 이런 장치가 필요 없었다.
#pragma once

// [문법] #include는 Python의 import에 해당하지만, 텍스트를 그대로
// 붙여 넣는 전처리 지시자다. <...>는 시스템/라이브러리 헤더, "..."는
// 내 프로젝트 헤더를 뜻한다.
#include <array>
#include <cstdio>
#include <stdexcept>
#include <string>
#include <string_view>
#include <utility>

// [문법] namespace는 Python의 모듈 이름공간과 비슷하다. 이름 충돌을 막기
// 위해 패키지 이름으로 감싼다. 사용할 때는 ch13_basic::compatible 처럼
// ::로 접근한다(Python의 모듈.함수에서 점(.)이 ::로 바뀐 셈이다).
namespace ch13_basic {

// [문법] inline constexpr 상수는 컴파일 시점에 값이 정해지는 상수다.
// Python 모듈 상수(SENSOR_DEPTH = 5)에 해당한다. 헤더에 두려면 inline이
// 필요하고, std::string_view는 문자열을 복사하지 않고 가리키기만 하는
// 읽기 전용 뷰로 Python str 상수 자리에 쓴다.
// 센서 발행자의 기본 프로파일. 노드 코드가 이 값을 읽어 QoS를 만든다.
// 응용 A에서는 kSensorReliability를 "reliable"로 바꿔 재빌드한다.
inline constexpr std::string_view kSensorReliability = "best_effort";  // SENSOR_RELIABILITY
inline constexpr std::string_view kSensorDurability = "volatile";      // SENSOR_DURABILITY
inline constexpr int kSensorDepth = 5;                                 // SENSOR_DEPTH
inline constexpr double kPublishPeriodS = 0.5;                         // PUBLISH_PERIOD_S

// 합성 스캔 요약값. 실제 센서 없이도 매번 같은 순서로 재현하려고 고정한다.
// [문법] std::array<double, 4>는 "double 4개짜리 고정 배열" 타입이다.
// Python 튜플 MIN_RANGES_M과 달리 원소 타입과 개수가 타입에 박혀 있다.
inline constexpr std::array<double, 4> kMinRangesM{1.20, 0.85, 2.40, 0.60};

// 요구의 강도를 숫자로 둔다. 숫자가 클수록 엄격한 요구이다.
// Python의 RELIABILITY_LEVEL 딕셔너리 조회에 해당하는 함수다.
// [문법] inline 함수는 헤더에 정의를 두기 위한 표시다. Python은 함수
// 정의가 곧 선언이지만, C++은 헤더/소스 분리가 기본이라 이 표시가 필요하다.
// 매개변수 std::string_view는 문자열을 복사 없이 읽기 전용으로 받는다.
inline int reliability_level(std::string_view reliability)
{
  if (reliability == "best_effort") {return 0;}
  if (reliability == "reliable") {return 1;}
  // [문법] throw는 Python의 raise에 해당한다. ValueError 자리에는
  // 표준 예외 std::invalid_argument를 쓴다. 문자열 연결은 +로 하지만
  // string_view끼리는 안 되므로 std::string으로 바꿔 붙인다.
  throw std::invalid_argument(
    "unknown reliability: " + std::string(reliability));
}

inline int durability_level(std::string_view durability)
{
  if (durability == "volatile") {return 0;}
  if (durability == "transient_local") {return 1;}
  throw std::invalid_argument(
    "unknown durability: " + std::string(durability));
}

// [문법] struct는 Python의 dataclass 대용이다. 필드마다 타입을 선언한다.
// 생성자는 클래스와 같은 이름의 함수로 Python __init__에 해당하고,
// 콜론 뒤의 멤버 초기화 목록(: reliability(...), ...)은 Python의
// self.reliability = reliability 대입을 생성 시점에 하는 C++ 관례다.
// 기본 인자(durability_in = "volatile")는 Python 기본 인자와 같다.
struct Profile
{
  std::string reliability;
  std::string durability;

  Profile(std::string reliability_in, std::string durability_in = "volatile")
  : reliability(reliability_in), durability(durability_in)
  {
    // Python __post_init__ 대응. 오타를 조용히 통과시키면 호환성 판정
    // 자체를 믿을 수 없게 되므로, 모르는 정책 이름은 여기서 막는다.
    // [문법] (void) 캐스트는 "반환값을 버리겠다"는 명시적 표시다.
    (void)reliability_level(reliability);
    (void)durability_level(durability);
  }
};

// (연결 가능 여부, 사유)를 돌려준다.
// 사유는 "OK", "RELIABILITY", "DURABILITY" 중 하나이다. 어느 정책에서
// 막혔는지 알아야 ros2 topic info 출력과 대조해 고칠 곳을 찾을 수 있다.
// [문법] std::pair<bool, std::string>은 Python 튜플 (bool, str)에 해당한다.
// 매개변수 const Profile&는 "복사 없이 읽기 전용으로 받겠다"는 뜻이다.
// Python은 객체 참조를 넘기므로 복사가 일어나지 않지만, C++에서 값으로
// 넘기면 복사가 일어난다. 그래서 큰 객체는 const&로 받는 것이 관례다.
inline std::pair<bool, std::string> compatible(
  const Profile & pub, const Profile & sub)
{
  if (reliability_level(sub.reliability) > reliability_level(pub.reliability)) {
    // [문법] 중괄호 초기화 {false, "RELIABILITY"}는 Python 튜플 반환
    // (False, 'RELIABILITY')에 해당한다.
    return {false, "RELIABILITY"};
  }
  if (durability_level(sub.durability) > durability_level(pub.durability)) {
    return {false, "DURABILITY"};
  }
  return {true, "OK"};
}

// 순번에 따라 합성 스캔 요약 문자열을 만든다.
// Python: f'scan seq={seq} min_range={min_range:.2f}m'
inline std::string scan_summary(int seq)
{
  // [문법] static_cast<std::size_t>는 명시적 타입 변환이다. 배열 인덱스는
  // 부호 없는 정수(size_t)라서 int인 seq를 변환해 % 연산을 맞춘다.
  const double min_range =
    kMinRangesM[static_cast<std::size_t>(seq) % kMinRangesM.size()];
  // [문법] 고정 크기 문자 배열 char buf[64]. Python 문자열과 달리
  // 크기를 미리 정한다. std::snprintf의 %.2f가 f-string의 :.2f에 해당한다.
  char buf[64];
  std::snprintf(buf, sizeof(buf), "scan seq=%d min_range=%.2fm", seq, min_range);
  return buf;
}

}  // namespace ch13_basic

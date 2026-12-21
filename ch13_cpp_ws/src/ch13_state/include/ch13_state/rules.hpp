// Python 원본 대응: ch13_ws/src/ch13_state/ch13_state/rules.py
// 늦은 접속과 큐 오버플로 판정 규칙. ROS 없이도 시험할 수 있다.
//
// Transient Local은 발행자가 보관한 메시지를 늦게 온 구독자에게 건네는
// 약속이다. 양쪽이 모두 그 약속을 해야 실제로 전달된다.
#pragma once

#include <algorithm>
#include <cstddef>
#include <stdexcept>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

namespace ch13_state {

// 지도 상태처럼 한 번 발행되고 잘 안 바뀌는 데이터의 기본 설정.
// 응용 A에서는 kStateDurability를 "volatile"로 바꿔 재빌드한다.
inline constexpr std::string_view kStateReliability = "reliable";        // STATE_RELIABILITY
inline constexpr std::string_view kStateDurability = "transient_local";  // STATE_DURABILITY
inline constexpr int kStateDepth = 1;                                    // STATE_DEPTH
inline constexpr std::string_view kMapStateText =                        // MAP_STATE_TEXT
  "map_state version=1 rooms=3";

// 구독자가 발행 뒤에 접속했을 때 이전 메시지를 받는지 판정한다.
// 보관 깊이가 0이면 발행자가 남겨 둘 메시지가 없으므로 받을 수 없다.
// [문법] 기본 인자는 Python과 같지만, C++은 호출 시점의 인자 개수로만
// 구분하므로 Python 키워드 인자(depth=0)처럼 이름으로 지정할 수 없다.
// 순서대로 넘겨야 한다: late_join_receives(pub, sub, 0).
inline bool late_join_receives(
  std::string_view pub_durability, std::string_view sub_durability,
  int depth = kStateDepth, bool published_before_join = true)
{
  if (!published_before_join) {
    return false;
  }
  return pub_durability == "transient_local" &&
         sub_durability == "transient_local" && depth >= 1;
}

// (남는 메시지 목록, 버려진 개수)를 돌려준다.
//
// KeepLast는 큐가 가득 차면 가장 오래된 것부터 버린다. depth를 키우면
// 덜 버리지만, 그만큼 오래된 값을 처리하게 될 수 있다.
// [문법] template<typename T>는 "타입을 나중에 정하겠다"는 선언이다.
// Python 함수는 어떤 타입의 리스트든 받지만, C++은 타입이 정해져야 해서
// 템플릿으로 일반화한다. 호출할 때 T가 실제 타입(int 등)으로 확정된다.
template<typename T>
inline std::pair<std::vector<T>, int> queue_model(
  const std::vector<T> & messages, int depth,
  std::string_view history = "keep_last")
{
  if (history == "keep_all") {
    return {messages, 0};
  }
  if (history != "keep_last") {
    throw std::invalid_argument(
      "unknown history: " + std::string(history));
  }
  if (depth < 1) {
    throw std::invalid_argument("depth must be at least 1");
  }
  // Python items[-depth:] 슬라이싱 대응. depth가 전체 개수보다 크면
  // 전부 남는다.
  const std::size_t kept_count = std::min(
    static_cast<std::size_t>(depth), messages.size());
  // [문법] 반복자(iterator) 연산: begin() + n 은 앞에서 n번째 위치다.
  // Python 슬라이싱 시작 인덱스에 해당한다.
  std::vector<T> kept(messages.end() - static_cast<std::ptrdiff_t>(kept_count),
    messages.end());
  const int dropped =
    static_cast<int>(messages.size()) - static_cast<int>(kept.size());
  return {kept, dropped};
}

}  // namespace ch13_state

// =====================================================================
// CH16 심화 C++판 — exercise.cpp (학생 TODO 스텁)
// Python 원본: docs/ch16/ADV/R01/ch16_adv_ws/src/ch16_adv_observe/ch16_adv_observe/exercise.py
// =====================================================================
#include "ch16_adv_observe_cpp/exercise.hpp"
// 힌트(TODO-A1): 증상 서술에서 재현 조건·입력·기대 결과·실제 결과를 분리하라. 변수를 하나씩 제거하며 최소 재현 조건을 좁히고, rules의 요구 항목을 빠짐없이 채웠는지 대조하라.
// 관련 슬라이드: 심화 ADV-S03 「최소 재현 — 버그를 책상 위로 가져오기」 (심화 12장 자율학습형)
// 힌트(TODO-A4): 로그 발생 빈도와 단위 시간당 줄 수의 관계를 먼저 식으로 적어 보라. 레벨별 역할(정보성 기록과 반드시 남아야 할 이벤트)을 나눈 뒤, 상한을 만족하면서 중요한 이벤트가 묻히지 않는 방향으로 정하라.
// 관련 슬라이드: 심화 ADV-S06 「로그 운용 — 레벨·throttle·구조화」 (심화 12장 자율학습형)
// 힌트(TODO-A6): 경계 관점과 속성 관점을 나눠 설계하라. 변수 하나만 바꿀 때 틀린 구현과 결과가 갈라지는 지점, 그리고 입력 변화에 따라 결과가 지켜야 할 성질(예: 방향성)을 케이스로 옮겨 보라.
// 관련 슬라이드: 심화 ADV-S08 「테스트 검출력 — 경계·속성·커버리지」 (심화 12장 자율학습형)

#include <stdexcept>

namespace ch16_adv_observe_cpp {

// Python raise NotImplementedError 대응으로 std::logic_error를 던진다.
ReproSpec design_repro_spec(const std::string& /*symptom*/) {
  throw std::logic_error("TODO-A1");
}

double design_log_policy(double /*max_rate*/) {
  throw std::logic_error("TODO-A4");
}

std::vector<std::pair<double, double>> strengthen_stop_distance_tests() {
  throw std::logic_error("TODO-A6");
}

}  // namespace ch16_adv_observe_cpp

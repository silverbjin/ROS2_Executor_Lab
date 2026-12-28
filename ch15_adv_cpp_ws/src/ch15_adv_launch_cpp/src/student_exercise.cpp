// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_launch/
//             ch15_adv_launch/student_exercise.py
// 학생 과제 스텁 (LAB-A2/A4/A5). 완성 방향은 강사용 자료에만 있다.
//
// TODO-A4: use_sensor/use_planner 조합 4종의 노드 집합 표를 만들고
//          rules.CONFIGS에 없는 조합의 기대 집합을 예측·검증하라.
// TODO-A5: 크래시 주기를 0.5초로 줄였을 때 respawn 폭주가 되는지 관찰하고
//          rules.recovery_policy 기준으로 상한 정책을 설계하라.
// TODO-A6: YAML 노드 이름을 틀리게 쓴 경우 값이 왜 반영되지 않는지
//          재현하고, 우선순위 층 그림으로 설명하라.
// 힌트(TODO-A4): 조건 조합 4종의 노드 집합을 표로 먼저 예측하고,
//       조건 인자의 기본값이 어느 구성을 만드는지 함께 적는다.
//       표에 없는 조합은 같은 규칙으로 기대 집합을 세워 검증하라.
// 관련 슬라이드: ADV-S04(launch 계층화 — 구성이 늘어도 무너지지 않게).
// 힌트(TODO-A5): 크래시 주기와 재시작 간격의 관계부터 관찰하고,
//       무한 재시작을 막는 상한과 알람으로 넘기는 조건을 분리해
//       설계하라. 상한 수치 자체는 관찰 근거와 함께 정한다.
// 관련 슬라이드: ADV-S06(죽어도 다시 뜨게, 위험하면 멈추게).
// 힌트(TODO-A6): YAML 최상위 노드 이름과 실제 노드 이름을 먼저
//       대조한다. 값이 반영되지 않는 층이 어디인지, 파라미터
//       우선순위 층 그림에서 어느 층이 이겼는지로 설명하라.
// 관련 슬라이드: ADV-S07(파라미터 계층과 동적 재설정).
#include <cstdio>

int main()
{
  std::printf("TODO: student_exercise의 TODO-A4~A6을 수행하라.\n");
  return 0;
}

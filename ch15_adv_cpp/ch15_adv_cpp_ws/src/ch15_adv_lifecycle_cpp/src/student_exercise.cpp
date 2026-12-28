// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_lifecycle/
//             ch15_adv_lifecycle/student_exercise.py
// 학생 과제 스텁 (LAB-A1). 완성 방향은 강사용 자료에만 있다.
//
// TODO-A1: planner의 configure를 실패시켜 부분 기동 상태를 관찰하고,
//          매니저 되돌림 후 상태표가 어떻게 되는지 기록하라.
// TODO-A2: 기동 순서를 뒤집어(controller 먼저) ORDER_CHECK 위반과 실제
//          증상을 비교하라. 순서 검사를 매니저가 강제해야 하는지 논하라.
// TODO-A3: 자기 시스템의 노드 4종으로 STACK/DEPENDS를 다시 쓰고
//          check_order를 통과하는 기동·종료 순서표를 제출하라.
// 힌트(TODO-A1): 실패 지점을 기준으로 어느 노드가 어느 상태에 남는지
//       상태표부터 적는다. 되돌림 순서가 기동 순서와 어떤 관계여야
//       부분 기동이 남지 않는지 생각하라.
// 관련 슬라이드: ADV-S03(lifecycle 매니저로 기동 순서 보장하기).
// 힌트(TODO-A2): 순서를 뒤집기 전에 ORDER_CHECK가 무엇을 위반으로
//       지목할지 예측해 기록하고, 실제 증상과 대조한다. 검사를 누가
//       강제해야 하는지는 운영자 실수 차단 관점에서 근거를 세워라.
// 관련 슬라이드: ADV-S03(lifecycle 매니저로 기동 순서 보장하기).
// 힌트(TODO-A3): 노드 4종의 의존 관계를 화살표로 먼저 그리고,
//       먼저 준비돼야 하는 쪽부터 기동 순서를 정한다. 종료 순서는
//       기동 순서와 어떤 관계인지 스스로 정해 check_order로 검증하라.
// 관련 슬라이드: ADV-S03(lifecycle 매니저로 기동 순서 보장하기).
#include <cstdio>

int main()
{
  std::printf("TODO: student_exercise의 TODO-A1~A3을 수행하라.\n");
  return 0;
}

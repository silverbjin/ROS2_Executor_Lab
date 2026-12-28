// Python 원본 대응: ch14_adv_ws/src/ch14_adv_ops/ch14_adv_ops/student_exercise.py
// 학생 과제 스텁 (LAB-A7/A8). 완성 방향은 강사용 자료에만 있다.
//
// TODO-A9: health_check 기준(주기·나이)을 Nav2 운영 조건으로 바꿔 보고,
//          기준을 완화/강화했을 때 판정이 어떻게 달라지는지 기록하라.
// TODO-A10: resilient_lookup의 백오프 상한과 최대 시도 횟수를 무인 운영
//           조건(방송 재시작 30 s)에 맞게 설계하고 근거를 적어라.
//           폴백 프레임을 쓸 때 좌표 오차가 얼마나 생기는지도 계산하라.
// TODO-A9 힌트(방향만): 기준을 완화·강화하면 어떤 상태가 판정을 넘나드는지 경계 관점에서 살펴보라. 변환마다 요구되는 주기와 나이의 성격이 같은지 구분하라.
//   관련 슬라이드: ADV-S10(Nav2 TF 조건), ADV-S11(운영 진단 tf2_monitor) (LAB-A7).
// TODO-A10 힌트(방향만): 재시작에 걸리는 시간 동안 누적 대기가 어떻게 쌓이는지 합산 관점에서 설계하고, 폴백 프레임을 쓸 때 생기는 좌표 차이와 남겨야 할 기록을 함께 적어라.
//   관련 슬라이드: ADV-S12(예외 처리 패턴·정리, LAB-A8).
#include <iostream>

int main()
{
  std::cout << "TODO: student_exercise.cpp의 TODO-A9~A10을 구현하라." << std::endl;
  return 0;
}

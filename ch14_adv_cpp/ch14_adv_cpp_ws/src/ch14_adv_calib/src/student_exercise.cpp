// Python 원본 대응: ch14_adv_ws/src/ch14_adv_calib/ch14_adv_calib/student_exercise.py
// 학생 과제 스텁 (LAB-A3). 완성 방향은 강사용 자료에만 있다.
//
// TODO-A4: 주입 상태에서 tf_probe로 측정한 y 오차로부터 보정 각도를
//          rules.required_correction_rad로 역산하고, 보정 적용 후 잔차를
//          독립 측정으로 검증하라. 측정-적용-검증을 분리해 기록하라.
// TODO-A5: 거리 5 m와 20 m에서 같은 각도 오차의 위치 오차를 예측하고
//          실측과 대조하라.
// TODO-A4 힌트(방향만): 측정한 오차의 방향과 보정 방향의 관계를 그림으로 확인하고, 측정·적용·검증을 서로 다른 단계로 분리하라. 검증은 보정에 쓰지 않은 독립 측정으로 하라.
//   관련 슬라이드: ADV-S05(외인 오차 증폭), ADV-S06(캘리브레이션 절차·검증) (LAB-A3).
// TODO-A5 힌트(방향만): 같은 각도 오차가 만드는 위치 오차가 거리와 어떤 관계인지 비례 관점에서 먼저 예측하고, 거리를 바꾼 두 조건을 같은 방식으로 대조하라.
//   관련 슬라이드: ADV-S05(외인 오차 증폭), ADV-S06(캘리브레이션 절차·검증) (LAB-A3).
#include <iostream>

int main()
{
  std::cout << "TODO: student_exercise.cpp의 TODO-A4~A5을 구현하라." << std::endl;
  return 0;
}

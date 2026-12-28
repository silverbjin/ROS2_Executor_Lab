// Python 원본 대응: ch14_adv_ws/src/ch14_adv_robot/ch14_adv_robot/student_exercise.py
// 학생 과제 스텁 (LAB-A1/A2). 완성 방향은 강사용 자료에만 있다.
//
// TODO-A1: adv_robot_axis_violation.urdf의 위반 3건을 standard_check 실행
//          전에 예측해 기록하고, 실행 결과와 대조하라.
// TODO-A2: imu_link를 URDF에 추가하라. 부모 프레임, 고정/회전 조인트 판정,
//          origin 값을 근거와 함께 주석으로 남겨라. 추가 후 standard_check와
//          tf_probe map->imu_link로 검증하라.
// TODO-A3: pan_deg를 -30으로 바꿨을 때 map 기준 pan_link yaw를 먼저 예측하고
//          tf_probe 실행값과 대조하라.
// TODO-A1 힌트(방향만): 축 방향·프레임 이름·계층 같은 표준 관점에서 위반본과 준수본을 항목별로 대조하라. 실행 전에 어느 항목이 어긋났는지 예측으로 적어 두라.
//   관련 슬라이드: ADV-S02(REP-105/103 표준 점검, LAB-A1).
// TODO-A2 힌트(방향만): 새 링크가 물리적으로 무엇에 붙는지와 상대 자세가 변하는지를 먼저 판정하고, 그 판정이 조인트 종류와 origin 표기에 어떻게 이어지는지 적어라. 추가 뒤에는 트리 조회로 검증하라.
//   관련 슬라이드: ADV-S03(URDF에서 TF 트리), ADV-S04(robot_state_publisher) (LAB-A2).
// TODO-A3 힌트(방향만): 조인트 각도 변화가 부모 프레임 자세와 합쳐지는 방향을 그림으로 먼저 그려 보고, 원점 위치와 방향(yaw)이 각각 어떻게 달라지는지 나눠 예측하라.
//   관련 슬라이드: ADV-S03(URDF에서 TF 트리), ADV-S04(robot_state_publisher) (LAB-A2).
#include <iostream>

int main()
{
  std::cout << "TODO: student_exercise.cpp의 TODO-A1~A3을 구현하라." << std::endl;
  return 0;
}

// Python 원본 대응: ch14_adv_ws/src/ch14_adv_fleet/ch14_adv_fleet/student_exercise.py
// 학생 과제 스텁 (LAB-A4/A5/A6). 완성 방향은 강사용 자료에만 있다.
//
// TODO-A6: shared 모드에서 lookup 결과가 오가는 이유를 프레임 이름 관점으로
//          설명하고, separated로 고치는 최소 변경을 제시하라.
// TODO-A7: 스탬프 오프셋 -0.4 s 주입 시 현재 시점 조회가 실패하는 이유와,
//          측정 시점 조회로 해소하는 절차를 기록하라.
// TODO-A8: bag 재생에서 use_sim_time 불일치 증상을 재현하고, /clock 발행
//          여부와 노드 파라미터 중 무엇을 먼저 확인했는지 적어라.
// TODO-A6 힌트(방향만): 토픽 이름이 겹치는 것과 프레임 이름이 겹치는 것을 분리해 보라. lookup이 실제로 찾는 이름이 무엇인지에서 출발해 최소 변경 범위를 정하라.
//   관련 슬라이드: ADV-S07(다중 로봇 네임스페이스, LAB-A4).
// TODO-A7 힌트(방향만): 조회 시점이 버퍼에 보관된 변환의 시간 범위 안에 있는지부터 확인하라. 현재 시점 조회와 측정 시점 조회가 각각 무엇을 묻는 것인지 구분해 적어라.
//   관련 슬라이드: ADV-S08(시간 동기화·스탬프, LAB-A5).
// TODO-A8 힌트(방향만): 재생 쪽 시계 공급과 조회 노드 쪽 시계 설정이 서로 맞는지 두 갈래로 나눠 확인하라. 어느 쪽 증거를 먼저 볼지 순서를 정해 기록하라.
//   관련 슬라이드: ADV-S09(rosbag 재생 /clock, LAB-A6).
#include <iostream>

int main()
{
  std::cout << "TODO: student_exercise.cpp의 TODO-A6~A8을 구현하라." << std::endl;
  return 0;
}

// Python 원본 대응: ch13_adv_ws/src/ch13_adv_ops/ch13_adv_ops/student_exercise.py
// 학생 과제 스텁 (LAB-A6~A8). 완성 방향은 강사용 자료에만 있다.
//
// TODO-A9: event_monitor 알람을 운영 알람 정책(즉시/누적/무시)으로 분류하고,
//          각 이벤트의 1차 조치와 에스컬레이션 기준을 표로 만들어라.
// TODO-A10: 자기 시스템 토픽 목록을 review 규칙으로 검사하고, 위험 항목을
//           우선순위와 함께 보고서로 작성하라. bag 기록 QoS도 포함하라.
//
// TODO-A9 힌트: 이벤트마다 데이터가 전혀 없는 상황인지, 늦어지는 상황인지,
//   발행자 생존 문제인지를 나눠 보고 조치 시급도를 정하라.
// TODO-A9 관련 슬라이드: 심화 자율학습 ADV-S08 (LAB-A6), 본편 S-22 (호환성·진단), S-31 (Deadline)
// TODO-A10 힌트: 위험을 안전 영향, 데이터 전무 가능성, 늦은 접속 실패, 자원 낭비로 나눠 보고,
//   bag 기록은 발행 QoS와의 호환 여부부터 확인하라.
// TODO-A10 관련 슬라이드: 심화 자율학습 ADV-S11 (LAB-A8), ADV-S09 (rosbag 기록 QoS), 본편 S-29~S-30 (QoS 설계)
#include <iostream>

int main()
{
  std::cout << "TODO: student_exercise.cpp의 TODO-A9~A10을 수행하라."
            << std::endl;
  return 0;
}

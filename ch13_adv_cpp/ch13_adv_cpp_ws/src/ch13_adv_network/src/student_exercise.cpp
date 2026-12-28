// Python 원본 대응: ch13_adv_ws/src/ch13_adv_network/ch13_adv_network/student_exercise.py
// 학생 과제 스텁 (LAB-A2/A3). 완성 방향은 강사용 자료에만 있다.
//
// TODO-A4: 손실 10/30/50%에서 Best-Effort 수신율을 예측표로 적고 측정과
//          대조하라. 재전송 모사에서 stale 개수가 어떻게 변하는지 기록하라.
// TODO-A5: RMW를 교체해 rmw_probe를 실행하고, 교체 전후로 확인해야 할
//          항목(발견·QoS 호환·설정 파일 위치)을 체크리스트로 만들어라.
// TODO-A6: depth 1과 depth 50 구독자에 process-ms=50을 주고 오래된 데이터
//          누적 차이를 측정하라. 어느 쪽이 실무 영상 스트림에 맞는가.
//
// TODO-A4 힌트: 손실이 생길 때 재전송 없는 방식의 수신 비율이 어떻게 변할지 먼저 예측으로 적고,
//   재전송 모사에서는 늦게 도착한 데이터의 나이(stale)를 함께 보라.
// TODO-A4 관련 슬라이드: 심화 자율학습 ADV-S04 (LAB-A2), ADV-S10 (튜닝 절차), 본편 S-11 (Reliability)
// TODO-A5 힌트: 교체 전 기준 상태를 먼저 기록하고, 발견·QoS 호환·설정 적용 증거를
//   같은 순서로 대조할 수 있게 체크리스트 항목을 나눠라.
// TODO-A5 관련 슬라이드: 심화 자율학습 ADV-S05 (LAB-A3), 본편 S-10 (DDS 구현체 교체)
// TODO-A6 힌트: 큐가 클 때와 작을 때 처리 순서와 데이터 나이가 어떻게 달라지는지,
//   영상에서 중요한 것이 완전성인지 최신성인지를 기준으로 측정하라.
// TODO-A6 관련 슬라이드: 심화 자율학습 ADV-S04 (LAB-A2), 본편 S-17~S-18 (History)
#include <iostream>

int main()
{
  std::cout << "TODO: student_exercise.cpp의 TODO-A4~A6을 수행하라."
            << std::endl;
  return 0;
}

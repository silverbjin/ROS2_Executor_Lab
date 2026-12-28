// Python 원본 대응: ch13_adv_ws/src/ch13_adv_profile/ch13_adv_profile/student_exercise.py
// 학생 과제 스텁 (LAB-A1). 완성 방향은 강사용 자료에만 있다.
//
// TODO-A1: camera를 60 Hz·500 KB로 바꿨을 때 권장 프로파일이 유지되는지
//          rules.hpp 기준으로 예측하고, stream_pub/sub로 수신율·나이를 측정하라.
// TODO-A2: imu(200 Hz)에 Reliable·depth 10을 적용하면 어떤 증상이 예상되는지
//          적고, process-ms를 준 구독자로 오래된 데이터 누적을 재현하라.
// TODO-A3: 자기 로봇의 스트림 3종을 streams() 형식으로 추가하고 설계표를
//          검사기에 통과시켜라. 근거를 표로 남겨라.
//
// TODO-A1 힌트: 주기와 크기가 바뀌면 대역폭 부담과 최신성 요구 중 무엇이 달라지는지 나눠 보고,
//   검사기 기준과 측정 지표(수신율·나이)를 같은 표에 놓고 예측과 대조하라.
// TODO-A1 관련 슬라이드: 심화 자율학습 ADV-S03 (LAB-A1), 본편 S-19~S-21 (QoS 프로파일)
// TODO-A2 힌트: 재전송 보장과 큐 보관량이 느린 처리와 만나면 어떤 데이터가 남는지,
//   도착 속도와 처리 속도의 차이로 생각하고 데이터 나이 변화를 관찰하라.
// TODO-A2 관련 슬라이드: 심화 자율학습 ADV-S03 (LAB-A1), 본편 S-11 (Reliability), S-17~S-18 (History)
// TODO-A3 힌트: 스트림마다 주기·크기·놓침 허용·늦은 접속 필요를 먼저 적고,
//   그 특성에서 정책 선택 근거가 따라오게 설계표를 구성하라.
// TODO-A3 관련 슬라이드: 심화 자율학습 ADV-S03 (LAB-A1), 본편 S-29~S-30 (QoS 설계)
#include <iostream>

int main()
{
  std::cout << "TODO: student_exercise.cpp의 TODO-A1~A3을 수행하라."
            << std::endl;
  return 0;
}

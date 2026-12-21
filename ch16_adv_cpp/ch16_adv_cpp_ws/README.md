# CH16 심화 실습 워크스페이스 (ch16_adv_cpp_ws, C++판)

실무 디버깅·시각화·테스트 선택 심화 LAB-A1~A8의 C++판. ROS 2 Jazzy,
Ubuntu 24.04, 합성 데이터만 사용한다. Python판 `ch16_adv_ws`와
노드·토픽·출력 계약·TODO가 동일하며, 코드에는 Python 비교 학습용
C++ 문법 주석을 달았다. 각 파일 상단에 Python 원본 경로가 있다.
RViz2·rqt 화면 확인은 현장 검증으로 분리한다.

- `ch16_adv_observe_cpp`: 신호원, MarkerArray·진단 토픽, 로그 정책, rules
- `ch16_adv_record_cpp`: bag 재생 수신, 회귀 판정
- `ch16_adv_fault_cpp`: fault injection, watchdog 안전 정지
- `ch16_adv_test_cpp`: gtest, launch_testing 통합 테스트

시작: `source tools/env.sh && bash tools/check.sh && bash tools/build.sh`

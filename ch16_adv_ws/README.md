# CH16 심화 실습 워크스페이스 (ch16_adv_ws)

실무 디버깅·시각화·테스트 선택 심화 LAB-A1~A8. ROS 2 Jazzy, Ubuntu 24.04,
합성 데이터만 사용한다. RViz2·rqt 화면 확인은 현장 검증으로 분리한다.

- `ch16_adv_observe`: 신호원, MarkerArray·진단 토픽, 로그 정책, rules
- `ch16_adv_record`: bag 재생 수신, 회귀 판정
- `ch16_adv_fault`: fault injection, watchdog 안전 정지
- `ch16_adv_test`: gtest, launch_testing 통합 테스트

시작: `source tools/env.sh && bash tools/check.sh && bash tools/build.sh`

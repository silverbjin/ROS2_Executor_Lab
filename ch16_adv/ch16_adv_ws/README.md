# CH16 심화 실습 워크스페이스 (ch16_adv_ws)

실무 디버깅·시각화·테스트 선택 심화 LAB-A1~A8. ROS 2 Jazzy, Ubuntu 24.04,
합성 데이터만 사용한다. RViz2·rqt 화면 확인은 현장 검증으로 분리한다.

- `ch16_adv_observe`: 신호원, MarkerArray·진단 토픽, 로그 정책, rules
- `ch16_adv_record`: bag 재생 수신, 회귀 판정
- `ch16_adv_fault`: fault injection, watchdog 안전 정지
- `ch16_adv_test`: gtest, launch_testing 통합 테스트

시작: `source tools/env.sh && bash tools/check.sh && bash tools/build.sh`

## TODO 안내 (힌트·관련 슬라이드)

각 TODO의 기본 힌트와 관련 슬라이드 위치는 해당 파일 주석에 함께 적혀
있다. AI튜터 활용법은 워크스페이스 루트의 `AI튜터_활용안내.md`를 따른다.

- TODO-A1 재현 명세 — 심화 슬라이드 ADV-S03 (심화 12장 자율학습형)
- TODO-A4 로그 정책 — 심화 슬라이드 ADV-S06 (심화 12장 자율학습형)
- TODO-A6 테스트 검출력 — 심화 슬라이드 ADV-S08 (심화 12장 자율학습형)

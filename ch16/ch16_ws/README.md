# ch16_ws — CH16 디버깅·시각화·테스트 실습 워크스페이스

ROS 2 Jazzy, 합성 데이터만 사용한다. `cmd_synth`는 실장비에 연결하지 않는다.

- `ch16_basic` (ament_python): signal_publisher, listener,
  marker_publisher, fault_node, rules.py, launch 2종, RViz2 설정
- `ch16_safety_cpp` (ament_cmake): 정지거리 안전 로직 + gtest
- 네임스페이스 `/ch16`, ROS_DOMAIN_ID 기본 46 (`tools/env.sh`)

```bash
bash tools/check.sh        # ROS 없이 rules 테스트
bash tools/build.sh        # colcon build
source tools/env.sh
ros2 launch ch16_basic demo.launch.py
```

TODO-1~5는 각 파일 주석과 실습 가이드를 따른다. RViz2·rqt 화면 표시는
현장 검증 항목이며 자동 판정에 쓰지 않는다.

## TODO 안내 (힌트·관련 슬라이드)

각 TODO의 기본 힌트와 관련 슬라이드 위치는 해당 파일 주석에 함께 적혀
있다. AI튜터 활용법은 워크스페이스 루트의 `AI튜터_활용안내.md`를 따른다.

- TODO-1 `marker_publisher` — 본편 S-14·S-15·S-31
- TODO-2 `student_exercise`·`fault_node` — 본편 S-17·S-32
- TODO-3 `student_exercise`·`ch16_safety_cpp/safety.hpp` — 본편 S-19·S-24
- TODO-4 `test_exercise`·`ch16_safety_cpp/test_safety.cpp` — 본편 S-10·S-19·S-24
- TODO-5 `test_integration.py` (심화, launch_testing) — 본편 S-10·S-35

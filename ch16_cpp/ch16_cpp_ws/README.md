# ch16_cpp_ws — CH16 디버깅·시각화·테스트 실습 워크스페이스 (C++판)

ROS 2 Jazzy, 합성 데이터만 사용한다. `cmd_synth`는 실장비에 연결하지 않는다.
Python판 `ch16_ws`와 노드·토픽·출력 계약(READY/RECEIVED/DONE)·TODO가
동일하며, 코드에는 Python과 비교 학습할 수 있도록 C++ 문법 주석을 달았다.
각 파일 상단에 Python 원본 경로가 적혀 있다.

- `ch16_basic_cpp` (ament_cmake): signal_publisher, listener,
  marker_publisher, fault_node, rules 라이브러리, launch 2종, RViz2 설정
- `ch16_safety_cpp` (ament_cmake): 정지거리 안전 로직 + gtest (기존 재사용)
- 네임스페이스 `/ch16`, ROS_DOMAIN_ID 기본 46 (`tools/env.sh`)

```bash
bash tools/check.sh        # 빌드 + gtest
bash tools/build.sh        # colcon build
source tools/env.sh
ros2 launch ch16_basic_cpp demo.launch.py
```

TODO-1~5는 각 파일 주석과 실습 가이드를 따른다. RViz2·rqt 화면 표시는
현장 검증 항목이며 자동 판정에 쓰지 않는다.

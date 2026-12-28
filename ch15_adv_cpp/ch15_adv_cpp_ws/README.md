# ch15_adv_cpp_ws — CH15 선택 심화 실습 워크스페이스 (C++판)

Python판 `ch15_adv_ws`의 C++ 대응판이다. LAB-A1~A8의 노드·토픽·
파라미터·launch·출력 계약은 Python판과 동일하며, 각 소스 파일 상단에
Python 원본 경로와 대응 관계를 적었다. C++ 문법 요소가 처음 등장하는
곳마다 Python과 비교하는 한국어 주석을 달았다.

| 패키지 | 실험 | 주요 실행 파일 |
|---|---|---|
| `ch15_adv_lifecycle_cpp` | LAB-A1 | `managed_node`, `lifecycle_manager`, `stack.launch.py` |
| `ch15_adv_launch_cpp` | LAB-A2, A4, A5 | `worker_node`, `watchdog_node`, `robot/supervised.launch.py`, YAML 계층 |
| `ch15_adv_perf` | LAB-A3 | C++ 컴포넌트 쌍(주석 보강), `perf_separate/composed.launch.py` |
| `ch15_adv_ops_cpp` | LAB-A3, A6, A7, A8 | `perf_check`, `build_measure`, `smoke_check`, `deps_check`, `diagnose` |

```bash
bash tools/check.sh          # rules gtest 3종
bash tools/build.sh          # colcon 빌드
source tools/env.sh
ros2 launch ch15_adv_lifecycle_cpp stack.launch.py &
ros2 run ch15_adv_lifecycle_cpp lifecycle_manager --mode bringup
ros2 launch ch15_adv_launch_cpp robot.launch.py use_sensor:=false use_planner:=false
ros2 launch ch15_adv_perf perf_composed.launch.py size_bytes:=2000000 count:=100
```

Docker 이미지 빌드·deb 생성은 CI 컨테이너 제약으로 의존성 점검
수준까지만 다룬다(HOLD, Python판과 동일). Starter TODO(TODO-A1~A10)는
각 패키지 `student_exercise.cpp`에 있으며, TODO마다 기본 힌트와 관련
심화 슬라이드 위치(ADV-S03~ADV-S11)를 주석으로 적어 두었다.
AI 튜터 활용법은 워크스페이스 루트의 `AI튜터_활용안내.md`를 참조하라. 완성본(Solution)은 강사용 자료에만
있으며 이 워크스페이스에 포함되지 않는다.

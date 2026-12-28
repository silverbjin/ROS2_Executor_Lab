# CH15 선택 심화 실습 워크스페이스 `ch15_adv_ws`

ROS 2 Jazzy / Ubuntu 24.04 기준, 합성 데이터만 사용한다. 본편 `ch15_ws`를
마친 학생이 실무 운영 문제(lifecycle 매니저 기동, launch 계층화, 합성
성능 측정, 프로세스 감독·복구, 파라미터 계층·동적 재설정, 빌드 최적화,
CI 스모크·패키징 점검, 기동 장애 진단)를 LAB-A1~A8로 다룬다. 실험
비교군·판정식 고정값은 `../CH15_ADV_CONTRACT_KO.md`를 따른다.
Nav2 본체는 설치하지 않고 매니저 패턴만 모사한다.

## 패키지

| 패키지 | 실험 | 주요 실행 파일 |
|---|---|---|
| `ch15_adv_lifecycle` | LAB-A1 | `managed_node`, `lifecycle_manager`, `stack.launch.py` |
| `ch15_adv_launch` | LAB-A2, A4, A5 | `worker_node`, `watchdog_node`, `robot/supervised.launch.py`, YAML 계층 |
| `ch15_adv_perf` | LAB-A3 | C++ 컴포넌트 쌍, `perf_separate/composed.launch.py` |
| `ch15_adv_ops` | LAB-A3, A6, A7, A8 | `perf_check`, `build_measure`, `smoke_check`, `deps_check`, `diagnose` |

## 빠른 시작

```bash
bash tools/check.sh          # ROS 없이 rules 단위 테스트
bash tools/build.sh          # colcon 빌드
source tools/env.sh
ros2 launch ch15_adv_lifecycle stack.launch.py &
ros2 run ch15_adv_lifecycle lifecycle_manager --mode bringup
ros2 launch ch15_adv_launch robot.launch.py use_sensor:=false use_planner:=false
ros2 launch ch15_adv_perf perf_composed.launch.py size_bytes:=2000000 count:=100
```

Docker 이미지 빌드·deb 생성은 CI 컨테이너 제약으로 의존성 점검
수준까지만 다룬다(HOLD). Starter TODO(TODO-A1~A10)는 각 패키지
`student_exercise.py`에 있으며, TODO마다 기본 힌트와 관련 심화
슬라이드 위치(ADV-S03~ADV-S11)를 주석으로 적어 두었다.
AI 튜터 활용법은 워크스페이스 루트의 `AI튜터_활용안내.md`를 참조하라. 완성본(Solution)은 강사용 자료에만
있으며 이 워크스페이스에 포함되지 않는다.

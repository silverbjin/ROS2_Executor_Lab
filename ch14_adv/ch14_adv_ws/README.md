# CH14 선택 심화 실습 워크스페이스 `ch14_adv_ws`

ROS 2 Jazzy / Ubuntu 24.04 기준, 합성 데이터만 사용한다. 본편 `ch14_ws`를
마친 학생이 실무 TF2 문제(표준 점검, URDF, 외인 오차, 다중 로봇, 시간
동기화, rosbag 재생, 운영 진단, 예외 패턴)를 LAB-A1~A8로 다룬다.
실험 비교군·판정식 고정값은 `../CH14_ADV_CONTRACT_KO.md`를 따른다.

## 패키지

| 패키지 | 실험 | 주요 실행 파일 |
|---|---|---|
| `ch14_adv_robot` | LAB-A1, A2 | `standard_check`, `joint_state_pub`, `robot.launch.py` |
| `ch14_adv_calib` | LAB-A3 | `extrinsic_broadcaster`, `calib.launch.py` |
| `ch14_adv_fleet` | LAB-A4, A5, A6 | `fleet_broadcaster`, `rotating_broadcaster`, `stamp_compare`, `fleet.launch.py` |
| `ch14_adv_ops` | LAB-A7, A8, 공통 조회 | `tf_probe`, `health_check`, `resilient_lookup` |

## 빠른 시작

```bash
bash tools/check.sh          # ROS 없이 rules 단위 테스트
bash tools/build.sh          # colcon 빌드
source tools/env.sh
ros2 launch ch14_adv_robot robot.launch.py pan_deg:=30.0
# 다른 터미널에서
source tools/env.sh
ros2 run ch14_adv_ops tf_probe --target map --source lidar_link --px 2.3
ros2 run ch14_adv_robot standard_check
python3 tools/preview.py     # 오차 예측 손계산 기준값
```

Starter TODO-A1~A10은 각 패키지 `student_exercise.py`에 있다. 각 TODO 옆
주석에 기본 힌트(방향만)와 관련 심화 슬라이드(ADV-Sxx) 위치를 적어
두었다. 막히면 워크스페이스 루트의 `AI튜터_활용안내.md`를 AI 챗봇에
붙여넣고 힌트 2회를 거쳐 학습하라. 완성본(Solution)은 강사용 자료에만
있으며 이 워크스페이스에 포함되지 않는다.

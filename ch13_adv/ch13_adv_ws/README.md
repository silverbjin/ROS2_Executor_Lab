# CH13 선택 심화 실습 워크스페이스 `ch13_adv_ws`

ROS 2 Jazzy / Ubuntu 24.04 기준, 합성 데이터만 사용한다. 본편 `ch13_ws`를
마친 학생이 실무 QoS·DDS 문제(센서 프로파일 설계, 손실·지연 튜닝, RMW
선택, Discovery Server, 도메인 분리, QoS 이벤트 알람, rosbag 기록 QoS,
토픽 설계 리뷰)를 LAB-A1~A8로 다룬다. 실험 비교군·판정식 고정값은
`../CH13_ADV_CONTRACT_KO.md`를 따른다.

## 패키지

| 패키지 | 실험 | 주요 실행 파일 |
|---|---|---|
| `ch13_adv_profile` | LAB-A1 | `stream_pub`, `stream_sub`, `profile_check` |
| `ch13_adv_network` | LAB-A2, A3 | `loss_proxy`, `rmw_probe`, `rmw_check`, 벤더 설정 XML |
| `ch13_adv_discovery` | LAB-A4, A5 | `discovery_check`, `node_pub`, `node_sub`, `domain_separation.launch.py` |
| `ch13_adv_ops` | LAB-A6, A7, A8 | `event_monitor`, `review_check`, bag QoS 오버라이드 YAML |

## 빠른 시작

```bash
bash tools/check.sh          # ROS 없이 rules 단위 테스트
bash tools/build.sh          # colcon 빌드
source tools/env.sh
ros2 run ch13_adv_profile profile_check --variant designed
ros2 run ch13_adv_profile profile_check --variant default
ros2 run ch13_adv_ops review_check --variant risky
```

네트워크 손실·지연은 실제망이 아닌 `loss_proxy`의 애플리케이션 계층
주입으로 재현한다. Starter TODO는 각 패키지 `student_exercise.py`에 있으며,
TODO별 기본 힌트와 관련 슬라이드 위치(심화 ADV-S03~S11, 본편 S-xx)가
같은 파일의 주석에 함께 있다. AI 튜터로 학습할 때는 동봉된
`AI튜터_활용안내.md`를 사용한다. 완성본(Solution)은 강사용 자료에만
있으며 이 워크스페이스에 포함되지 않는다.

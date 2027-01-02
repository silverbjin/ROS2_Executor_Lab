# LV2-D01 학생 가이드 — 응답과 안정성

## 오늘의 목표

- 개루프와 폐루프를 외란·모델 오차 관점에서 구분한다.
- 1차 응답에서 시정수 τ와 정상상태 이득 K를 구분한다.
- 2차 응답에서 고유진동수 ωn, 감쇠비 ζ와 네 지표를 읽는다.
- 극점 실수부·허수부로 안정성과 진동을 판정한다.
- 수치 코어로 예측하고 ROS 2 노드와 CSV 로그로 검증한다.

성취도는 1, 2, 3이다. D01에서는 OpenCR·Dynamixel 토크를 인가하지 않는다.

## 480분 운영

| 시간 | 구간 | 슬라이드 |
|---:|---|---|
| 0~20분 | 도입·목표·환경 확인 | S01~S05 |
| 20~70분 | 개루프·폐루프 | S06~S12 |
| 70~115분 | 전달함수 | S13~S17 |
| 115~175분 | 1차 응답 | S18~S25 |
| 175~235분 | 2차 응답 | S26~S34 |
| 235~285분 | 실습 1 | S35~S40 |
| 285~335분 | 안정성과 극점 | S41~S46 |
| 335~385분 | 피드백과 지연 | S47~S51 |
| 385~435분 | 실습 2 | S52~S53 |
| 435~480분 | 퀴즈·회고 | S54~S55 |

## 핵심 규약

- 시간 단위는 s, 각주파수 단위는 rad/s다.
- 오차는 `e = r - y`다.
- 상승시간은 최종값 10~90%, 정착시간은 ±2% 밴드 기준이다.
- 수치 앵커는 순수 Python 코어에서 판정한다.
- ROS 로그는 타이머 지터와 통신 지연을 고려해 경향과 인과관계로 판정한다.
- 학생·팀마다 서로 다른 `ROS_DOMAIN_ID`를 사용한다.

## TODO 순서

| TODO | 내용 | 슬라이드 |
|---|---|---|
| TODO 1 | `first_order_step` | S21 |
| TODO 2 | `second_order_step` | S30 |
| TODO 3 | `response_metrics` | S33 |
| TODO 4 | ROS 플랜트 상태 적분 | S37 |
| TODO 5 | 오차·비례 제어·지연 버퍼 | S39 |
| TODO 6 | `second_order_poles`, `classify_poles` | S45 |
| TODO 7 | `closed_loop_poles` | S50 |
| TODO 8 | CSV 지표와 안정성 경향 판정 | S53 |

각 TODO를 시작하기 전에 예측과 근거를 워크북에 적는다. Starter의 기본 힌트와 슬라이드 위치를 먼저 확인한다.

## 실행

```bash
python3 -m pip install -r requirements.txt
python3 -m pytest -q
python3 -m core.visualize --output-dir output

export ROS_DOMAIN_ID=42
cd ros2_ws
colcon build --symlink-install
source install/setup.bash
ros2 launch lv2_d01_response_ros d01_response.launch.py
```

다른 터미널에서 토픽을 확인한다.

```bash
export ROS_DOMAIN_ID=42
ros2 topic list
ros2 topic echo /d01/output
ros2 bag record /d01/reference /d01/control /d01/output /d01/error /d01/disturbance
```

ROS 2 실행이 막히면 `data/fallback_response.csv`로 TODO 8과 분석 게이트를 수행한다.

## 수준별 경로

- 초급: 1차·2차 응답, 지표 판독, 극점 부호 판정
- 중급: 감쇠비·게인 스윕, 극점 이동과 응답 변화 연결, Pi 분산 실행
- 고급: 한계 이득 탐색, 지연이 허용 게인을 낮추는 사례 분석, 회귀 테스트

실제 하드웨어에서 발진을 재현하지 않는다.

## 오류 진단 순서

1. 목표값, 출력, 오차, 제어 입력을 같은 시간축에서 본다.
2. 단위와 최종값 기준을 확인한다.
3. 게인과 지연 파라미터를 확인한다.
4. 극점 실수부와 응답 진폭 변화를 대조한다.
5. 수정 뒤 pytest와 로그 분석을 다시 실행한다.

## 제출물

- 구현 코드와 pytest 로그
- 1차·2차 응답, 극점, 게인 스윕 그래프
- ROS 2 CSV 또는 제공 CSV 분석 결과
- `report.md`
- 미니 퀴즈 답안과 워크북

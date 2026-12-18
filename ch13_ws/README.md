# CH13 훈련생 실습 가이드
## ROS 2 Jazzy에서 QoS 불일치와 늦은 접속을 재현하고 고치기

Ubuntu 24.04, ROS 2 Jazzy, Bash 기준입니다. 한 PC의 터미널 A와 B에서 노드를 나눠 실행합니다. 합성 데이터만 사용하며 물리 로봇, Gazebo, 카메라는 사용하지 않습니다. 전체 설명은 `CH13_Jazzy_Lab_Guide_R01_KO.md`를 보세요.

**먼저 기대 결과를 한 줄로 적으세요.** 예를 들어 “발행자는 Best-Effort로 계속 보내지만, Reliable 구독자는 한 건도 받지 못한다”입니다. 발행 횟수와 수신 횟수를 따로 세어야 QoS 문제인지 발행 자체의 문제인지 구분할 수 있습니다.

### 내 경로 선택

| 경로 | 출발 기준 | 실행 패키지 | 수업 후 제시할 증거 |
|---|---|---|---|
| 1 기초, 강의 4~14장 | 발행자와 구독자를 실행해 본 적이 있다 | ch13_basic | Reliable 구독 수신 0건 로그, Best-Effort로 바꾼 뒤의 RX 로그 |
| 2 중급, 강의 15~21장 | QoS 프로파일을 코드에서 본 적이 있다 | ch13_state | 늦게 띄운 두 구독자의 수신 대조 로그 |
| 3 심화, 강의 29~34장 | 토픽별 설계를 근거와 함께 설명하고 싶다 | ch13_watchdog | deadline 감지 로그, 토픽 설계표 출력 |

세 경로는 각각 독립적으로 시작할 수 있습니다. 토픽은 `/ch13/scan_summary`, `/ch13/map_state`, `/ch13/heartbeat`입니다.

### 180분 운영안

| 경과 시간 | 활동 | 남길 기록 |
|---|---|---|
| 0~20분 | 1절 환경과 원본 확인 | 3개 패키지와 실행 이름 |
| 20~40분 | 2절 공통 실습: 호환성 예측 | 호환성 표 예측과 대조 |
| 40~65분 | 선택 경로 원본 실행 | 발행·수신 횟수 로그 |
| 65~75분 | 휴식 | 노드 종료 |
| 75~120분 | 선택 경로 응용 A/B | 수정 전후 로그 |
| 120~130분 | 휴식 | 로그 보관 |
| 130~155분 | 6절 수정과 재빌드 검증 | 테스트 결과와 재실행 로그 |
| 155~180분 | 7절 문제 해결과 기록 | 제출 기록표 |

## 1. 다운로드부터 빌드까지

`CH13_Jazzy_Lab_WS.zip`을 홈 또는 다운로드 폴더에 저장하고, 새 터미널에서 아래 블록을 통째로 실행합니다. 한 경로만 하려면 첫 줄의 `all`을 `1`, `2`, `3` 중 하나로 바꿉니다. 기존 폴더가 있으면 덮어쓰지 않습니다.

```bash
LEVEL=all
(
  set -e
  test -f /opt/ros/jazzy/setup.bash || { echo 'ROS 2 Jazzy 설치를 먼저 확인하세요'; exit 1; }
  file=CH13_Jazzy_Lab_WS.zip
  archive=''
  for folder in "$(xdg-user-dir DOWNLOAD 2>/dev/null || true)" "$HOME/다운로드" "$HOME/Downloads" "$HOME"; do
    if [ -n "$folder" ] && [ -f "$folder/$file" ]; then archive="$folder/$file"; break; fi
  done
  test -f "$archive" || { echo 'ZIP 이름과 저장 경로를 확인하세요'; exit 1; }
  test ! -e "$HOME/ch13_ws" || { echo '기존 폴더는 보존했습니다. 재빌드는 6절을 보세요'; exit 1; }
  sudo apt update
  sudo apt install -y unzip build-essential python3-colcon-common-extensions python3-pytest \
    ros-jazzy-ros-base ros-jazzy-rclpy ros-jazzy-std-msgs ros-jazzy-ros2topic
  unzip -q "$archive" -d "$HOME"
  cd "$HOME/ch13_ws"
  bash tools/check.sh
  bash tools/build.sh "$LEVEL"
)
```

**통과 기준** — `tools/check.sh`에서 4개씩 세 묶음의 테스트가 OK이고, 빌드 뒤 실행 이름이 출력되어야 합니다. 기초는 `sensor_pub`, `sensor_sub`, 중급은 `state_pub`, `state_sub`, 심화는 `heartbeat_pub`, `watchdog_sub`, `qos_design`입니다.

### 별도 연습용 계산기

`ch13_ws` 폴더에서 `python3 tools/preview.py`를 실행하면 ROS 없이 호환성 표, 늦은 접속 판정, 큐 모델, 설계표, deadline 판정을 볼 수 있습니다. 이 계산기는 메시지를 전송하지 않습니다.

### 터미널 A와 B에서 각각 한 번

```bash
source ~/ch13_ws/tools/env.sh
ros2 pkg executables ch13_basic
ros2 pkg executables ch13_state
ros2 pkg executables ch13_watchdog
```

양쪽의 ROS는 jazzy, DOMAIN은 서로 같아야 합니다. 기본 도메인은 13입니다.

이후 ROS 출력은 코드에 따른 **예상값**입니다. CLI 표시 형식에 따라 공백과 정책 표기는 달라집니다.

## 2. 공통 실습 | 호환성 표를 먼저 예측하기

“구독자의 요구가 발행자보다 엄격하면 연결되지 않는다”를 기준으로, Reliability 4조합과 Durability 4조합의 연결 여부를 먼저 적고 `python3 tools/preview.py` 출력과 대조하세요. Durability에서는 연결 가능 여부와 이전 메시지 수신 여부가 서로 다른 질문입니다. 발행자 transient_local + 구독자 volatile은 연결은 되지만 이전 메시지는 받지 못합니다.

## 3. 기초 패키지 — 토픽은 맞는데 왜 안 올까요?

터미널 A에서 발행자를 켭니다.

```bash
source ~/ch13_ws/tools/env.sh
ros2 run ch13_basic sensor_pub
```

터미널 B에서 Reliable 구독자를 약 5초 실행한 뒤 Ctrl+C로 종료하고, 이어서 Best-Effort 구독자를 실행합니다.

```bash
source ~/ch13_ws/tools/env.sh
ros2 run ch13_basic sensor_sub reliable
ros2 run ch13_basic sensor_sub best_effort
```

| 구독자 인자 | 기대하는 값 |
|---|---|
| reliable | RX 없음, DONE received=0. 환경에 따라 INCOMPATIBLE_QOS 줄이 보일 수 있음 |
| best_effort | RX가 TX 순번을 따라 증가, DONE received가 1 이상 |

진단은 `ros2 topic info /ch13/scan_summary --verbose`로 양쪽 Reliability를 확인합니다.

- **응용 A** — `src/ch13_basic/ch13_basic/rules.py`의 `SENSOR_RELIABILITY`를 `'reliable'`로 바꾸고 재빌드하면 두 구독자 모두 받아야 합니다. 확인 뒤 되돌리세요.
- **응용 B** — 같은 파일의 `SENSOR_DEPTH`를 1로, `PUBLISH_PERIOD_S`를 0.1로 바꾸고 `ros2 topic info /ch13/scan_summary --verbose`의 depth 표기와 TX 간격을 확인합니다. 확인 뒤 되돌리세요.

## 4. 중급 패키지 — 늦게 온 구독자는 이전 상태를 받을까요?

터미널 A에서 상태 발행자를 켜고 TX 한 줄을 확인합니다. 발행자를 끄지 마세요.

```bash
source ~/ch13_ws/tools/env.sh
ros2 run ch13_state state_pub
```

터미널 B에서 구독자를 늦게 띄워 대조합니다. 각 실행은 약 5초 뒤 Ctrl+C로 종료합니다.

```bash
source ~/ch13_ws/tools/env.sh
ros2 run ch13_state state_sub volatile
ros2 run ch13_state state_sub transient_local
```

| 구독자 인자 | 기대하는 값 |
|---|---|
| volatile | RX 없음, DONE received=0 |
| transient_local | RX 1 map_state version=1 rooms=3, DONE received=1 |

- **응용 A** — `src/ch13_state/ch13_state/rules.py`의 `STATE_DURABILITY`를 `'volatile'`로 바꾸면 Transient Local 구독자도 받지 못해야 합니다. 확인 뒤 되돌리세요.
- **응용 B** — `STATE_DEPTH`를 2로 바꾸고 `state_pub.py`의 `publish_once`에 두 번째 발행 `String(data='map_state version=2 rooms=3')`를 추가하면, 늦게 띄운 구독자가 두 건을 받아야 합니다. 확인 뒤 되돌리세요.

## 5. 심화 패키지 — 침묵이 고장인지 어떻게 알까요?

```bash
source ~/ch13_ws/tools/env.sh
ros2 run ch13_watchdog qos_design
```

`/scan`, `/cmd_vel`, `/map`, `/battery_state`, `/image` 다섯 행과 `DESIGN OK topics=5`가 출력되어야 합니다.

터미널 A에서 구독자를, B에서 3초 뒤 발행을 멈추는 heartbeat를 켭니다.

```bash
source ~/ch13_ws/tools/env.sh
ros2 run ch13_watchdog watchdog_sub
```

```bash
source ~/ch13_ws/tools/env.sh
ros2 run ch13_watchdog heartbeat_pub --stop-after 3
```

B에 STOPPED가 나온 뒤 약 0.5초부터 A에 DEADLINE_MISSED가 출력되어야 합니다. 약 5초 더 기다린 뒤 양쪽을 Ctrl+C로 종료하고 DONE 줄의 received와 missed를 기록하세요.

- **응용 A** — `src/ch13_watchdog/ch13_watchdog/rules.py`의 `DEADLINE_S`를 1.0으로 바꾸면 감지 시점이 늦어져야 합니다. 확인 뒤 되돌리세요.
- **응용 B** — 같은 파일의 `RECOMMENDED`에 `/odom` 항목을 근거와 함께 추가하면 `DESIGN OK topics=6`이 나와야 합니다. 확인 뒤 지우세요.

## 6. 원본 검사, 수정과 재빌드

수정 전후 모두 워크스페이스 루트에서 실행합니다.

```bash
cd ~/ch13_ws
bash tools/check.sh
bash tools/build.sh all
```

새 터미널에서 `source ~/ch13_ws/tools/env.sh`를 읽은 뒤 해당 경로를 다시 실행합니다. QoS 설정은 엔드포인트를 만들 때 정해지므로, 값을 바꾼 뒤에는 양쪽 노드를 모두 재시작해야 합니다. 바꾼 파일과 상수, 전후 값을 기록하고, 응용이 끝나면 원래대로 되돌려 원본 상태인지 확인하세요.

## 7. 문제 해결과 기록

| 증상 | 먼저 확인할 사항 | 복구 |
|---|---|---|
| 패키지를 찾지 못함 | ros2 pkg prefix ch13_basic, 현재 폴더 | 새 창에서 env.sh를 읽고 빌드했는지 확인 |
| 발행은 되는데 수신 0건 | ros2 topic info 토픽 --verbose의 양쪽 정책 | 구독자 요구가 발행자보다 엄격한지 대조 |
| 늦게 띄웠는데 상태를 못 받음 | 발행자가 살아 있는지, 양쪽 Durability | 발행자 TX 확인 뒤 transient_local 구독자 실행 |
| DEADLINE_MISSED가 정상 구간에도 발생 | 발행 주기와 deadline 값 | rules.py의 두 상수를 함께 확인 |
| 값을 바꿨는데 동작이 그대로 | 노드 재시작 여부 | 노드 종료, 새 창에서 env.sh, 재빌드 후 재실행 |

### 제출 기록표

| 질문 | 내 답과 증거 |
|---|---|
| 무엇이 바뀌어야 하고 무엇이 그대로여야 하나요? | |
| 원본에서 그 결과를 결정하는 파일, 함수와 조건은 무엇인가요? | |
| 같은 입력에서 원본과 수정본의 실제 로그는 어떻게 달랐나요? | |
| 경계값이나 잘못된 입력 한 건은 어떻게 처리됐나요? | |
| `ros2 topic info --verbose`에서 확인한 양쪽 정책은 무엇인가요? | |
| 같은 결과를 얻기 위해 다른 노드도 수정해야 했나요? 이유는 무엇인가요? | |

### 참고 자료와 검증 범위

- 강의 슬라이드 CH13 4~34장, 특히 호환성 22~28장과 설계·심화 29~34장.
- [Jazzy QoS 튜토리얼](https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/About-Quality-of-Service-Settings.html), [QoS 개념 설명](https://docs.ros.org/en/jazzy/Concepts/Intermediate/About-Quality-of-Service-Settings.html)

작성 환경에서는 ROS 없는 단위 테스트 12개와 `tools/preview.py` 출력, Python 문법 검사를 수행했습니다. 제작 환경에 ROS 2 Jazzy가 없어 실제 빌드와 DDS 송수신은 미검증이며, 예상 출력은 코드에 따른 예상값입니다.

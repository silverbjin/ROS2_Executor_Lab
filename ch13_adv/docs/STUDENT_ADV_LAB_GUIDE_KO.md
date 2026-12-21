# CH13 선택 심화 훈련생 실습 가이드 R01
## ROS 2 Jazzy 실무 QoS·DDS — 자율학습 슬라이드와 함께 혼자 진행하기

Ubuntu 24.04, ROS 2 Jazzy, Bash 기준입니다. 본편 CH13 실습 중급
이상을 마친 학생을 대상으로 하며, 자율학습 슬라이드 ADV-S01~S12
(예상 90분)와 심화 워크북 3양식을 함께 사용합니다. 합성 데이터만
사용하며 물리 로봇·실센서·실제 무선망은 사용하지 않습니다.
네트워크 손실·지연은 애플리케이션 계층 프록시로 주입하므로
학생 PC와 CI에서 같은 판정을 합니다. 판정은 CLI·로그 증거로 합니다.

**먼저 현장 증상을 한 줄로 명세하세요.** 예를 들어 "Wi-Fi 구간에서
영상이 끊긴다 — 정책 문제인가, 발견 문제인가, 기록 문제인가"입니다.
자기 점검·설계 판단은 AI에게 묻기 전에 워크북에 먼저 기록합니다
(Zone A). 예상값과 실제값을 섞어 쓰지 마세요.

### 심화 학습 목표

- ALO-01: 센서 스트림 특성으로 QoS 프로파일을 설계하고 근거를 표로 남긴다.
- ALO-02: 손실·지연 환경에서 Reliability·History·depth 선택의 영향을 측정으로 비교한다.
- ALO-03: DDS 벤더·RMW 선택 기준과 설정 파일 적용 위치를 설명하고 교체 전후를 검증한다.
- ALO-04: 멀티캐스트 불가 환경에서 Discovery Server로 노드 발견을 복구한다.
- ALO-05: ROS_DOMAIN_ID·네임스페이스로 통신을 분리하고 분리 실패를 진단한다.
- ALO-06: QoS 이벤트를 구독해 모니터링·알람으로 연결한다.
- ALO-07: rosbag 기록 QoS 오버라이드로 기록 누락을 재현·수정한다.
- ALO-08: 토픽 목록을 설계 리뷰 체크리스트로 점검하고 위험을 우선순위로 보고한다.
- ALO-09: 프로파일 변경을 측정→변경→회귀 검증 절차로 수행하고 기록을 남긴다.

### 자율학습·실습 진행표 (표준 경로 210분)

2회 분할을 권장합니다. 1회차 ADV-S01~S06 + LAB-A1~A4,
2회차 ADV-S07~S12 + LAB-A5~A8. 실무 경험자는 ADV-S01의
"진단 우선" 경로(자기 점검 먼저, 틀린 장만 읽기)를 쓸 수 있습니다.

| 구간 | 분 | 활동 | 남길 기록 | Zone |
|---|---:|---|---|---|
| ADV-S01~S12 | 90 | 자율학습: 읽음·점검·실습 연결 체크 | 워크북 진도표, 힌트 사용 기록 | A/B |
| LAB-A1 | 20 | 센서 프로파일 설계·검사·송수신 | 설계표와 근거, RESULT | A→C |
| LAB-A2 | 25 | 손실·지연 튜닝 비교 측정 | Evidence 비교 실험 | A→C |
| LAB-A3 | 15 | RMW 교체·설정 파일 검증 | 식별자 로그, CONFIG_OK | B |
| LAB-A4 | 15 | Discovery Server 발견 복구 | 차단/복구 수신 증거 | B/C |
| LAB-A5 | 10 | 도메인·네임스페이스 분리 | 간섭/격리 증거 | A→C |
| LAB-A6 | 15 | QoS 이벤트 알람 | ALARM 로그, 분류표 | B/C |
| LAB-A7 | 10 | rosbag 기록 QoS | bag info 건수 대조 | A→C |
| LAB-A8 | 10 | 토픽 설계 리뷰·회고 | 리뷰 보고서, Learning Log | A |

합계 실습 120분, 휴식은 별도입니다. 환경 구축이 길어지면 변형
과제(TODO 심화)를 줄이고 필수 판정을 지킵니다.

### 막혔을 때

1. 슬라이드 힌트를 H1→H2→H3 순서로 한 단계씩만 열고, 사용한
   단계를 워크북 진도표에 기록하세요. 힌트 사용은 감점이 아닙니다.
2. 자기 점검 답은 다음 장 하단 "지난 점검 확인"에서 대조하세요.
   같은 장에서 답을 찾으려 하지 마세요.
3. 힌트 H3까지 봤는데도 10분 이상 진전이 없거나, 환경 오류가
   재현되면 강사에게 질의하세요. 질의할 때는 증상 한 줄, 실행한
   명령, 실제 출력(RESULT/ALARM 줄)을 함께 제시하세요.

## 1. 다운로드부터 빌드까지

1. `CH13_Jazzy_Adv_Lab_WS.zip`을 홈 또는 다운로드 폴더에 저장합니다.
   ZIP 안에는 `ch13_adv_ws/` 워크스페이스만 들어 있습니다.
2. Jazzy가 준비된 PC에서 새 터미널을 엽니다. 본편 워크스페이스를
   불러오지 않습니다.
3. 아래 블록을 통째로 실행합니다. 기존 `~/ch13_adv_ws`가 있으면
   덮어쓰지 않고 멈춥니다.

```bash
(
  set -e
  test -f /opt/ros/jazzy/setup.bash || { echo 'ROS 2 Jazzy 설치를 먼저 확인하세요'; exit 1; }
  file=CH13_Jazzy_Adv_Lab_WS.zip
  archive=''
  for folder in "$(xdg-user-dir DOWNLOAD 2>/dev/null || true)" "$HOME/다운로드" "$HOME/Downloads" "$HOME"; do
    if [ -n "$folder" ] && [ -f "$folder/$file" ]; then archive="$folder/$file"; break; fi
  done
  test -f "$archive" || { echo 'ZIP 이름과 저장 경로를 확인하세요'; exit 1; }
  test ! -e "$HOME/ch13_adv_ws" || { echo '기존 폴더는 보존했습니다'; exit 1; }
  sudo apt update
  sudo apt install -y unzip python3-colcon-common-extensions \
    ros-jazzy-ros-base ros-jazzy-rclpy ros-jazzy-launch-ros \
    ros-jazzy-rosbag2 ros-jazzy-ros2bag \
    ros-jazzy-rosbag2-storage-default-plugins \
    ros-jazzy-rmw-cyclonedds-cpp
  unzip -q "$archive" -d "$HOME"
  cd "$HOME/ch13_adv_ws"
  bash tools/check.sh
  bash tools/build.sh
)
```

**통과 기준** — `tools/check.sh`에서 단위 테스트 15개(profile 4,
network 4, discovery 4, ops 3)가 모두 OK이고, 빌드는 패키지 4개
(ch13_adv_profile, ch13_adv_network, ch13_adv_discovery,
ch13_adv_ops)가 성공해야 합니다. `fastdds` 도구는 Jazzy 기본
설치에 포함돼 있습니다(`which fastdds`로 확인).

터미널마다 환경을 불러옵니다. 기본 `ROS_DOMAIN_ID`는 53으로,
본편 실습과 발견이 섞이지 않게 분리돼 있습니다.

```bash
cd ~/ch13_adv_ws
source tools/env.sh
```

launch 실행법 최소 안내: `ros2 launch <패키지> <launch 파일>`
형식이며, 종료는 Ctrl+C입니다. 아래 실험은 터미널을 여러 개
사용합니다. 각 터미널에서 `source tools/env.sh`를 먼저 실행하세요.
예상 출력의 수치(수신 개수·나이)는 PC 부하에 따라 달라질 수
있으며, 통과 기준은 판정식 형태로 제시합니다.

## 2. LAB-A1 센서 프로파일 설계 (20분, ADV-S03)

실행 전에 camera·lidar·imu·state·command 다섯 스트림의
Reliability·depth·Durability·deadline을 워크북에 예측해 적으세요.

```bash
ros2 run ch13_adv_profile profile_check --variant designed
ros2 run ch13_adv_profile profile_check --variant default
# 터미널 2 (구독 먼저)
ros2 run ch13_adv_profile stream_sub --duration 8
# 터미널 1 (발행)
ros2 run ch13_adv_profile stream_pub --rate 30 --count 90 --warmup-sec 2
```

**예상 출력 형식** — 검사기는 `VIOLATION <코드>` 줄 뒤에
`RESULT variant=... violations=<개수> verdict=...` 한 줄,
구독자는 `RESULT topic=... received=<개수> mean_age_ms=<값> ...`
한 줄을 냅니다.

**통과 기준** — 설계표 violations=0, 기본표 violations≥4로
갈리고, 설계 프로파일 스트림 수신 ≥75/90, mean_age ≤100 ms이며,
특성→선택 근거를 문장으로 남겼습니다. TODO-A1~A3을 기록하세요.

## 3. LAB-A2 손실·지연 튜닝 (25분, ADV-S04·S10)

손실 30%에서 수신율과 데이터 나이가 어떻게 될지, 재전송을
붙이면 무엇이 달라질지 먼저 예측하세요. 세 조건을 같은 순서
(구독 → 프록시 → 발행)로 측정합니다.

```bash
# 조건 1 무손실 / 조건 2 손실 30% / 조건 3 손실+재전송 모사
# 터미널 3 (구독)
ros2 run ch13_adv_profile stream_sub --duration 12
# 터미널 2 (프록시: 조건별로 --drop-pct/--retry-ms 변경)
ros2 run ch13_adv_network loss_proxy --drop-pct 0 --delay-ms 50
ros2 run ch13_adv_network loss_proxy --drop-pct 30 --delay-ms 50
ros2 run ch13_adv_network loss_proxy --drop-pct 30 --delay-ms 50 --retry-ms 500
# 터미널 1 (발행: 프록시 입력 토픽으로)
ros2 run ch13_adv_profile stream_pub --topic /ch13_adv/raw \
  --rate 20 --count 100 --warmup-sec 2
```

**통과 기준** — 무손실 수신 ≥95/100, 손실 수신 55~80(기대 70),
재전송 모사 수신 ≥95이면서 mean_age가 손실 조건보다 ≥80 ms 크고
stale(>500 ms) ≥20입니다. "재전송은 수신율을 회복하지만 오래된
데이터를 만든다"를 자기 측정값으로 설명하세요. 재전송 모사는
애플리케이션 계층 모사이며 실제 DDS 재전송 타이밍과 동일하지
않습니다. TODO-A4·A6을 기록하세요.

## 4. LAB-A3 RMW 교체·설정 (15분, ADV-S05)

```bash
ros2 run ch13_adv_network rmw_probe
RMW_IMPLEMENTATION=rmw_cyclonedds_cpp ros2 run ch13_adv_network rmw_probe
ros2 run ch13_adv_network rmw_check
```

**통과 기준** — 가용 RMW마다 자기 송수신 수신 ≥15/20이고
식별자 로그가 지정한 RMW와 일치하며, 벤더 XML 2종이
`CONFIG_OK`입니다. Cyclone DDS 설치가 안 되는 PC에서는 해당
항목을 HOLD로 기록하세요(FAIL이 아닙니다). 교체 판단 체크와
TODO-A5를 기록하세요.

## 5. LAB-A4 Discovery Server (15분, ADV-S06)

발견 차단(자동 발견 OFF, 서버 없음)에서는 수신 0이, 서버 경유
에서는 수신이 되는지 대조합니다. 순수 서버 경유에는 환경변수만이
아니라 CLIENT 프로파일 XML이 필요합니다.

```bash
# 터미널 1 (서버)
fastdds discovery -i 0 -l 127.0.0.1 -p 11811
# 터미널 2·3 (클라이언트: 프로파일 + 서버 지정)
export ROS_AUTOMATIC_DISCOVERY_RANGE=OFF
export ROS_DISCOVERY_SERVER=127.0.0.1:11811
export FASTDDS_DEFAULT_PROFILES_FILE=$HOME/ch13_adv_ws/src/ch13_adv_discovery/config/fastdds_client_profile.xml
ros2 run ch13_adv_discovery node_sub --duration 10
ros2 run ch13_adv_discovery node_pub --count 20 --warmup-sec 2
ros2 run ch13_adv_discovery discovery_check
```

**통과 기준** — 차단 조건 수신 0, 서버 경유 수신 ≥15/20입니다.
환경변수만 지정한 조건도 시험해 보고 결과를 기록하세요.
TODO-A7을 기록하세요.

## 6. LAB-A5 도메인·네임스페이스 분리 (10분, ADV-S07)

```bash
# 같은 도메인(간섭) vs 다른 도메인(격리): 터미널마다 ROS_DOMAIN_ID 지정
ROS_DOMAIN_ID=61 ros2 run ch13_adv_discovery node_sub --duration 8
ROS_DOMAIN_ID=61 ros2 run ch13_adv_discovery node_pub --count 20 --warmup-sec 2
ROS_DOMAIN_ID=62 ros2 run ch13_adv_discovery node_pub --count 20 --warmup-sec 2
# 네임스페이스 분리 예시
ros2 launch ch13_adv_discovery domain_separation.launch.py
ros2 run ch13_adv_discovery node_sub --namespace /robot1 --duration 8
```

**통과 기준** — 일치 조건 수신 ≥15/20, 다른 도메인·네임스페이스
불일치 수신 0입니다. 4개 조 분리 설계표(TODO-A8)를 완성하세요.

## 7. LAB-A6 QoS 이벤트 알람 (15분, ADV-S08)

```bash
# incompatible: Best-Effort 발행 vs Reliable 모니터
ros2 run ch13_adv_ops event_monitor --reliability reliable --duration 10
ros2 run ch13_adv_profile stream_pub --reliability best_effort \
  --rate 10 --count 50 --warmup-sec 2
# deadline: 300 ms 계약 후 발행 중단
ros2 run ch13_adv_ops event_monitor --deadline-ms 300 --duration 10
ros2 run ch13_adv_profile stream_pub --rate 10 --count 20 --warmup-sec 2
# liveliness: lease 1 s, 발행 종료 후 관찰
ros2 run ch13_adv_ops event_monitor --liveliness-lease-ms 1000 --duration 12
ros2 run ch13_adv_profile stream_pub --liveliness-lease-ms 1000 \
  --rate 10 --count 20 --warmup-sec 2
```

**통과 기준** — 모니터가 `ALARM event=incompatible_qos ...`와
`ALARM event=deadline_missed ...`를 토픽과 함께 기록합니다(필수).
liveliness_changed도 기록을 시도하세요. message_lost는 본 모듈
검수에서 재현되지 않아 HOLD이며, 정책 분류(TODO-A9)까지만
요구합니다.

## 8. LAB-A7 rosbag 기록 QoS (10분, ADV-S09)

```bash
# Best-Effort 스트림 발행 (터미널 1)
ros2 run ch13_adv_profile stream_pub --rate 20 --count 200 --warmup-sec 2
# 잘못된 오버라이드(Reliable)로 기록 (터미널 2, Ctrl+C로 종료)
ros2 bag record --qos-profile-overrides-path \
  src/ch13_adv_ops/config/bag_qos_override_wrong.yaml \
  -o adv_bag_wrong /ch13_adv/stream
ros2 bag info adv_bag_wrong
# 올바른 오버라이드(Best-Effort)로 기록
ros2 bag record --qos-profile-overrides-path \
  src/ch13_adv_ops/config/bag_qos_override.yaml \
  -o adv_bag_ok /ch13_adv/stream
ros2 bag info adv_bag_ok
```

**통과 기준** — 잘못된 오버라이드 기록 0건, 올바른 오버라이드
기록 ≥1건으로 갈립니다. Transient Local 상태 토픽의 기본 기록
결과도 증거로 기록하세요. bag 기록은 Ctrl+C로 종료해야
metadata가 확정됩니다.

## 9. LAB-A8 토픽 설계 리뷰 (10분, ADV-S11·S12)

표에서 위험 3개를 먼저 지목한 뒤 검사기와 대조하세요.

```bash
ros2 run ch13_adv_ops review_check --variant risky
ros2 run ch13_adv_ops review_check --variant fixed
```

**통과 기준** — 위험표 violations≥5이고 항목 코드가 지목되며,
수정표 violations=0입니다. 위험을 우선순위(연결 불가 > 안전 >
품질)로 보고하고 TODO-A10과 Learning Log를 완성하세요.

## 10. 문제 해결과 기록

| 증상 | 먼저 확인할 것 |
|---|---|
| 수신이 0건 | 양쪽 ROS_DOMAIN_ID, 발견 범위, QoS 호환성(RxO) 순서로 확인 |
| 초기 샘플 유실 | 구독자를 먼저 켜고 발행자 `--warmup-sec 2`를 줬는지 확인 |
| bag 기록 0건 | 오버라이드 reliability가 발행 제안보다 엄격하지 않은지 확인 |
| 서버 경유 발견 실패 | CLIENT 프로파일 XML 지정 여부(환경변수만으로는 부족) |
| 잔류 프로세스 | Ctrl+C로 정리하고 RESULT 줄이 나왔는지 확인 |

제출물은 프로파일 설계표, 튜닝 측정 리포트, 이벤트 알람 로그,
리뷰 보고서, 워크북 3양식입니다. 판정은 로그·수치 증거로 하며
자기 보고만으로 통과하지 않습니다. FAIL/HOLD/NOT_RUN도 지우지
않고 그대로 남기세요.

## 참고 자료와 검증 범위

- ROS 2 공식 문서(QoS, Discovery Server), Fast DDS·Cyclone DDS 문서.
- 본 가이드의 판정식은 Lab CI 검수(실행 #29, PASS 22개+HOLD 1
  message_lost)에서 실측으로 확인된 형태입니다. 실제 무선망·VPN·
  방화벽 환경, 실물 센서, 학생 PC 재현은 NOT_RUN입니다.

## HOLD 확정·해소 후속 갱신 (2026-12-21)

Bae 승인으로 아래 기본값을 확정했다. 위 본문의 과거 HOLD·결정 대기
기록은 이력으로 보존하며, 현재 상태는 이 절이 대체한다.

- 심화 통과 기준(CH13~CH16 공통): 총점 70점 이상 통과, 회귀 검증
  항목이 배점의 절반 미만이면 총점과 무관하게 재수행(CH16 안전 정지
  미설계 포함), 본편 무가산, 재수행은 미충족 항목만, 통과/재수행
  2단계로 기록한다.
- 원문·그림 재배포 권리: 자체 도식 대체·원문 비공개를 확정 운영
  방침으로 유지한다. 권리 확인 전까지 공개 범위를 확대하지 않는다.
- message_lost 이벤트 재현 HOLD는 해소됐다. 공유메모리 전송을 끈
  UDP 조건(FASTDDS_BUILTIN_TRANSPORTS=UDPv4)에서 실제 패킷 손실 시
  이벤트가 발화함을 Lab CI 실행 #61에서 확인했고, 알람 4종
  (incompatible·deadline·liveliness·message_lost) 모두 PASS다.
  Cyclone DDS는 실제 손실에도 이벤트가 없어 미지원으로 본다.

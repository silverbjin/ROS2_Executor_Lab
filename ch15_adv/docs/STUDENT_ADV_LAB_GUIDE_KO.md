# CH15 선택 심화 훈련생 실습 가이드 R01
## ROS 2 Jazzy 실무 Lifecycle·Composition·빌드·실행 — 자율학습 슬라이드와 함께 혼자 진행하기

Ubuntu 24.04, ROS 2 Jazzy, Bash 기준입니다. 본편 CH15 실습
Standard 이상을 마친 학생을 대상으로 하며, 자율학습 슬라이드
ADV-S01~S12(예상 90분)와 심화 워크북 3양식을 함께 사용합니다.
합성 데이터만 사용하며 물리 로봇·실센서는 사용하지 않습니다.
Nav2 본체는 설치하지 않고 lifecycle 매니저 패턴만 모사합니다.
장애·복구 실험은 프로세스 종료·전이 실패 주입으로 재현하므로
학생 PC와 CI에서 같은 판정을 합니다. 판정은 CLI·로그 증거로 합니다.

**먼저 현장 증상을 한 줄로 명세하세요.** 예를 들어 "재부팅하면
노드 절반이 안 뜬다 — 기동 순서 문제인가, 구성 문제인가,
감독 문제인가"입니다. 자기 점검·설계 판단은 AI에게 묻기 전에
워크북에 먼저 기록합니다(Zone A). 예상값과 실제값을 섞어 쓰지
마세요. Starter의 `rules.py`와 단위 테스트에는 판정 규칙·기대값이
들어 있으니, 예측을 기록한 뒤 대조용으로만 여세요.

### 심화 학습 목표

- ALO-01: lifecycle 매니저로 기동·종료 순서를 설계하고 전이 실패 시 부분 기동을 진단·복구한다.
- ALO-02: launch를 계층화(include·조건·이벤트 핸들러)해 구성별 기동을 설계한다.
- ALO-03: 합성과 분리 프로세스의 지연·처리량을 측정으로 비교하고 배치 근거를 남긴다.
- ALO-04: 프로세스 감독(respawn·watchdog·종료 전파)으로 자동 복구와 안전 정지를 설계한다.
- ALO-05: 파라미터 계층과 동적 재설정·검증 콜백을 설계한다.
- ALO-06: colcon 빌드 병목을 측정하고 선택 빌드 등으로 시간을 줄여 회귀 검증한다.
- ALO-07: CI에 빌드·테스트·스모크 기동 검사를 배치하고 실패 증거를 남긴다.
- ALO-08: 배포 패키징(deb·Docker) 선택 기준과 런타임 의존성 점검 절차를 설명한다.
- ALO-09: 노드 상태·로그·`ros2 doctor`로 기동 장애를 진단 순서대로 좁혀 보고한다.

### 자율학습·실습 진행표 (표준 경로 210분)

2회 분할을 권장합니다. 1회차 ADV-S01~S06 + LAB-A1~A4,
2회차 ADV-S07~S12 + LAB-A5~A8. 실무 경험자는 ADV-S01의
"진단 우선" 경로(자기 점검 먼저, 틀린 장만 읽기)를 쓸 수 있습니다.

| 구간 | 분 | 활동 | 남길 기록 | Zone |
|---|---:|---|---|---|
| ADV-S01~S12 | 90 | 자율학습: 읽음·점검·실습 연결 체크 | 워크북 진도표, 힌트 사용 기록 | A/B |
| LAB-A1 | 20 | lifecycle 매니저 기동·실패 되돌림 | 기동 순서표, RESULT 로그 | A→C |
| LAB-A2 | 20 | launch 계층화 구성 전환 | 구성별 노드 집합 표, SMOKE | A→C |
| LAB-A3 | 20 | 합성 vs 분리 성능 측정 | Evidence 비교 실험, PERF | A→C |
| LAB-A4 | 15 | respawn·watchdog 복구 | READY 재출현, WATCHDOG_ALARM | B→C |
| LAB-A5 | 15 | 파라미터 계층·동적 재설정 | 우선순위 대조, PARAM_SET 로그 | A→C |
| LAB-A6 | 10 | 빌드 시간 측정·선택 빌드 | 시간 대조, 산출물 확인 | B→C |
| LAB-A7 | 10 | CI 스모크·의존성 점검 | SMOKE FAIL 검출, DEPS 보고 | B |
| LAB-A8 | 10 | 기동 장애 진단·회고 | 진단 리포트, Learning Log | A→C |

합계 실습 120분, 휴식은 별도입니다. 환경 구축이 길어지면 변형
과제(TODO 심화)를 줄이고 필수 판정을 지킵니다.

### 막혔을 때

1. 슬라이드 힌트를 H1→H2→H3 순서로 한 단계씩만 열고, 사용한
   단계를 워크북 진도표에 기록하세요. 힌트 사용은 감점이 아닙니다.
2. 자기 점검 답은 다음 장 하단 "지난 점검 확인"에서 대조하세요.
   같은 장에서 답을 찾으려 하지 마세요.
3. 힌트 H3까지 봤는데도 10분 이상 진전이 없거나, 환경 오류가
   재현되면 강사에게 질의하세요. 질의할 때는 증상 한 줄, 실행한
   명령, 실제 출력(RESULT/SMOKE/PERF 줄)을 함께 제시하세요.

## 1. 다운로드부터 빌드까지

1. `CH15_Jazzy_Adv_Lab_WS.zip`을 홈 또는 다운로드 폴더에 저장합니다.
   ZIP 안에는 `ch15_adv_ws/` 워크스페이스만 들어 있습니다.
2. Jazzy가 준비된 PC에서 새 터미널을 엽니다. 본편 워크스페이스를
   불러오지 않습니다.
3. 아래 블록을 통째로 실행합니다. 기존 `~/ch15_adv_ws`가 있으면
   덮어쓰지 않고 멈춥니다.

```bash
(
  set -e
  test -f /opt/ros/jazzy/setup.bash || { echo 'ROS 2 Jazzy 설치를 먼저 확인하세요'; exit 1; }
  file=CH15_Jazzy_Adv_Lab_WS.zip
  archive=''
  for folder in "$(xdg-user-dir DOWNLOAD 2>/dev/null || true)" "$HOME/다운로드" "$HOME/Downloads" "$HOME"; do
    if [ -n "$folder" ] && [ -f "$folder/$file" ]; then archive="$folder/$file"; break; fi
  done
  test -f "$archive" || { echo 'ZIP 이름과 저장 경로를 확인하세요'; exit 1; }
  test ! -e "$HOME/ch15_adv_ws" || { echo '기존 폴더는 보존했습니다'; exit 1; }
  sudo apt update
  sudo apt install -y unzip python3-colcon-common-extensions \
    ros-jazzy-ros-base ros-jazzy-rclpy ros-jazzy-rclcpp \
    ros-jazzy-rclcpp-components ros-jazzy-composition \
    ros-jazzy-lifecycle-msgs ros-jazzy-launch-ros
  unzip -q "$archive" -d "$HOME"
  cd "$HOME/ch15_adv_ws"
  bash tools/check.sh
  bash tools/build.sh
)
```

**통과 기준** — `tools/check.sh`에서 단위 테스트 13개(lifecycle 5,
launch 4, ops 4)가 모두 OK이고, 빌드는 패키지 4개
(ch15_adv_lifecycle, ch15_adv_launch, ch15_adv_perf, ch15_adv_ops)가
성공해야 합니다.

터미널마다 환경을 불러옵니다. 기본 `ROS_DOMAIN_ID`는 55로,
본편 실습과 발견이 섞이지 않게 분리돼 있습니다.

```bash
cd ~/ch15_adv_ws
source tools/env.sh
```

launch 실행법 최소 안내: `ros2 launch <패키지> <launch 파일>`
형식이며, 종료는 Ctrl+C입니다. 아래 실험은 터미널을 여러 개
사용합니다. 각 터미널에서 `source tools/env.sh`를 먼저 실행하세요.
예상 출력의 수치(지연·빌드 시간)는 PC 부하에 따라 달라질 수
있으며, 통과 기준은 판정식 형태로 제시합니다.

## 2. LAB-A1 lifecycle 매니저 기동 (20분, ADV-S03)

실행 전에 기동 순서표(sensor→perception→planner→controller,
configure 전체 후 activate 전체)와 planner 실패 시 되돌림 범위를
워크북에 예측해 적으세요.

```bash
# 터미널 1 (lifecycle 노드 묶음)
ros2 launch ch15_adv_lifecycle stack.launch.py
# 터미널 2 (매니저: 기동 → 종료)
ros2 run ch15_adv_lifecycle lifecycle_manager --mode bringup
ros2 run ch15_adv_lifecycle lifecycle_manager --mode shutdown
# 실패 주입: 터미널 1을 Ctrl+C 후 다시
ros2 launch ch15_adv_lifecycle stack.launch.py fail_node:=planner
ros2 run ch15_adv_lifecycle lifecycle_manager --mode bringup
```

**예상 출력 형식** — 매니저는 `ORDER_CHECK ... violations=<개수>`,
전이마다 `TRANSITION node=... ok=true/false`, 마지막에
`RESULT mode=bringup ok=...` 한 줄을 냅니다.

**통과 기준** — 정상 기동에서 전 노드 active 도달, 역순 종료에서
전 노드 unconfigured 도달, 실패 주입에서 실패 노드가 지목되고
이미 준비된 노드가 역순으로 되돌려져 부분 기동이 남지 않습니다.
TODO-A1~A3을 기록하세요.

## 3. LAB-A2 launch 계층화 (20분, ADV-S04)

구성 2종(minimal/full)의 기동 노드 집합을 먼저 예측하세요.

```bash
# minimal 구성
ros2 launch ch15_adv_launch robot.launch.py use_sensor:=false use_planner:=false
# 터미널 2
ros2 run ch15_adv_ops smoke_check --expect core
# full 구성 (터미널 1 Ctrl+C 후)
ros2 launch ch15_adv_launch robot.launch.py use_sensor:=true use_planner:=true
ros2 run ch15_adv_ops smoke_check --expect core,sensor,planner
```

**통과 기준** — 두 구성 모두 `SMOKE verdict=PASS`이고, minimal
구성에는 sensor가 없어야 합니다(present 목록으로 확인). include·
조건·이벤트 핸들러가 각각 무엇을 흡수하는지 문장으로 남기고
TODO-A4(조합 4종 표)를 기록하세요.

## 4. LAB-A3 합성 성능 측정 (20분, ADV-S05)

작은 메시지와 큰 메시지에서 합성 이득 방향을 먼저 예측하세요.
절대 수치는 PC마다 다르므로 방향·비율로 판정합니다.

```bash
# 작은 메시지: 분리 vs 합성 (각각 로그 저장)
ros2 launch ch15_adv_perf perf_separate.launch.py \
  size_bytes:=200 count:=200 rate_hz:=200.0 > /tmp/sep_small.log 2>&1
ros2 launch ch15_adv_perf perf_composed.launch.py \
  size_bytes:=200 count:=200 rate_hz:=200.0 > /tmp/comp_small.log 2>&1
ros2 run ch15_adv_ops perf_check --separate /tmp/sep_small.log \
  --composed /tmp/comp_small.log --expected 200 --label small
# 큰 메시지
ros2 launch ch15_adv_perf perf_separate.launch.py \
  size_bytes:=2000000 count:=50 rate_hz:=20.0 > /tmp/sep_large.log 2>&1
ros2 launch ch15_adv_perf perf_composed.launch.py \
  size_bytes:=2000000 count:=50 rate_hz:=20.0 > /tmp/comp_large.log 2>&1
ros2 run ch15_adv_ops perf_check --separate /tmp/sep_large.log \
  --composed /tmp/comp_large.log --expected 50 --label large
```

launch가 스스로 끝나지 않으면 `RESULT perf ...` 줄이 나온 뒤
Ctrl+C로 종료하세요.

**통과 기준** — 수신 90% 이상이고, 큰 메시지에서 합성 평균
지연이 분리보다 작아 `PERF verdict=PASS`(비율 0.8 미만) 또는
`PASS_WEAK`(0.8~1.0)이며, 방향이 역전되면 환경 변동으로 HOLD를
기록합니다. 배치 근거를 측정값과 함께 남기고 TODO-A7을 기록하세요.

## 5. LAB-A4 프로세스 감독·복구 (15분, ADV-S06)

어느 노드에 respawn을 걸고 어느 신호에 안전 정지를 걸지 먼저
고르세요.

```bash
# respawn 복구 관찰 (READY가 반복 출현하는지 확인, Ctrl+C 종료)
ros2 launch ch15_adv_launch supervised.launch.py
# watchdog: heartbeat가 끊기면 알람 (터미널 2에서 먼저)
ros2 run ch15_adv_launch watchdog_node --timeout-sec 2.0 --duration 12
# 터미널 1: core 노드를 켰다 끄며 침묵 만들기
ros2 launch ch15_adv_launch robot.launch.py use_sensor:=false use_planner:=false
```

**통과 기준** — 크래시 후 `READY`가 다시 출현해 복구가 반복되고,
heartbeat 중단 시 `WATCHDOG_ALARM`과 안전 정지 발행이 기록됩니다.
respawn·watchdog·종료 전파의 역할 분담을 문장으로 남기고
TODO-A5를 기록하세요.

## 6. LAB-A5 파라미터 계층·동적 재설정 (15분, ADV-S07)

YAML 계층과 현장 오버라이드 파일 중 무엇이 이기는지, 최종 gain
값을 먼저 예측하세요. YAML 파일은
`src/ch15_adv_launch/config/`에 있습니다.

```bash
CFG=$HOME/ch15_adv_ws/src/ch15_adv_launch/config
# 계층 적용: base + override 순서로 params-file 지정
ros2 run ch15_adv_launch worker_node --ros-args \
  --params-file $CFG/params_base.yaml \
  --params-file $CFG/params_override.yaml
# 터미널 2: 값 조회와 동적 재설정 (잘못된 값 → 거부, 올바른 값 → 수락)
ros2 param get /worker gain
ros2 param set /worker gain 99.5
ros2 param set /worker gain 3.5
ros2 param get /worker gain
# 현장 오버라이드 파일 추가 (뒤 파일이 이기는지 확인)
ros2 run ch15_adv_launch worker_node --ros-args \
  --params-file $CFG/params_override.yaml \
  --params-file $CFG/params_site.yaml
```

`ros2 param` 첫 시도가 Node not found이면 발견 지연이니 몇 초
뒤 다시 시도하세요.

**통과 기준** — READY 줄의 gain이 우선순위 예측과 일치하고,
허용 범위를 벗어난 값은 거부 로그(`PARAM_SET ... accepted=false`)와
함께 거부되며, 올바른 값은 수락·조회 일치합니다. CLI `-p`와
params-file 중 무엇이 이기는지도 시험해 기록하고 TODO-A6을
기록하세요.

## 7. LAB-A6 빌드 최적화 (10분, ADV-S08)

병목 후보 우선순위를 먼저 적으세요.

```bash
ros2 run ch15_adv_ops build_measure --ws $HOME/ch15_adv_ws
```

**통과 기준** — `RESULT build ... verdict=PASS`로 선택 빌드 시간이
전체 재빌드 이하이고 핵심 산출물이 존재합니다. 시간 단축만으로
인정하지 않고 산출물 동일성을 함께 확인하세요. TODO-A8을
기록하세요.

## 8. LAB-A7 CI 스모크·패키징 점검 (10분, ADV-S09·S10)

```bash
# 정상 구성 스모크 (LAB-A2 full 구성 실행 중)
ros2 run ch15_adv_ops smoke_check --expect core,sensor,planner
# 실패 주입: 없는 노드를 기대하면 FAIL이 잡혀야 한다
ros2 run ch15_adv_ops smoke_check --expect core,ghost_node
# 의존성 점검
ros2 run ch15_adv_ops deps_check --ws $HOME/ch15_adv_ws
```

**통과 기준** — 정상 구성 `SMOKE verdict=PASS`, ghost_node 주입
시 `verdict=FAIL` 검출, `DEPS ... missing=[] verdict=PASS`입니다.
deb·Docker 생성은 CI 컨테이너 제약으로 HOLD이며 의존성 점검
수준까지만 다룹니다. 배포 방식 판단 근거를 남기고 TODO-A9를
기록하세요.

## 9. LAB-A8 기동 장애 진단 (10분, ADV-S11·S12)

앞 실험 로그를 모아 진단 리포트를 만드세요. 로그 조각에서 원인을
먼저 지목한 뒤 검사기와 대조합니다.

```bash
ros2 run ch15_adv_ops diagnose --log /tmp/sep_large.log
# 장애 로그 3종(전이 실패·파라미터 거부·크래시)을 파일로 모아 각각 진단
ros2 run ch15_adv_ops diagnose --log <장애_로그_파일>
ros2 doctor
```

**통과 기준** — 진단 리포트(`DIAGNOSIS cause=...`)가 전이 실패·
파라미터 거부·프로세스 종료·정상 중 실제 원인을 정확히 지목하고,
근거 로그를 인용합니다. TODO-A10과 Learning Log를 완성하세요.

## 10. 문제 해결과 기록

| 증상 | 먼저 확인할 것 |
|---|---|
| 매니저가 service_unavailable | stack launch가 먼저 떴는지, ROS_DOMAIN_ID 일치 여부 |
| 파라미터가 반영 안 됨 | YAML 노드 이름, params-file 순서, -p보다 params-file 우선 여부 |
| param set Node not found | 발견 지연 — 몇 초 뒤 재시도 |
| 성능 방향 역전 | PC 부하 확인 후 반복 측정, HOLD로 기록 (FAIL 아님) |
| 잔류 프로세스 | Ctrl+C로 정리하고 RESULT 줄이 나왔는지 확인 |

제출물은 기동 순서 설계표, launch 계층 구성도, 성능 측정 리포트,
복구 정책 기록, 진단 리포트, 워크북 3양식입니다. 판정은 로그·수치
증거로 하며 자기 보고만으로 통과하지 않습니다. FAIL/HOLD/NOT_RUN도
지우지 않고 그대로 남기세요.

## 참고 자료와 검증 범위

- ROS 2 공식 문서(Lifecycle, Composition, launch, 파라미터, colcon).
- 본 가이드의 판정식은 Lab CI 검수(실행 #36)에서 실측으로 확인된
  형태입니다. 단, LAB-A8 전이 진단 1건은 그 실행에서 FAIL이었고
  수정·재실행이 예정돼 있으며, Docker/deb 생성은 HOLD입니다.
  실제 Nav2 스택 구동, 실물 로봇 부팅·현장 배포, 학생 PC 재현은
  NOT_RUN입니다.

## 후속 갱신 (2026-12-21, HOLD 축소)

- deb 생성·설치·실행은 Lab CI 실행 #56
  (https://github.com/silverbjin/ROS2_Executor_Lab/actions/runs/50778263917,
  전 LAB 항목 PASS + deb PASS)에서 검증돼 HOLD가 해소됐다.
- 남은 HOLD는 Docker 이미지 빌드·실행뿐이다. CI 컨테이너에
  Docker 데몬과 네임스페이스 권한이 없어 호스트(학생 PC·현장
  장비) 검증이 필요하다. Dockerfile 구성요소(베이스 이미지
  `ros:jazzy-ros-base`, deb 설치 경로)는 검증된 상태다.
- 위 본문의 "Docker/deb HOLD" 서술은 이 갱신으로 대체된다.
  과거 실행 기록은 이력으로 보존한다.

## HOLD 확정·해소 후속 갱신 (2026-12-21)

Bae 승인으로 아래 기본값을 확정했다. 위 본문의 과거 HOLD·결정 대기
기록은 이력으로 보존하며, 현재 상태는 이 절이 대체한다.

- 심화 통과 기준(CH13~CH16 공통): 총점 70점 이상 통과, 회귀 검증
  항목이 배점의 절반 미만이면 총점과 무관하게 재수행(CH16 안전 정지
  미설계 포함), 본편 무가산, 재수행은 미충족 항목만, 통과/재수행
  2단계로 기록한다.
- 원문·그림 재배포 권리: 자체 도식 대체·원문 비공개를 확정 운영
  방침으로 유지한다. 권리 확인 전까지 공개 범위를 확대하지 않는다.
- Docker 이미지 빌드·실행은 현장 검증으로 전환한다. 학생 PC·현장
  장비에서 1회 확인해 증거를 기록하기 전까지 축소 HOLD 문구
  (호스트 검증 필요)를 유지한다. deb 생성·설치·실행은 CI 실행 #56
  PASS로 이미 해소됐다.
- 합성 성능 절대 수치 재현성 HOLD는 해소됐다. 반복 측정(CI 실행
  #58·#59)에서 절대 지연은 러너에 따라 2.4~3.7배 달라지는 환경
  종속 값임을 확인했고, 판정은 방향·비율(합성/분리 비율 0.8 미만
  PASS)을 유지한다. 절대 수치는 예시 측정값으로만 제시한다.

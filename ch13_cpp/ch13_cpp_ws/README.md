# CH13 QoS 정책과 DDS 미들웨어 실습 워크스페이스 (C++판)

ROS 2 Jazzy / Ubuntu 24.04, C++17 / rclcpp / ament_cmake. Python판
`ch13_ws`와 패키지·노드·토픽·출력 계약이 동일하며, Python 코드와
비교하며 C++ 문법을 학습하도록 주석을 달았다. 각 파일 상단에 Python
원본 경로가 있고, C++ 문법 요소가 처음 등장하는 곳마다 `[문법]` 표시로
Python 대응을 설명했다. 합성 데이터만 사용하며 물리 로봇, Gazebo,
카메라는 사용하지 않습니다.

**먼저 기대 결과를 한 줄로 적으세요.** 예를 들어 “발행자는 Best-Effort로
계속 보내지만, Reliable 구독자는 한 건도 받지 못한다”입니다. 발행 횟수와
수신 횟수를 따로 세어야 QoS 문제인지 발행 자체의 문제인지 구분할 수
있습니다.

## 계약 한눈에 보기

| 경로 | 패키지 | 실행 파일 | 토픽 | 핵심 계약 |
|---|---|---|---|---|
| 1 기초 | ch13_basic | sensor_pub, sensor_sub | /ch13/scan_summary | Best-Effort 발행 + Reliable 구독 = 연결 안 됨, INCOMPATIBLE_QOS, DONE received=0 |
| 2 중급 | ch13_state | state_pub, state_sub | /ch13/map_state | Transient Local 발행 뒤 늦게 접속: transient_local 구독자만 이전 상태 1건 수신 |
| 3 심화 | ch13_watchdog | heartbeat_pub, watchdog_sub, qos_design | /ch13/heartbeat | --stop-after 침묵 후 STOPPED, 약 0.5초 뒤 DEADLINE_MISSED, 설계표 DESIGN OK topics=5 |

세 경로는 각각 독립적으로 시작할 수 있습니다. 노드 이름과 네임스페이스
`/ch13`도 Python판과 같습니다.

## 빠른 시작

```bash
cd ~/ch13_cpp_ws
bash tools/check.sh        # colcon 빌드 + gtest 12개 (패키지당 4개)
bash tools/build.sh all    # 한 경로만 하려면 all 대신 1, 2, 3
source tools/env.sh        # 새 터미널마다. 기본 도메인 13, LOCALHOST
ros2 pkg executables ch13_basic
ros2 pkg executables ch13_state
ros2 pkg executables ch13_watchdog
```

Python판 `tools/check.sh`는 ROS 없이 unittest를 돌렸지만, C++ gtest는
빌드가 선행돼야 해서 `check.sh`가 빌드와 테스트를 함께 수행합니다.
필요 패키지는 Python판과 같은 ROS 2 Jazzy에 C++ 빌드 도구
(`build-essential`, `ros-jazzy-rclcpp`, `ros-jazzy-std-msgs`,
`ros-jazzy-ament-cmake-gtest`)가 추가됩니다.

## 1. 기초 — 토픽은 맞는데 왜 안 올까요?

터미널 A에서 발행자를 켭니다.

```bash
source ~/ch13_cpp_ws/tools/env.sh
ros2 run ch13_basic sensor_pub
```

터미널 B에서 Reliable 구독자를 약 5초 실행한 뒤 Ctrl+C로 종료하고,
이어서 Best-Effort 구독자를 실행합니다.

```bash
source ~/ch13_cpp_ws/tools/env.sh
ros2 run ch13_basic sensor_sub reliable
ros2 run ch13_basic sensor_sub best_effort
```

| 구독자 인자 | 기대하는 값 |
|---|---|
| reliable | RX 없음, DONE received=0. 환경에 따라 INCOMPATIBLE_QOS 줄이 보일 수 있음 |
| best_effort | RX가 TX 순번을 따라 증가, DONE received가 1 이상 |

진단은 `ros2 topic info /ch13/scan_summary --verbose`로 양쪽 Reliability를
확인합니다. C++에서는 `sensor_sub.cpp`의
`options.event_callbacks.incompatible_qos_callback`가 Python판
`SubscriptionEventCallbacks(incompatible_qos=...)`에 대응합니다.

- **응용 A** — `src/ch13_basic/include/ch13_basic/rules.hpp`의
  `kSensorReliability`를 `"reliable"`로 바꾸고 재빌드하면 두 구독자 모두
  받아야 합니다. 확인 뒤 되돌리세요.
- **응용 B** — 같은 파일의 `kSensorDepth`를 1로, `kPublishPeriodS`를 0.1로
  바꾸고 `ros2 topic info /ch13/scan_summary --verbose`의 depth 표기와 TX
  간격을 확인합니다. 확인 뒤 되돌리세요.

## 2. 중급 — 늦게 온 구독자는 이전 상태를 받을까요?

터미널 A에서 상태 발행자를 켜고 TX 한 줄을 확인합니다. 발행자를 끄지
마세요. Transient Local 보관본은 발행자가 살아 있어야 전달됩니다.

```bash
source ~/ch13_cpp_ws/tools/env.sh
ros2 run ch13_state state_pub
```

터미널 B에서 구독자를 늦게 띄워 대조합니다. 각 실행은 약 5초 뒤
Ctrl+C로 종료합니다.

```bash
source ~/ch13_cpp_ws/tools/env.sh
ros2 run ch13_state state_sub volatile
ros2 run ch13_state state_sub transient_local
```

| 구독자 인자 | 기대하는 값 |
|---|---|
| volatile | RX 없음, DONE received=0 |
| transient_local | RX 1 map_state version=1 rooms=3, DONE received=1 |

- **응용 A** — `src/ch13_state/include/ch13_state/rules.hpp`의
  `kStateDurability`를 `"volatile"`로 바꾸면 Transient Local 구독자도 받지
  못해야 합니다(요구가 발행자보다 엄격해 INCOMPATIBLE_QOS가 발생할 수
  있습니다). 확인 뒤 되돌리세요.
- **응용 B** — `kStateDepth`를 2로 바꾸고 `state_pub.cpp`의 `publish_once`에
  두 번째 발행을 추가하면, 늦게 띄운 구독자가 두 건을 받아야 합니다.

  ```cpp
  std_msgs::msg::String second;
  second.data = "map_state version=2 rooms=3";
  publisher_->publish(second);
  ```

  확인 뒤 되돌리세요.

## 3. 심화 — 침묵이 고장인지 어떻게 알까요?

```bash
source ~/ch13_cpp_ws/tools/env.sh
ros2 run ch13_watchdog qos_design
```

`/scan`, `/cmd_vel`, `/map`, `/battery_state`, `/image` 다섯 행과
`DESIGN OK topics=5`가 출력되어야 합니다. `qos_design`은 Python판처럼
ROS 통신을 하지 않으며 rclcpp도 링크하지 않습니다.

터미널 A에서 구독자를, B에서 3초 뒤 발행을 멈추는 heartbeat를 켭니다.

```bash
source ~/ch13_cpp_ws/tools/env.sh
ros2 run ch13_watchdog watchdog_sub
```

```bash
source ~/ch13_cpp_ws/tools/env.sh
ros2 run ch13_watchdog heartbeat_pub --stop-after 3
```

B에 STOPPED가 나온 뒤 약 0.5초부터 A에 DEADLINE_MISSED가 출력되어야
합니다. 약 5초 더 기다린 뒤 양쪽을 Ctrl+C로 종료하고 DONE 줄의 received와
missed를 기록하세요. C++에서는 `watchdog_sub.cpp`의
`options.event_callbacks.deadline_callback`이 Python판
`SubscriptionEventCallbacks(deadline=...)`에 대응하고, 양쪽 QoS의
`deadline(rclcpp::Duration::from_seconds(kDeadlineS))`가 약속/요구
간격을 정합니다.

- **응용 A** — `src/ch13_watchdog/include/ch13_watchdog/rules.hpp`의
  `kDeadlineS`를 1.0으로 바꾸면 감지 시점이 늦어져야 합니다. 양쪽 노드가
  같은 상수를 읽으므로 함께 재빌드·재시작하세요. 확인 뒤 되돌리세요.
- **응용 B** — 같은 파일의 `kRecommended`에 `/odom` 행을 근거와 함께
  추가하면 `DESIGN OK topics=6`이 나와야 합니다. 확인 뒤 지우세요.

## 수정과 재빌드

값을 바꾼 뒤에는 `bash tools/check.sh`와 `bash tools/build.sh all`을 다시
실행하고, 양쪽 노드를 모두 재시작하세요. QoS 설정은 엔드포인트를 만들
때 정해지므로 실행 중인 노드에는 반영되지 않습니다. 바꾼 파일과 상수,
전후 값을 기록하고, 응용이 끝나면 원래대로 되돌리세요.

## Python판과 다른 점

- **문법 주석**: 파일 상단에 Python 원본 경로를 적었고, `[문법]` 주석이
  C++ 문법 요소의 첫 등장마다 Python 대응을 설명합니다. 패키지별로
  독립 실행이 가능하도록 공용 헤더(`common.hpp`)의 핵심 주석은 패키지마다
  반복됩니다.
- **상수 이름**: Python `SENSOR_RELIABILITY` 같은 상수는 C++ 관례대로
  `kSensorReliability`로 바뀌었고, 원래 이름은 주석에 남겼습니다.
  `rules.py`는 헤더 전용 라이브러리 `rules.hpp`가 됐고, 단위 테스트
  12개는 같은 케이스의 gtest로 옮겼습니다.
- **인자 파싱**: argparse 대신 수동 파싱입니다. 위치 인자와
  `--stop-after` 값 검증, 잘못된 인자 시 usage 출력과 종료 코드 2는
  같지만, argparse의 `--help` 자동 생성은 없습니다.
- **INCOMPATIBLE_QOS 표기**: 줄 형식은 같고, `last_policy_kind` 값은
  Python판의 rclpy enum 표기 대신 `RELIABILITY` 같은 정책 이름으로
  찍습니다.
- **종료 처리**: Python판은 KeyboardInterrupt를 잡아 DONE을 찍고,
  C++판은 Ctrl+C로 `rclcpp::spin`이 반환된 뒤 DONE을 찍습니다.
  watchdog의 spin_once 루프도 spin으로 대신했습니다. 출력은 같습니다.
- **preview.py 없음**: Python판의 수업 전 예측용 계산기는 포함하지
  않았습니다. 호환성 표 예측은 Python판 `tools/preview.py`나 이
  워크스페이스의 gtest 케이스로 대조하세요.
- **launch 파일**: Python판 본편에도 launch 파일이 없어 C++판에도
  없습니다. 노드는 터미널 A/B에서 `ros2 run`으로 나눠 실행합니다.

# LV2-D02 OpenCR GPIO·PWM·Dynamixel 실습

모듈 ① D02(4강+5강), 55장·480분, 성취도 6·7·8이다.

## 준비

- 학생 PC: Arduino CLI 1.6.1, OpenCR 코어 1.5.3
- 보드 URL: https://raw.githubusercontent.com/ROBOTIS-GIT/OpenCR/master/arduino/opencr_release/package_opencr_index.json
- OpenCR 1.0 인당 1대, Dynamixel XM430-W350-T 1개
- 빌드·업로드는 학생 PC에서 수행한다. Raspberry Pi는 로그 수집만 맡는다.

## 순서

1. `sketches/d02_gpio_button` — LED·폴링·인터럽트·디바운싱 (TODO 1~2)
2. `sketches/d02_pwm_measure` — PWM 출력과 계측 (TODO 3~4)
3. `sketches/d02_dynamixel_modes` — Goal PWM·Velocity·Position (TODO 5~6)
4. `analysis/analyze_log.py` — CSV 로그 분석 (TODO 7)

토크 차단과 안전 정지 순서를 먼저 연습한 뒤 토크를 인가한다.
모드 전환은 토크 차단 상태에서만 수행한다.
ROS 2 실행이 막히면 `analysis/fallback_log.csv`로 분석 게이트를 수행한다.

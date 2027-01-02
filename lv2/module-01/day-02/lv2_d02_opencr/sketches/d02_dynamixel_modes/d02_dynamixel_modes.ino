// LV2-D02 Dynamixel 세 제어 모드 (TODO 5~6, 슬라이드 S50·S51)
// Dynamixel2Arduino 라이브러리를 사용한다. ID·보드레이트는 사전 점검표 값으로 통일한다.

#include <Dynamixel2Arduino.h>

const uint8_t DXL_ID = 1;
const float DXL_PROTOCOL = 2.0;
const int32_t BAUDRATE = 57600;        // 사전 점검표 값으로 교체
const float POSITION_LIMIT_DEG = 30.0f;
const int32_t PWM_LIMIT = 100;         // Goal PWM 제한(낮게 고정)
const unsigned long RUN_LIMIT_MS = 3000;

Dynamixel2Arduino dxl(Serial1, -1);

// TODO 5 (S50): 모드별 명령과 제한값 적용
// 힌트: 모드 전환은 토크 차단 상태에서만 한다.
// Position은 현재 위치 기준 제한 각도 안에서, Goal PWM은 제한값 안에서 명령한다.
bool run_position_mode(float target_deg) {
  // TODO: 제한 검사 뒤 위치 명령을 보내라.
  return false;
}

bool run_pwm_mode(int32_t goal_pwm) {
  // TODO: 제한 검사 뒤 PWM 명령을 보내고 시간 제한 뒤 정지하라.
  return false;
}

// TODO 6 (S51): 토크 차단·안전 정지 순서
// 힌트: 명령을 0으로 만들고 토크를 차단한 뒤 상태를 로그로 남긴다.
void safe_stop() {
  // TODO: 안전 정지 순서를 구현하라.
}

void setup() {
  Serial.begin(115200);
  dxl.begin(BAUDRATE);
  dxl.setPortProtocolVersion(DXL_PROTOCOL);
  safe_stop();
}

void loop() {
  // 강사 지시에 따라 모드별 실행 함수를 호출한다.
  delay(1000);
}

// LV2-D04 외부 PID 펌웨어 골격 (TODO 1~2, 슬라이드 S37·S39)
// 루프 주기는 패킷 왕복 실측 뒤 확정한다. watchdog 만료 시 토크를 차단한다.
#include <Dynamixel2Arduino.h>
const uint8_t DXL_ID = 1;
const unsigned long WATCHDOG_MS = 500;
unsigned long last_command_ms = 0;
Dynamixel2Arduino dxl(Serial1, -1);

void safe_stop() {
  dxl.setGoalPWM(DXL_ID, 0);
  dxl.torqueOff(DXL_ID);
}

void setup() {
  Serial.begin(115200);
  dxl.begin(57600);
  dxl.setPortProtocolVersion(2.0);
  safe_stop();
  last_command_ms = millis();
}

void loop() {
  // TODO 1: Present Velocity를 읽어 PID 출력을 Goal PWM으로 보낸다.
  // TODO 2: watchdog 만료 시 safe_stop()을 호출한다.
  delay(10);
}

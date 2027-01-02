// LV2-D02 PWM 출력과 계측 (TODO 3~4, 슬라이드 S48·S49)

const int PIN_PWM_OUT = 9;    // PWM 출력 핀
const int PIN_PWM_IN = 2;     // 계측 입력 핀(루프백)
const int PWM_MAX = 255;      // analogWrite 해상도

volatile unsigned long rise_us = 0;
volatile unsigned long period_us = 0;
volatile unsigned long high_us = 0;

// TODO 3 (S48): 듀티 값 환산과 출력
// 힌트: 듀티 0~1을 0~PWM_MAX 범위로 환산하고 범위를 벗어나면 자른다.
int duty_to_compare(float duty) {
  // TODO: 포화 처리 뒤 환산값을 반환하라.
  return 0;
}

// TODO 4 (S49): 에지 타임스탬프로 주기·듀티 계측
// 힌트: 상승 에지에서 주기를, 하강 에지에서 High 시간을 구한다.
void on_pwm_edge() {
  // TODO: micros() 타임스탬프로 period_us와 high_us를 갱신하라.
}

float measured_duty() {
  if (period_us == 0) return 0.0f;
  return (float)high_us / (float)period_us;
}

void setup() {
  pinMode(PIN_PWM_OUT, OUTPUT);
  pinMode(PIN_PWM_IN, INPUT);
  Serial.begin(115200);
  attachInterrupt(digitalPinToInterrupt(PIN_PWM_IN), on_pwm_edge, CHANGE);
}

void loop() {
  const float duties[] = {0.25f, 0.5f, 0.75f};
  for (float duty : duties) {
    analogWrite(PIN_PWM_OUT, duty_to_compare(duty));
    delay(1000);
    Serial.print("pwm_duty,");
    Serial.println(measured_duty(), 3);
  }
}

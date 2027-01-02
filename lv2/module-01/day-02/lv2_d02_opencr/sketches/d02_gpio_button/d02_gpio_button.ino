// LV2-D02 GPIO·버튼 실습 (TODO 1~2, 슬라이드 S37·S39)
// OpenCR 내장 버튼·LED를 사용한다. 외부 배선은 소모품 확인 시 확장한다.

const int PIN_BUTTON = 2;   // 강사 지정 핀으로 교체 가능
const int PIN_LED = 13;     // 내장 LED
const unsigned long DEBOUNCE_MS = 50;

volatile bool button_event = false;
volatile unsigned long last_event_ms = 0;
bool led_state = false;

// TODO 1 (S37): 버튼 폴링 읽기와 LED 출력
// 힌트: 입력 핀의 전압을 읽어 눌림 여부를 판정하고 LED 핀에 쓴다.
// 풀업 입력에서는 눌림이 Low일 수 있으니 배선 기준으로 판정한다.
bool read_button_polling() {
  // TODO: digitalRead 결과로 눌림 여부를 반환하라.
  return false;
}

// TODO 2 (S39): 인터럽트 콜백과 디바운싱 판정
// 힌트: ISR은 짧게 유지한다. 시각을 기록하고 플래그만 세운다.
// 직전 이벤트에서 DEBOUNCE_MS 안에 온 에지는 무시한다.
void on_button_edge() {
  // TODO: 디바운싱 판정 뒤 button_event를 세워라.
}

void setup() {
  pinMode(PIN_BUTTON, INPUT_PULLUP);
  pinMode(PIN_LED, OUTPUT);
  Serial.begin(115200);
  attachInterrupt(digitalPinToInterrupt(PIN_BUTTON), on_button_edge, FALLING);
}

void loop() {
  if (button_event) {
    button_event = false;
    led_state = !led_state;
    digitalWrite(PIN_LED, led_state ? HIGH : LOW);
    Serial.println("button_event,led_toggle");
  }
}

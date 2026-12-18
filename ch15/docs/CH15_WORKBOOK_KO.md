# CH15 Lifecycle·Composition — 학생 워크북 확정본 (P09)

- 양식 근거: AI_NATIVE_LECTURE_GUIDELINE_R01 §13 필수 워크북 3양식
- 사용 구간: 강의 A01~A06, 실습 B01~B07 (STUDENT_LAB_GUIDE_KO.md)
- 데모 ID: D-01 빌드 순서, D-02 기준 발행·수신, D-03 launch YAML,
  D-04 네임스페이스 분리, D-05 lifecycle 전이, D-06 컴포넌트 합성
- 규칙: 예측은 AI에게 묻기 전에 먼저 기록한다(Zone A). FAIL/HOLD/
  NOT_RUN도 지우지 않고 그대로 남긴다. 정답 수치는 실습 후 강사와
  함께 확인한다. 단위 테스트와 params.yaml의 값은 예측 기록 뒤에만
  대조용으로 연다.

## 1. AI Collaboration Mission

```text
미션 ID / 학습 목표: CH15-MISSION-01 / LO-01~LO-05
산업 문제 / 실행 환경:
  노드 수십 개를 손으로 켜면 순서·환경·등록·이름 실패가 섞이는 문제.
  Native Ubuntu 24.04, ROS 2 Jazzy, Python 3.12·C++17, 합성 데이터만.
기준 코드 및 취득 경로:
  CH15_Jazzy_Lab_WS.zip -> ~/ch15_ws
  (ch15_interfaces, ch15_basic, ch15_components).
제약조건 / 변경 금지 범위:
  패키지 이름과 인터페이스(SensorReading.msg)는 바꾸지 않는다.
  학생 TODO 범위 밖의 데모 노드 동작은 수정하지 않는다.
  장애 재현(B02)으로 바꾼 파일은 반드시 원래대로 복구한다.
AI 사용 전 나의 가설과 예상 결과: (A01, B03, Zone A)
  - 가설:
  - configure만 한 노드의 수신 예측 (수신 없음 / 수신 있음)과 이유:
  - source 전후 ros2 pkg prefix 결과 예측:
  - exercise launch 완성 후 topic list 절대 이름 예측:
나의 해결 구조: (B03, Zone A)
  - 노드 배치 표(패키지·실행 파일·이름·네임스페이스·파라미터 출처·remap):
  - 기동 순서 표(대상·전이·확인 방법):
  - 합성/분리 판정과 근거:
AI 활용 Zone / 실제 프롬프트: (A05, B04, Zone B/C)
  - Zone B 프롬프트(질문·힌트만):
  - Zone C 프롬프트(설계 검토):
AI 제안 중 채택·기각한 내용과 이유:
  - 채택:
  - 기각:
구현 및 검증 기준: (B04~B05)
  - launch YAML 값이 param get과 일치하는가 (D-03):
  - 네임스페이스 topic이 분리되는가 (D-04):
  - lifecycle 전이 후에만 수신되는가 (D-05):
독립 설명 및 변형 과제: (B06, Zone A)
  - 센서 3대·로봇 2대 구성 설계와 근거:
  - 합성으로 바꿨다면 달라지는 칸:
  - "빌드는 됐는데 노드를 못 찾는다" 진단 순서:
```

## 2. Evidence Workbook

실험마다 한 장씩 쓴다. 예상값과 실제값을 분리하고, 실행하지 않은
항목은 NOT_RUN으로 남긴다.

```text
실험 ID / 가설: E-01 source 전후 / E-02 네임스페이스 / E-03
  configure vs activate / E-04 실행 등록 / E-05 합성 중 해당 ID
환경(OS, ROS, RMW, 언어, ROS_DOMAIN_ID):
독립변수 / 종속변수 / 통제조건:
  예) E-03: 독립변수=lifecycle 상태, 종속변수=수신 유무,
      통제조건=관찰 창 길이·발행 주기·노드 구성
실행 명령 / 예상 결과: (A04, B03에서 먼저 기록)
실제 결과 / 원본 로그 경로: (B01, B02, B05)
반복 횟수 / 측정 방법 / 한계:
판정(PASS/FAIL/HOLD/NOT_RUN):
가설 채택·수정·기각 근거:
재현 절차:
```

| 실험 | 쓰는 시점 | 남길 증거 |
|---|---|---|
| E-01 source 전후 | A04 예측 → B01 실측 | pkg prefix 성공/실패 |
| E-02 네임스페이스 | B03 예측 → B05 실측 | topic list 절대 이름 |
| E-03 무발행/발행 | A01·B03 예측 → B05 실측 | 상태별 수신 유무와 건수 |
| E-04 실행 등록 | B02 재현 | executables 목록, 장애 증상과 복구 |
| E-05 합성 | B05 관찰(심화) | component list, 수신 여부 |

## 3. Achievement & Learning Log

```text
오늘 해결한 문제:
AI 도움 없이 설명할 수 있는 원리: (LO-01~LO-05 중 해당 항목)
내가 직접 내린 설계 결정:
AI의 잘못된 제안을 발견하거나 검증한 사례:
실제 실행으로 확인한 사실:
아직 독립적으로 수행하지 못하는 작업:
다음 학습 목표 및 재평가 과제:
```

- 작성 시점: 실습 B07 회고 10분 (Zone A).
- 미니 퀴즈 답안은 실습 결과물과 함께 제출한다. 다섯 문항 모두
  답이 강의 본문에 있다.

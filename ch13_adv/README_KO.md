# CH13 선택 심화 모듈 — 실무 QoS·DDS (학생용, 자율학습형)

본편 CH13 "QoS 정책과 DDS 미들웨어"(강의 180분 + 실습 180분)
중급 이상을 마친 학생을 대상으로 하는 선택 심화 모듈이다.
자율학습 슬라이드 12장(예상 90분)과 심화 실습 120분(LAB-A1~A8)
으로 구성되며, 현장 증상을 증거로 진단하고 설정 변경·회귀
검증까지 남기는 실무 판단 능력을 다룬다. 강사 설명 없이 혼자
읽고 진행하는 자율학습형이므로, 자기 점검 답을 먼저 적고 다음
장 하단에서 확인하는 규칙을 지키세요.

## 구성

| 경로 | 내용 |
|---|---|
| `docs/STUDENT_ADV_LAB_GUIDE_KO.md` | 학생 실습 가이드 (자율학습·실습 진행표) |
| `docs/CH13_ADV_WORKBOOK_KO.md` | 워크북 심화판 3양식 + 자율학습 진도표 |
| `docs/SETUP_ADV_KO.md` | 환경 준비 |
| `docs/RESULT_TEMPLATE_ADV_KO.md` | 제출 양식 |
| `ch13_adv_ws/` | Starter 워크스페이스 (4패키지, 단위 테스트 15개) |

## 강의 슬라이드·실습 ZIP (Releases ch13-v2)

PPTX와 ZIP 바이너리는 이 저장소의 GitHub Releases `ch13-v2`
자산으로 배포한다. 저장소 파일이 아니므로 Releases 페이지에서
내려받는다.

| 파일 | 크기(bytes) | SHA256 |
|---|---:|---|
| CH13_Jazzy_QoS_DDS_3H_R02_KO_Student.pptx | 121,054 | cd92f32bfd8c808daa33bb56a44006d5ea33cca6e39433619c0c03ad9c353499 |
| CH13_Jazzy_QoS_Adv_R01_KO_Student.pptx | 67,557 | 71236c2a833b0a863b4e0574208811218ed447665b3cccc3011d97a199077cd1 |
| CH13_Jazzy_Adv_Lab_WS.zip | 57,817 | 2cfcf9a2e52275f98f6044ba7c4bcd3356516e74f4b4c14b73f31499e14c9e98 |
| CH13_Jazzy_Lab_WS.zip | 33,587 | bbb53bd86b218b6c43ea395a90b7078418c278832db9413218c336cdb2184c73 |

- 본편 자료는 이 저장소 main `ch13/`에 있다. 본편 학생용
  슬라이드는 R02(설계 답안·퀴즈 마스킹)를 사용한다.
- `CH13_Jazzy_Lab_WS.zip`은 본편 R01 자산을 변경 없이 재사용한다.

## CI 증거

- 본편: https://github.com/silverbjin/ROS2_Executor_Lab/actions/runs/50230534232
  (실행 #10, 전 항목 PASS)
- 심화: https://github.com/silverbjin/ROS2_Executor_Lab/actions/runs/50645523416
  (실행 #29, PASS 22개+HOLD 1 message_lost, LAB-A1~A8)

## 시작하기

환경 준비는 `docs/SETUP_ADV_KO.md`, 진행은
`docs/STUDENT_ADV_LAB_GUIDE_KO.md`를 따른다. 자기 점검·설계
판단은 워크북에 먼저 기록하고(Zone A), 힌트는 H1→H2→H3 한
단계씩만 열어 사용 단계를 진도표에 남긴다.

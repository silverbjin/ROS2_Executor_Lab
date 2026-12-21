# CH16 선택 심화 모듈 — 실무 디버깅·시각화·테스트 (학생용, 자율학습형)

본편 CH16 "디버깅·시각화·테스트 (RViz2·rqt·rosbag,
pytest·gtest)"(강의 180분 + 실습 180분) Standard 이상을 마친
학생을 대상으로 하는 선택 심화 모듈이다. 자율학습 슬라이드
12장(예상 90분)과 심화 실습 120분(LAB-A1~A8)으로 구성되며,
도구 사용법이 아닌 재현·관찰·회귀 방지 체계를 다룬다. 현장
증상을 최소 재현으로 좁히고, 관찰 토픽·로그·bag 기록 정책을
설계하고, fault injection으로 안전 정지를 검증하고, 단위→통합
→CI 게이트로 회귀를 막는 실무 능력을 기른다. 강사 설명 없이
혼자 읽고 진행하는 자율학습형이므로, 자기 점검 답을 먼저 적고
다음 장 하단에서 확인하는 규칙을 지키세요.

## 구성

| 경로 | 내용 |
|---|---|
| `docs/STUDENT_ADV_LAB_GUIDE_KO.md` | 학생 실습 가이드 (자율학습·실습 진행표) |
| `docs/CH16_ADV_WORKBOOK_KO.md` | 워크북 심화판 3양식 + 자율학습 진도표 |
| `ch16_adv_ws/` | Starter 워크스페이스 (4패키지 observe/record/fault/test) |

## 강의 슬라이드·실습 ZIP (Releases ch16-v2)

PPTX와 ZIP 바이너리는 이 저장소의 GitHub Releases `ch16-v2`
자산으로 배포한다. 저장소 파일이 아니므로 Releases 페이지에서
내려받는다.

| 파일 | 크기(bytes) | SHA256 |
|---|---:|---|
| CH16_Jazzy_Debug_Viz_Test_3H_R01_KO_Student.pptx | 122,240 | aa97f56565c4eb218fe160524e7a3ae4f4097ad6a9aab9826e4c7d3caf9be202 |
| CH16_Jazzy_Debug_Viz_Test_Adv_R01_KO_Student.pptx | 67,976 | 9add94347747bb10e3fcd877e4c5e467a97d9bd0de2b6b4f1242e6e6a15f4b8a |
| CH16_Jazzy_Adv_Lab_WS.zip | 24,429 | 754650203f72d57ffe1a38ded74ae3a6d8e8a1b1b52cc599c50e6f53849126b2 |
| CH16_Jazzy_Lab_WS.zip | 27,585 | 9fec05268ec97b71c6ff86a6976010da88e437cc3f11ad807be0bf6df8ca7eac |

- 본편 자료는 이 저장소 main `ch16/`에 있다.
- `CH16_Jazzy_Debug_Viz_Test_3H_R01_KO_Student.pptx`와
  `CH16_Jazzy_Lab_WS.zip`은 본편 R01 자산을 변경 없이 재사용한다.

## CI 증거

- 본편: https://github.com/silverbjin/ROS2_Executor_Lab/actions/runs/50726581572
  (실행 #43, PASS + HOLD 1)
- 심화: https://github.com/silverbjin/ROS2_Executor_Lab/actions/runs/50742097952
  (실행 #50, 16 PASS 0 FAIL 0 HOLD)

## 시작하기

진행은 `docs/STUDENT_ADV_LAB_GUIDE_KO.md`를 따른다. 자기
점검·설계 판단은 워크북에 먼저 기록하고(Zone A), 힌트는
H1→H2→H3 한 단계씩만 열어 사용 단계를 진도표에 남긴다.

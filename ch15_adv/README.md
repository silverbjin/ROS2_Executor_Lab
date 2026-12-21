# CH15 선택 심화 모듈 — 실무 Lifecycle·Composition·빌드·실행 (학생용, 자율학습형)

본편 CH15 "Lifecycle·Composition과 빌드·실행"(강의 180분 + 실습
180분) Standard 이상을 마친 학생을 대상으로 하는 선택 심화
모듈이다. 자율학습 슬라이드 12장(예상 90분)과 심화 실습
120분(LAB-A1~A8)으로 구성되며, 현장 증상(부분 기동, 파라미터
미반영, 연쇄 정지, 빌드 지연)을 증거로 진단하고 설정 변경·
복구·회귀 검증까지 남기는 실무 운영 능력을 다룬다. 강사 설명
없이 혼자 읽고 진행하는 자율학습형이므로, 자기 점검 답을 먼저
적고 다음 장 하단에서 확인하는 규칙을 지키세요.

## 구성

| 경로 | 내용 |
|---|---|
| `docs/STUDENT_ADV_LAB_GUIDE_KO.md` | 학생 실습 가이드 (자율학습·실습 진행표) |
| `docs/CH15_ADV_WORKBOOK_KO.md` | 워크북 심화판 3양식 + 자율학습 진도표 |
| `docs/SETUP_ADV_KO.md` | 환경 준비 |
| `docs/RESULT_TEMPLATE_ADV_KO.md` | 제출 양식 |
| `ch15_adv_ws/` | Starter 워크스페이스 (4패키지, 단위 테스트 13개) |

## 강의 슬라이드·실습 ZIP (Releases ch15-v2)

PPTX와 ZIP 바이너리는 이 저장소의 GitHub Releases `ch15-v2`
자산으로 배포한다. 저장소 파일이 아니므로 Releases 페이지에서
내려받는다.

| 파일 | 크기(bytes) | SHA256 |
|---|---:|---|
| CH15_Jazzy_Lifecycle_Composition_3H_R01_KO_Student.pptx | 122,451 | 06c42bce7e639cf23ead31e793104968bbcb68d213f1cec393d66195ae5cfa96 |
| CH15_Jazzy_Lifecycle_Adv_R01_KO_Student.pptx | 68,083 | 257dd9c91da15b0175d24683fc28f70aead143e144d7d79f092c6cbfe365ca28 |
| CH15_Jazzy_Adv_Lab_WS.zip | 39,572 | 08fcfe52c786d0ca89861e22568cd545681696584d65d6e51769832528f9cb29 |
| CH15_Jazzy_Lab_WS.zip | 12,255 | 34862ba69999036d2fabaf67fa4c1946c7ac482f13d6440f3928ac4051465a86 |

- 본편 자료는 이 저장소 main `ch15/`에 있다.
- `CH15_Jazzy_Lifecycle_Composition_3H_R01_KO_Student.pptx`와
  `CH15_Jazzy_Lab_WS.zip`은 본편 R01 자산을 변경 없이 재사용한다.

## CI 증거

- 본편: Lab CI 실행 #17 전 항목 PASS (본편 R01)
- 심화: https://github.com/silverbjin/ROS2_Executor_Lab/actions/runs/50690510028
  (실행 #36, 전 항목 PASS, Docker/deb 생성 HOLD 1건)

## 시작하기

환경 준비는 `docs/SETUP_ADV_KO.md`, 진행은
`docs/STUDENT_ADV_LAB_GUIDE_KO.md`를 따른다. 자기 점검·설계
판단은 워크북에 먼저 기록하고(Zone A), 힌트는 H1→H2→H3 한
단계씩만 열어 사용 단계를 진도표에 남긴다.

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

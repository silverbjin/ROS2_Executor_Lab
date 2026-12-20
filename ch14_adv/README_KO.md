# CH14 선택 심화 모듈 — 실무 TF2 (학생용)

본편 CH14 "TF2 좌표 변환"(강의 180분 + 실습 180분)을 마친 학생을
대상으로 하는 선택 심화 모듈이다. 심화 강의 90분(12장)과 심화
실습 120분(LAB-A1~A8)으로 구성되며, 현장 증상을 증거로 진단하고
수정·회귀 검증까지 남기는 실무 판단 능력을 다룬다.

## 구성

| 경로 | 내용 |
|---|---|
| `docs/STUDENT_ADV_LAB_GUIDE_KO.md` | 학생 실습 가이드 (120분 운영안) |
| `docs/CH14_ADV_WORKBOOK_KO.md` | 워크북 심화판 3양식 |
| `docs/SETUP_ADV_KO.md` | 환경 준비 |
| `docs/RESULT_TEMPLATE_ADV_KO.md` | 제출 양식 |
| `ch14_adv_ws/` | Starter 워크스페이스 (4패키지, 단위 테스트 15개) |

## 강의 슬라이드·실습 ZIP (Releases ch14-v2)

PPTX와 ZIP 바이너리는 이 저장소의 GitHub Releases `ch14-v2`
자산으로 배포한다. 저장소 파일이 아니므로 Releases 페이지에서
내려받는다.

| 파일 | 크기(bytes) | SHA256 |
|---|---:|---|
| CH14_Jazzy_TF2_3H_R02_KO_Student.pptx | 121,839 | c045192a2901339bed85a6d5358900dfcead5916369b3b57ddf6f47324ef8bb5 |
| CH14_Jazzy_TF2_Adv_R01_KO_Student.pptx | 56,741 | 947fe131967a1436b3e3aaedacd3359467fe6207c1feb50211e5e2770aae60d8 |
| CH14_Jazzy_Adv_Lab_WS.zip | 78,265 | 062b44ccd57a7176b4fd1eace87eecae45015f830fafeec74df142f2987815c9 |
| CH14_Jazzy_Lab_WS.zip | 20,788 | 2cd852dadfbc26c217e4cc044cd5125cadda8aff9d2aabfdf4e1dd3d88af1388 |

- 본편 자료는 이 저장소 main `ch14/`에 있다. 본편 미니 퀴즈
  4번 문항이 추가된 R02 슬라이드를 사용한다(총점 10점).
- `CH14_Jazzy_Lab_WS.zip`은 본편 R01 자산을 변경 없이 재사용한다.

## CI 증거

- 본편: https://github.com/silverbjin/ROS2_Executor_Lab/actions/runs/50238100502
  (실행 #13, 전 항목 PASS)
- 심화: https://github.com/silverbjin/ROS2_Executor_Lab/actions/runs/50636262822
  (실행 #21, 전 항목 PASS 26개, LAB-A1~A8)

## 시작하기

환경 준비는 `docs/SETUP_ADV_KO.md`, 실습 진행은
`docs/STUDENT_ADV_LAB_GUIDE_KO.md`를 따른다. 예측은 워크북에
먼저 기록하고, `tools/preview.py`와 단위 테스트의 기대값은 예측
기록 후 대조용으로만 연다.

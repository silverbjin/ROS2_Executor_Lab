# CH23 훈련생 실습 가이드 R01
## [실습] 동차변환 4×4 합성 (NumPy)

전체 180분 실습 중심: 도입 강의 35분(A01~A03, 장표 18장 중
S-01~S-12) + 실습 145분(B01~B07, S-13~S-18 전환·판정·정리).
Native Ubuntu 24.04, Python 3.12, NumPy 1.26 이상, pytest 기준입니다.
워크북 2양식(Evidence Workbook, Achievement & Learning Log)을
함께 사용합니다. AI 협업 미션은 없습니다.

**손 계산 먼저, 코드 실행은 그 다음.** 예상값을 워크북에 먼저
적지 않으면 실행 결과를 판정으로 인정하지 않습니다. 시간·잔차
측정은 예상 경향과 측정 조건을 먼저 기록한 뒤 실행하고, 결과
방향이 예상과 반대여도 근거 서술로 평가합니다(판정 분리).
FAIL/HOLD/NOT_RUN도 지우지 않고 남깁니다.

**규약·경계 계약을 적을 때마다 함께 명세합니다:** T_AB는 "B의 점을 A로", p_A=T_AB@p_B, 합성 T_AC=T_AB@T_BC(오른쪽 먼저 적용), 점 w=1/방향 w=0(법선 공변 단서), make_T·inv_T 입력 계약(shape·유한성·R 직교성·마지막 행, 위반 시 ValueError, 전제는 회전이 아닌 직교), 피벗 0·특이 행렬 ValueError, 잔차 수직 상대 임계값 1e-10, isclose/allclose 판정(배열 == 판정 금지), 시간·잔차 우위는 합격 판정·CI assert에서 제외, pytest skip은 PASS가 아님.

### 학습 목표
- LO-01 4×4 블록 구조·점 w=1/방향 w=0(법선 공변 단서),
  make_T·inv_T 입력 계약 포함 구현
- LO-02 T_AB 규약 합성 순서 의존성 수치 앵커 확인, 역변환
  성질+점·방향·왕복 앵커 판정
- LO-03 inv_T 근거를 구조 보존·직교 전제 안정성으로 설명,
  solve 대 inv 원칙과 시간·잔차 측정 판정 분리
- LO-04 naive_gauss 구현, 재설계 사양(ε=1e-8·float32) 피벗팅
  재현, 작은 피벗 대 악조건 구분
- LO-05 lstsq·정규방정식 한계(cond 제곱·rank 부족), 잔차 수직
  허용 오차 판정, 노트북↔모듈↔테스트 왕복·Restart & Run All

### 실습 145분 운영안 (도입 35분과 합쳐 전체 180분)
| 구간 | 분 | 활동 | 기록 | Zone |
|---|---:|---|---|---|
| B01 | 10 | 환경·기준값: Python·NumPy·pytest 확인, 점·방향 변환과 합성 손 계산 기준값, 노트북 첫 셀 | 환경·손 계산 기준값 | D+A |
| B02 | 30 | 실습 1·2·3 make_T·inv_T(입력 계약 포함), 점 변환 앵커, 점 대 방향 차이 | 예상/실제 대조 | A→B |
| B03 | 25 | 실습 4·5 합성 순서 반례·차이 노름, 제공/학생 테스트·pytest | 테스트 코드·순서 반례 기록 | A→B |
| B04 | 15 | 실습 6·7 시간·잔차 측정 기록·경향 해석(판정 분리) | 측정 조건·결과·해석 | D+A |
| B05 | 25 | 실습 8·9 naive_gauss·피벗팅 재설계 재현, lstsq·잔차 수직 | 소거 코드·피팅·잔차 기록 | A→B |
| B06 | 15 | 연습문제 L1 필수·L2 수준별 | 풀이 과정·자기 판정 | A |
| B07 | 25 | 미니 퀴즈 5문항·독립 설명, Restart & Run All, 회고 | 퀴즈 답안·재현 기록·Learning Log | A+D |

합계 145분, 도입 35분과 합쳐 180분, 휴식 별도. 실습 4 그림
부분과 실습 10 시각화는 선택·판정 제외, 미래 참조 예고는 해설
한정·평가 제외입니다. 시간이 초과되면 L2 배정과 선택 실습을
과제로 돌리고 필수 실습·L1·퀴즈·Restart & Run All을 보존합니다.
B04 측정이 느린 PC에서는 축소 크기 대체 경로를 씁니다.

## 시작
1. `CH23_Lab_WS.zip`을 풀면 `ch23_ws/`가 나옵니다(노트북·테스트 포함).
2. `cd ch23_ws && bash tools/env.sh`로 Python·NumPy·pytest 버전을
   확인해 워크북에 기록합니다.
3. 검산만 보려면 `python3 src/check_demos.py --numpy-only`와
   `python3 tools/run_notebook.py`(TODO 완성 전에도 PASS가 정상).
   시간·잔차 측정은 `--timing`으로만 RECORD 출력하며 판정하지 않습니다.
4. TODO-1~3을 `src/transform.py`에, TODO-4·5를
   `tests/test_transform_student.py`에 완성합니다. 제공 테스트
   `tests/test_transform.py`(19케이스)는 판정 공개·수정 금지이며,
   미완성 상태에서는 입력 계약 6케이스 PASS·나머지 13케이스가
   NotImplementedError로 실패하고 학생 테스트 placeholder 2건이
   skip되는 것이 정상입니다(skip은 PASS가 아닙니다). pytest는
   워크스페이스 루트에서 `python3 -m pytest tests/ -v`로 실행하고,
   import 경로는 루트 `conftest.py`가 고정합니다.
5. 노트북 `notebooks/23_transform.ipynb` TODO 셀 placeholder를
   완성해 주석 assert를 풉니다. 시간 측정 셀은 판정 제외이며
   측정 조건을 기록합니다. Jupyter가 없으면 .py 실행+pytest
   대체 경로를 쓰며 판정 기준은 동일합니다. 완성 후
   `bash tools/check.sh` 전체 PASS에 도달합니다.
6. 연습문제는 `exercises/CH23_EXERCISE_SET_STUDENT_KO.md`
   (문제+힌트 20문항). 자기 판정을 먼저 적은 뒤 강사 공개본과
   대조합니다.

## 판정 순서
- 변환: ① T_AB 첨자·순서 표기 ② 점·방향 앵커 ③ 왕복·성질
  ④ allclose/isclose 대조
- 입력 계약: ① shape·유한성 ② R 직교성 ③ 마지막 행,
  위반 항목 기록
- 측정: ① 측정 조건(반복 수·행렬 크기·dtype·버전) 기록
  ② 결과 기록 ③ 경향 해석(우위 판정 아님)
- 피벗팅: ① dtype 확인 ② 무피벗/부분 피벗팅 오차 규모
  ③ cond와 구분
- 최소자승: ① lstsq coef ② 잔차 수직 상대값·임계값
  ③ rank·cond 단서
- 테스트: ① 수집 케이스 수 ② skip 구분 ③ 실패 원인 분류
- 재현: ① Restart & Run All(또는 .py 전체 재실행+pytest)
이 순서를 Evidence에 기록합니다.

## 제출
워크북 2양식, TODO 완성 코드·학생 작성 테스트와 노트북,
검산·pytest 로그, 측정 기록, 퀴즈 답안, 독립 설명.

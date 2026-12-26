# CH21 훈련생 실습 가이드 R01
## [실습] NumPy 벡터·행렬·내적/외적 연산

전체 180분 실습 중심: 도입 강의 35분(A01~A03, 장표 18장 중
S-01~S-12) + 실습 145분(B01~B07, S-13~S-18 전환·판정·정리).
Native Ubuntu 24.04, Python 3.12, NumPy 1.26 이상 기준입니다.
워크북 2양식(Evidence Workbook, Achievement & Learning Log)을
함께 사용합니다. AI 협업 미션은 없습니다.

**손 계산 먼저, 코드 실행은 그 다음.** 예상값을 워크북에 먼저
적지 않으면 실행 결과를 판정으로 인정하지 않습니다. FAIL/HOLD/
NOT_RUN도 지우지 않고 남깁니다.

**경계 계약을 적을 때마다 함께 명세합니다:** 영벡터·퇴화 입력은
NaN이 아닌 ValueError, eps=1e-12 스케일 단서(작은 스케일에서는
eps 조정), arccos 클립, 법선 부호 집합 {n, -n} 대조,
isclose/allclose 판정(배열 == 판정 금지).

### 학습 목표
- LO-01 노트북 셀 사이클, shape·dtype 구분, dot/@ 동치 범위(1·2차원)
- LO-02 내적·각도(클립)·단위벡터, 외적·법선 부호·skew,
  정사영·잔차 구현과 영벡터·일직선 경계 가드 판정
- LO-03 rank·det 판정의 정방·정확 수학 전제와 SVD 허용 오차 한계,
  시드 고정 무작위 분포 해석
- LO-04 == 붕괴 예시 제작, isclose/allclose rtol·atol 역할 선택·판정
- LO-05 Restart & Run All 재현성, src/ 모듈 분리, 정적 렌더
  시각화 해석(판정 제외)

### 실습 145분 운영안 (도입 35분과 합쳐 전체 180분)
| 구간 | 분 | 활동 | 기록 | Zone |
|---|---:|---|---|---|
| B01 | 15 | 환경·기준값: 버전 확인, a·b·각도·a×b·정사영 손 계산 기준값, 노트북 첫 셀 | 환경·기준값 | D+A |
| B02 | 30 | 실습 1~4 내적·각도(클립), 정규화·0 벡터 가드, project·잔차, cross 수직 검증 | 예상/실제 대조 | A→B |
| B03 | 30 | 실습 5~7 skew·allclose와 src/vectors.py 완성, plane_normal, rank·det | 모듈 코드·판정 근거 | A→B |
| B04 | 20 | 실습 10 == 실패·isclose 성공 제작, 실습 8 축소 시드 고정 rank 분포 | 허용 오차·분포 기록 | A→B |
| B05 | 25 | 연습문제 L1 필수·L2 수준별 | 풀이 과정·자기 판정 | A |
| B06 | 15 | 미니 퀴즈 5문항·독립 설명 | 퀴즈 답안·설명 | A |
| B07 | 10 | 실습 11 Restart & Run All 확인·회고 | 재현 기록·Learning Log | D+A |

합계 145분, 도입 35분과 합쳐 180분, 휴식 별도. 실습 9
Matplotlib 3D 시각화는 선택(정적 렌더 기본, 판정 제외)입니다.
시간이 초과되면 실습 8 축소분과 L2 배정을 과제로 돌리고
필수 실습·L1·퀴즈·Restart & Run All을 보존합니다.

## 시작
1. `CH21_Lab_WS.zip`을 풀면 `ch21_ws/`가 나옵니다(노트북 포함).
2. `cd ch21_ws && bash tools/env.sh`로 Python·NumPy 버전을
   확인해 워크북에 기록합니다.
3. 검산만 보려면 `python3 src/check_demos.py --numpy-only`와
   `python3 tools/run_notebook.py`(TODO 완성 전에도 PASS가 정상).
4. TODO-1~6을 `src/vectors.py`와 기록 틀에 완성하고, 노트북
   `notebooks/21_vectors.ipynb` TODO 셀 placeholder를 완성해
   주석 assert를 풉니다. Jupyter가 없으면 .py 실행 대체 경로를
   쓰며 판정 기준은 동일합니다. 완성 후 `bash tools/check.sh`
   전체 PASS에 도달합니다.
5. 연습문제는 `exercises/CH21_EXERCISE_SET_STUDENT_KO.md`
   (문제+힌트 20문항). 자기 판정 후 강사가 공개합니다.

## 판정 순서
- 벡터 연산: ① shape·dtype ② 영벡터·퇴화 가드(ValueError)
  ③ allclose/isclose 대조
- 각도: ① norm 가드 ② cos를 [-1,1]로 클립 ③ arccos
- 법선: ① 일직선 퇴화 확인 ② 외적 정규화 ③ 부호 집합 대조
- rank·det: ① 정방·정확 수학 전제 ② SVD 허용 오차 한계
  ③ det 단독 판정 금지
- 재현: ① 시드 고정 ② Restart & Run All(또는 .py 전체 재실행)
이 순서를 Evidence에 기록합니다.

## 제출
워크북 2양식, TODO 완성 코드와 노트북, 검산 로그, 퀴즈 답안,
독립 설명.

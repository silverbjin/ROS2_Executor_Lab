# CH22 훈련생 실습 가이드 R01
## [실습] 회전 행렬 NumPy 구현과 pytest 검증

전체 180분 실습 중심: 도입 강의 35분(A01~A03, 장표 18장 중
S-01~S-12) + 실습 145분(B01~B07, S-13~S-18 전환·판정·정리).
Native Ubuntu 24.04, Python 3.12, NumPy 1.26 이상, pytest 기준입니다.
워크북 2양식(Evidence Workbook, Achievement & Learning Log)을
함께 사용합니다. AI 협업 미션은 없습니다.

**손 계산 먼저, 코드 실행은 그 다음.** 예상값을 워크북에 먼저
적지 않으면 실행 결과를 판정으로 인정하지 않습니다. 테스트는
통과/실패해야 할 구현을 먼저 기록한 뒤 실행합니다.
FAIL/HOLD/NOT_RUN도 지우지 않고 남깁니다.

**규약·경계 계약을 적을 때마다 함께 명세합니다:** 능동 열벡터 R@p·오른손 규칙·합성은 오른쪽 먼저 적용·오일러 ZYX, 스칼라 각도 계약(배열·NaN·inf는 ValueError, 비수치는 TypeError), 직교+det 결합 판정(det·직교 단독 금지), 재직교화 임계값 1e-12와 오차 노름 기록, Gram-Schmidt 퇴화 가드·det 부호 보존, isclose/allclose 판정(배열 == 판정 금지), pytest skip은 PASS가 아님.

### 학습 목표
- LO-01 축별 회전 함수 구현, 능동 열벡터·오른손·라디안 규약 명세,
  오른손 순환에서 rot_y sin 부호 도출
- LO-02 합성 순서·오일러 ZYX 표기, 역회전=전치, 직교+det=1인
  SO(3) 판정과 반사 반례 구분
- LO-03 누적 오차 노름 정량 기록, Gram-Schmidt 전제(det 부호
  보존·퇴화 가드·열 순서 편향), SVD 극분해와 GS 구분
- LO-04 pytest 성질 테스트 맹점 재현, 기준 벡터 앵커·축 보존·
  합성 순서 반례 테스트를 parametrize로 설계·작성
- LO-05 노트북↔모듈↔테스트 왕복·import 경로 고정,
  Restart & Run All 재현, 로드리게스(선택)·scipy(해설 한정) 구분

### 실습 145분 운영안 (도입 35분과 합쳐 전체 180분)
| 구간 | 분 | 활동 | 기록 | Zone |
|---|---:|---|---|---|
| B01 | 15 | 환경·기준값: Python·NumPy·pytest 확인, 기준 벡터 회전·rot_y 부호 손 계산, 노트북 첫 셀 | 환경·손 계산 기준값 | D+A |
| B02 | 30 | 실습 1·3·4 회전 함수·3축 앵커, 순서 의존성 차이 노름, det·반사 비교 | 예상/실제 대조 | A→B |
| B03 | 25 | 실습 5·6 누적 오차 노름·GS 복구 전후, src/rotation.py 모듈 완성·import 확인 | 모듈 코드·오차 기록 | A→B |
| B04 | 30 | 실습 7 제공 테스트 실행·케이스 수 확인, 성질 테스트 맹점 재현, 학생 작성 테스트 완성 | 테스트 코드·맹점 기록 | A→B |
| B05 | 20 | 연습문제 L1 필수·L2 수준별 | 풀이 과정·자기 판정 | A |
| B06 | 15 | 미니 퀴즈 5문항·독립 설명 | 퀴즈 답안·설명 | A |
| B07 | 10 | 실습 10 Restart & Run All 확인·회고 | 재현 기록·Learning Log | D+A |

합계 145분, 도입 35분과 합쳐 180분, 휴식 별도. 실습 2 시각화와
실습 8 로드리게스는 선택(시각화는 판정 제외), 실습 9 scipy는
해설 한정·평가 제외입니다. 시간이 초과되면 L2 배정과 선택
실습을 과제로 돌리고 필수 실습·L1·퀴즈·Restart & Run All을
보존합니다.

## 시작
1. `CH22_Lab_WS.zip`을 풀면 `ch22_ws/`가 나옵니다(노트북·테스트 포함).
2. `cd ch22_ws && bash tools/env.sh`로 Python·NumPy·pytest 버전을
   확인해 워크북에 기록합니다.
3. 검산만 보려면 `python3 src/check_demos.py --numpy-only`와
   `python3 tools/run_notebook.py`(TODO 완성 전에도 PASS가 정상).
4. TODO-1~3을 `src/rotation.py`에, TODO-4·5를
   `tests/test_rotation_student.py`에 완성합니다. 제공 테스트
   `tests/test_rotation.py`(48케이스)는 판정 공개·수정 금지이며,
   미완성 상태에서는 48건이 NotImplementedError로 실패하고 학생
   테스트 placeholder 2건이 skip되는 것이 정상입니다(skip은
   PASS가 아닙니다). pytest는 워크스페이스 루트에서
   `python3 -m pytest tests/ -v`로 실행하고, import 경로는 루트
   `conftest.py`가 고정합니다.
5. 노트북 `notebooks/22_rotation.ipynb` TODO 셀 placeholder를
   완성해 주석 assert를 풉니다. Jupyter가 없으면 .py 실행+pytest
   대체 경로를 쓰며 판정 기준은 동일합니다. 완성 후
   `bash tools/check.sh` 전체 PASS에 도달합니다.
6. 연습문제는 `exercises/CH22_EXERCISE_SET_STUDENT_KO.md`
   (문제+힌트 20문항). 자기 판정을 먼저 적은 뒤 강사 공개본과
   대조합니다.

## 판정 순서
- 회전 함수: ① 규약·순서 표기 ② 기준 벡터 앵커·축 보존
  ③ 직교·det 성질 ④ allclose/isclose 대조
- SO(3): ① 직교 ② det ③ 두 조건 결합(det·직교 단독 금지)
- 누적 오차: ① 오차 노름 정량 기록 ② 임계값 1e-12와 비교
  ③ allclose 기본값 판정과 구분
- 재직교화: ① 퇴화 가드 ② det 부호 보존 전제 ③ 복구 후 노름
- 테스트: ① 수집 케이스 수 ② skip 구분 ③ 실패 원인 분류
- 재현: ① Restart & Run All(또는 .py 전체 재실행+pytest)
이 순서를 Evidence에 기록합니다.

## 제출
워크북 2양식, TODO 완성 코드·학생 작성 테스트와 노트북,
검산·pytest 로그, 퀴즈 답안, 독립 설명.

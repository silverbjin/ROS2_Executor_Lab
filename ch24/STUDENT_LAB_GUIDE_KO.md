# CH24 훈련생 실습 가이드 R01
## [실습] 좌표 변환 체인 base → link → camera

전체 180분 실습 중심: 도입 강의 35분(A01~A03, 장표 18장 중
S-01~S-12) + 실습 145분(B01~B07, S-13~S-18 전환·판정·정리).
Native Ubuntu 24.04, Python 3.12, NumPy 1.26 이상, pytest 기준입니다.
워크북 2양식(Evidence Workbook, Achievement & Learning Log)을
함께 사용합니다. AI 협업 미션은 없습니다.

**손 계산 먼저, 코드 실행은 그 다음.** 예상값을 워크북에 먼저
적지 않으면 실행 결과를 판정으로 인정하지 않습니다. 왕복 오차
측정은 예상 경향과 측정 조건을 먼저 기록한 뒤 실행하고, 오차
절대값이 예상과 달라도 상대 판정 근거 서술로 평가합니다(판정
분리). FAIL/HOLD/NOT_RUN도 지우지 않고 남깁니다.

**규약·경계 계약을 적을 때마다 함께 명세합니다:** T_AB는 "B의 점을 A로", p_base=T_base_link@T_link_cam@p_cam(오른쪽 먼저 적용), 트리 경로 방향이 역변환 구간을 정함, 카메라 축 규약(x 전방 예시 대 ROS 광학 z 전방) 명시, 점 (3,)·점군 (N,3)·빈 점군 (0,3) 허용·유한성·변환 마지막 행·직교성 위반은 ValueError, 방향 w=0 경로 구분(법선 공변 단서), 축 복원 전 회전 검증(직교성+det=+1), θ=0 축 미정의·θ=180° 부호 임의, 축 부호는 반대칭 부분·R 재구성으로 확정, 쿼터니언 (w,x,y,z) 표기 의무, allclose/isclose 판정(배열 == 판정 금지), 왕복 오차 절대값·scipy 결과는 합격 판정·CI assert에서 제외, pytest skip은 PASS가 아님.

### 학습 목표
- LO-01 T_AB 체인·트리 역변환 구간·카메라 축 규약·정적 전제·
  변환 출처 구분
- LO-02 camera_point_to_base·N점 벡터화 입력 계약 포함 구현,
  앵커 판정
- LO-03 왕복 맹점 순서 반례+앵커 병행, 오차 상대 판정·판정 분리
- LO-04 회전 검증 후 축-각 복원, θ 경계, 축 부호 쌍 확정,
  쿼터니언 (w,x,y,z) 재구성 검증, scipy 해설
- LO-05 노트북↔모듈↔테스트 왕복, 제공/학생 테스트 분리,
  Restart & Run All

### 실습 145분 운영안 (도입 35분과 합쳐 전체 180분)
| 구간 | 분 | 활동 | 기록 | Zone |
|---|---:|---|---|---|
| B01 | 10 | 환경·기준값: Python·NumPy·pytest 확인, 90° 단위 앵커 체인 손 계산 기준값, 노트북 첫 셀 | 환경·손 계산 기준값 | D+A |
| B02 | 30 | 실습 1·2·3 두 변환 정의, camera_point_to_base 구현(입력 계약 포함)·앵커 확인, 왕복 확인에 순서 반례 병행 | 예상/실제 대조 | A→B |
| B03 | 25 | 실습 4 N점 벡터화·반복문 대조, 방향 w=0 구분, 왕복 오차 측정 기록·상대 판정 해석(판정 분리) | 벡터화 코드·측정 조건·해석 | A→B, D |
| B04 | 25 | 실습 6 회전 검증 후 축-각 복원·θ 경계·부호 확정, 쿼터니언 생성·재구성 검증 | 축-각·쿼터니언 코드·부호 기록 | A→B |
| B05 | 20 | 실습 8 모듈 완성, 제공/학생 테스트·pytest | 테스트 코드·판정 기록 | A→B |
| B06 | 15 | 연습문제 L1 필수·L2 수준별 | 풀이 과정·자기 판정 | A |
| B07 | 20 | 미니 퀴즈 5문항·독립 설명, Restart & Run All, 회고 | 퀴즈 답안·재현 기록·Learning Log | A+D |

합계 145분, 도입 35분과 합쳐 180분, 휴식 별도. 실습 5 시각화는
선택·판정 제외, 실습 7 scipy 비교와 심화·미래 참조 예고는 해설
한정·평가 제외입니다. 시간이 초과되면 L2 배정과 선택 실습을
과제로 돌리고 필수 실습·L1·퀴즈·Restart & Run All을 보존합니다.
B03 오차 측정이 느린 PC에서는 점군 크기 축소 대체 경로를 씁니다.

## 시작
1. `CH24_Lab_WS.zip`을 풀면 `ch24_ws/`가 나옵니다(노트북·테스트 포함).
2. `cd ch24_ws && bash tools/env.sh`로 Python·NumPy·pytest 버전을
   확인해 워크북에 기록합니다.
3. 검산만 보려면 `python3 src/check_demos.py --numpy-only`와
   `python3 tools/run_notebook.py`(TODO 완성 전에도 PASS가 정상).
   왕복 오차 측정은 `--error-record`로만 RECORD 출력하며 절대값을
   판정하지 않습니다. scipy 결과도 판정하지 않습니다.
4. TODO-1~4를 `src/coordinate_chain.py`에, TODO-5를
   `tests/test_coordinate_chain_student.py`에 완성합니다.
   `src/rotation.py`(CH22 재사용분)와 `src/transform.py`(CH23
   make_T·inv_T)는 완성본 동봉이며 수정 금지입니다. 제공 테스트
   `tests/test_coordinate_chain.py`(24케이스)는 판정 공개·수정
   금지이며, 미완성 상태에서는 입력 계약 6+회전 검증 3케이스
   PASS·나머지 15케이스가 NotImplementedError로 실패하고 학생
   테스트 placeholder 2건이 skip되는 것이 정상입니다(skip은 PASS가
   아닙니다). pytest는 워크스페이스 루트에서
   `python3 -m pytest tests/ -v`로 실행하고, import 경로는 루트
   `conftest.py`가 고정합니다.
5. 노트북 `notebooks/24_chain.ipynb` TODO 셀 placeholder를 완성해
   주석 assert를 풉니다. 오차 기록 셀은 판정 제외이며 측정 조건을
   기록합니다. scipy 셀은 해설·선택이며 없으면 skip합니다.
   Jupyter가 없으면 .py 실행+pytest 대체 경로를 쓰며 판정 기준은
   동일합니다. 완성 후 `bash tools/check.sh` 전체 PASS에 도달합니다.
6. 연습문제는 `exercises/CH24_EXERCISE_SET_STUDENT_KO.md`
   (문제+힌트 20문항). 자기 판정을 먼저 적은 뒤 강사 공개본과
   대조합니다.

## 판정 순서
- 체인: ① T_AB 첨자·순서 표기 ② 앵커 ③ 순서 반례 ④ 왕복
  (왕복만으로 정확성 단정 금지) ⑤ allclose/isclose 대조
- 입력 계약: ① shape ② 유한성 ③ 마지막 행·직교성, 위반 항목 기록
- 오차 측정: ① 측정 조건(점 수·스케일·시드·버전) 기록
  ② 대표 오차·상대값 기록 ③ 상대 판정 해석(절대값 판정 아님)
- 축-각: ① 회전 검증(직교성+det=+1) ② θ 경계 ③ 부호 확정
  (반대칭 부분·R 재구성)
- 쿼터니언: ① (w,x,y,z) 표기 ② 단위 노름 ③ R 재구성 대조
- 테스트: ① 수집 케이스 수 ② skip 구분 ③ 실패 원인 분류
- 재현: ① Restart & Run All(또는 .py 전체 재실행+pytest)
이 순서를 Evidence에 기록합니다.

## 제출
워크북 2양식, TODO 완성 코드·학생 작성 테스트와 노트북,
검산·pytest 로그, 오차 측정 기록, 퀴즈 답안, 독립 설명.

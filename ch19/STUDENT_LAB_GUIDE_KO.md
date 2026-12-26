# CH19 훈련생 실습 가이드 R01
## 동차 좌표 변환 4×4(SE(3))와 포즈 표현 3종

Native Ubuntu 24.04, Python 3.12, NumPy 1.26 이상 기준입니다.
강의 장표 36장과 워크북 2양식(Evidence Workbook, Achievement &
Learning Log)을 함께 사용합니다. AI 협업 미션은 없습니다.

**손 계산 먼저, NumPy 검산은 그 다음.** 예상값을 워크북에 먼저
적지 않으면 검산 결과를 판정으로 인정하지 않습니다. FAIL/HOLD/
NOT_RUN도 지우지 않고 남깁니다.

**변환은 적을 때마다 방향을 명세합니다:** T_AB: B→A,
p_A=T_AB·p_B, 합성 T_AC=T_AB·T_BC(오른쪽부터 적용),
역변환 [Rᵀ, -Rᵀt](R 직교·det=+1 전제). 방향 없는 변환 서술은
판정에서 FAIL입니다.

### 학습 목표
- LO-01 동차좌표 w=1(점)/w=0(방향) 구분·법선 단서(강체 변환 한정)
- LO-02 SE(3) 블록·합성·역변환·T_AB 표기 규약 명세
- LO-03 해의 세 경우 rank 판정·가우스 소거·부분 피벗팅
- LO-04 가역 동치(det≠0 ⟺ rank=n ⟺ 유일해)·solve 대 inv 판정
- LO-05 최소자승 유도·lstsq·포즈 표현 3종 선택

### 실습 180분 운영안
| 구간 | 분 | 활동 | 기록 | Zone |
|---|---:|---|---|---|
| B01 | 20 | 환경 확인·기준 손 계산 2문항(점/방향 변환) | 환경·기준값 | D+B |
| B02 | 35 | 실습 1~5 T 작성·점 변환·점 대 방향·고정 수치 체인 합성·역변환과 T⁻¹T=I | 예상/실제 대조 | A→B |
| B03 | 35 | 실습 6~8 가우스 소거 첨가행렬 기록·rank 유일해 확인·피벗팅 실험(재설계 예제) | 소거 기록·판정 근거·피벗팅 대조 로그 | A→B |
| B04 | 30 | 실습 9~10 최소자승 손 계산·polyfit 순서 주의, solve·matrix_rank·lstsq 검산·잔차 출력, 전체 재검산 | 최소자승 계산·검산 로그·판정 | A/D |
| B05 | 35 | 연습문제 L1 필수·L2 수준별 | 풀이 과정·자기 판정 | A |
| B06 | 15 | L3 선택·미니 퀴즈·독립 설명 | 퀴즈 답안·설명 | A |
| B07 | 10 | 회고 | Learning Log | A |

합계 180분, 휴식 별도. 시간이 초과되면 B06 L3를 과제로 돌리고
L1 필수와 퀴즈를 보존합니다.

## 시작
1. `CH19_Lab_WS.zip`을 풀면 `ch19_ws/`가 나옵니다.
2. `cd ch19_ws && bash tools/env.sh`로 Python·NumPy 버전을
   확인해 워크북에 기록합니다.
3. NumPy 검산만 보려면 `python3 src/check_demos.py --numpy-only`
   (TODO 완성 전에도 PASS가 정상입니다).
4. TODO-1~4를 `src/rules.py` 골격에, TODO-5 기록 틀을
   `src/student_exercise.py`에 완성한 뒤 `bash tools/check.sh`
   전체 PASS에 도달합니다. 경계 계약: w는 1(점)/0(방향)만
   허용(그 외 ValueError), 역변환 공식은 R 직교·det=+1 판정
   후에만 사용, rank 부족 최소자승은 유일성을 주장하지 않음,
   polyfit 반환 순서는 (기울기, 절편).
5. 연습문제는 `exercises/CH19_EXERCISE_SET_STUDENT_KO.md`
   (문제+힌트). 정답은 자기 판정 후 강사가 공개합니다.

## 판정 순서
- 변환: ① T_AB: B→A 방향 표기 ② w=1 점/w=0 방향 구분
  ③ 합성은 아래첨자 소거(T_AB·T_BC=T_AC) 점검
- 해의 경우: ① rank A ② rank [A|b] ③ n과 비교
- 가역: ① 정방 ② det≠0 ③ rank=n, 해만 필요하면 solve
이 순서를 Evidence에 기록합니다.

## 제출
워크북 2양식, TODO 완성 코드, 검산 로그, 퀴즈 답안, 독립 설명.

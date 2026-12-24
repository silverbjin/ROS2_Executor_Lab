# CH18 훈련생 실습 가이드 R01
## 회전 행렬 2D→3D, 오일러 각과 짐벌락

Native Ubuntu 24.04, Python 3.12, NumPy 1.26 이상 기준입니다.
강의 장표 36장과 워크북 2양식(Evidence Workbook, Achievement &
Learning Log)을 함께 사용합니다. AI 협업 미션은 없습니다.

**손 계산 먼저, NumPy 검산은 그 다음.** 예상값을 워크북에 먼저
적지 않으면 검산 결과를 판정으로 인정하지 않습니다. FAIL/HOLD/
NOT_RUN도 지우지 않고 남깁니다.

**오일러 각은 적을 때마다 규약을 명세합니다:** ZYX yaw-pitch-roll,
R=Rz(yaw)·Ry(pitch)·Rx(roll), 열벡터 능동 회전. 규약 없는
오일러 각 서술은 판정에서 FAIL입니다.

### 학습 목표
- LO-01 선형변환·열=기저 상·대표 변환 4종 판별
- LO-02 2D 회전 유도→3D Rx·Ry·Rz·능동/수동(R 대 Rᵀ) 구분
- LO-03 행렬식 기하 의미·2링크 특이점(det J·rank)
- LO-04 직교행렬 두 조건·Gram-Schmidt 재직교화(셋째 열 외적)
- LO-05 합성 순서 의존성·오일러 규약 명세·짐벌락=rank 상실

### 실습 180분 운영안
| 구간 | 분 | 활동 | 기록 | Zone |
|---|---:|---|---|---|
| B01 | 20 | 환경 확인·기준 손 계산 2문항(열=기저 상·대표 변환) | 환경·기준값 | D+B |
| B02 | 30 | 실습 1~3 반사 유도·R(90°)·R(30°)²=R(60°) | 예상/실제 대조 | A→B |
| B03 | 30 | 실습 5~7 det 넓이 배율·Rz(30°) 검증·Gram-Schmidt | 판정 근거·직교화 기록 | A→B |
| B04 | 35 | 실습 4·8·9 물체 회전 순서 실험·자코비안 det·짐벌락 수치 확인, 전체 재검산 | 실험 기록·검산 로그·판정 | A/D |
| B05 | 35 | 연습문제 L1 필수·L2 수준별 | 풀이 과정·자기 판정 | A |
| B06 | 20 | L3 선택·미니 퀴즈·독립 설명 | 퀴즈 답안·설명 | A |
| B07 | 10 | 회고 | Learning Log | A |

합계 180분, 휴식 별도. 시간이 초과되면 B06 L3를 과제로 돌리고
L1 필수와 퀴즈를 보존합니다. 실습 4 사진 기록은 개인정보가
드러나지 않는 물체 사진 또는 스케치·서술 기록으로 대체할 수
있습니다.

## 시작
1. `CH18_Lab_WS.zip`을 풀면 `ch18_ws/`가 나옵니다.
2. `cd ch18_ws && bash tools/env.sh`로 Python·NumPy 버전을
   확인해 워크북에 기록합니다.
3. NumPy 검산만 보려면 `python3 src/check_demos.py --numpy-only`
   (TODO 완성 전에도 PASS가 정상입니다).
4. TODO-1~4를 `src/rules.py` 골격에, TODO-5 기록 틀을
   `src/student_exercise.py`에 완성한 뒤 `bash tools/check.sh`
   전체 PASS에 도달합니다. 경계 계약: 회전 판정은 RᵀR=I와
   det=+1 동시 확인(det=-1은 반사), Gram-Schmidt 선형종속
   입력은 ValueError, 3D 재직교화 셋째 열은 외적 r3=r1×r2.
5. 연습문제는 `exercises/CH18_EXERCISE_SET_STUDENT_KO.md`
   (문제+힌트). 정답은 자기 판정 후 강사가 공개합니다.

## 판정 순서 (회전행렬 판정)
① RᵀR=I인지 확인(직교성) ② det=+1인지 확인(det=-1이면 반사)
③ 오일러 각이면 ZYX 규약 명세 확인. 이 순서를 Evidence에
기록합니다.

## 제출
워크북 2양식, TODO 완성 코드, 검산 로그, 퀴즈 답안, 독립 설명.

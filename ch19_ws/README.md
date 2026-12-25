# CH19 동차 좌표 변환 4×4(SE(3))와 포즈 표현 3종 — 실습 워크스페이스

강의 180분 + 실습 180분. 손 계산 → 일반화 → 로봇 응용 → NumPy 검산.
변환 표기 규약: T_AB: B->A, p_A = T_AB * p_B, 합성 T_AC = T_AB * T_BC.

## 실행
- 환경 확인: `bash tools/env.sh` (Python 3.12, NumPy 1.26 이상)
- 검산: `python3 src/check_demos.py --numpy-only` (TODO 완성 전에도 PASS 정상)
- TODO-1~4 완성 후: `bash tools/check.sh` 전체 PASS 도달
  (완성 전에는 단위 테스트 TODO 항목과 RULES 대조가 FAIL인 것이 정상)

## 구성
- `src/rules.py` 판정 로직 골격 (TODO-1~4)
- `src/student_exercise.py` 손 계산·연습문제 기록 틀 (TODO-5)
- `src/check_demos.py` 데모 검산 완성본 (강의 공개 예제)
- `test/test_rules.py` 단위 테스트
- `exercises/` 연습문제 세트 (문제+힌트, 가이드 단계에서 제공)

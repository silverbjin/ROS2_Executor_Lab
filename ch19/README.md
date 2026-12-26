# CH19 동차 좌표 변환 4×4(SE(3))와 좌표 체인 — 통합판 v2 (학생용)

선형대수·3D 좌표 변환 모듈 통합 3(CH19 이론 + CH23 실습 +
CH24 앞부분 좌표 체인 통합). 전체 360분(강의 150분 28장 +
실습 210분 12장, 슬라이드 40장). 손 계산 → 구현 → 경계 →
판정·재현 순서로 학습하며 노트북·워크스페이스·pytest를 병행한다.
변환 표기는 T_AB = "B의 점을 A로"(p_A = T_AB·p_B,
T_AC = T_AB·T_BC)로 고정한다. 포즈 표현 3종과 축-각·쿼터니언은
통합 4(CH20 통합판)에서 다룬다.

- 슬라이드·실습 ZIP·통합 패키지: GitHub Releases `ch19-v2` 자산
  (이전 `ch19-v1`·`ch23-v1`·`ch24-v1`은 이력으로 유지)
- 실습 가이드: `STUDENT_LAB_GUIDE_KO.md`, 환경 준비: `SETUP_KO.md`
- 연습문제 30문항(문제+힌트): `CH19_MERGE_EXERCISE_SET_STUDENT_KO.md`,
  자율학습 부록 27문항(평가 제외):
  `CH19_MERGE_EXERCISE_APPENDIX_STUDENT_KO.md`
- 워크북 2양식: `CH19_MERGE_WORKBOOK_KO.md`
- 실습 워크스페이스: `ch19_ws/` (Starter TODO-1~5·7, 출력 제거
  노트북, 제공 테스트 28케이스·학생 테스트 틀 포함)

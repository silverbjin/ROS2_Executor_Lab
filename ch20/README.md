# CH20 쿼터니언과 SLERP 보간, 그리고 고유값 문제 — 통합판 v2 (학생용)

선형대수·3D 좌표 변환 모듈 통합 4(CH20 이론 + CH24 뒷부분
축-각 복원·쿼터니언 생성 통합, 포즈 표현 3종 포함). 전체
360분(강의 150분 28장 + 실습 210분 12장, 슬라이드 40장).
손 계산 → 구현 → 경계 → 판정·재현 순서로 학습하며
노트북·워크스페이스·pytest를 병행한다. 쿼터니언 성분 순서는
(w,x,y,z)로 고정하고 ROS2·scipy (x,y,z,w) 대응을 변환
지점마다 명시한다. 합성 q2⊗q1이 R2R1에 대응한다.

- 슬라이드·실습 ZIP·통합 패키지: GitHub Releases `ch20-v2` 자산
  (이전 `ch20-v1`·`ch24-v1`은 이력으로 유지)
- 실습 가이드: `STUDENT_LAB_GUIDE_KO.md`, 환경 준비: `SETUP_KO.md`
- 연습문제 30문항(문제+힌트): `CH20_MERGE_EXERCISE_SET_STUDENT_KO.md`,
  자율학습 부록 13문항(평가 제외):
  `CH20_MERGE_EXERCISE_APPENDIX_STUDENT_KO.md`
- 워크북 2양식: `CH20_MERGE_WORKBOOK_KO.md`
- 실습 워크스페이스: `ch20_ws/` (Starter TODO-1~5·7, 출력 제거
  노트북, 제공 테스트 30케이스·학생 테스트 틀 포함)

# CH24 [실습] 좌표 변환 체인 base → link → camera (학생용)

ROS 2 Jazzy 과정 24강 학생 공개본이다. 전체 180분 실습 중심 형식
(도입 강의 35분 + 실습 145분, 슬라이드 18장). CH19·CH23 변환과
CH20 쿼터니언을 체인으로 통합하며 손 계산 재확인 → 구현 → 경계 →
판정·재현 순서로 학습한다. 노트북·워크스페이스·pytest를 병행한다.
변환 표기 T_AB = "B의 점을 A로", p_base = T_base_link @ T_link_cam
@ p_cam(오른쪽 먼저 적용). 왕복 복원만으로 순서 정확성을 단정하지
말고 앵커·순서 반례를 병행하며, 왕복 오차 절대값과 scipy 결과는
판정하지 않고 기록·해석한다.

- 슬라이드·실습 ZIP·통합 패키지: GitHub Releases `ch24-v1` 자산
- 실습 가이드: `STUDENT_LAB_GUIDE_KO.md`, 환경 준비: `SETUP_KO.md`
- 연습문제 20문항(문제+힌트): `CH24_EXERCISE_SET_STUDENT_KO.md`
- 워크북 2양식: `CH24_WORKBOOK_KO.md`
- 실습 워크스페이스: `ch24_ws/` (Starter, TODO-1~6, 출력 제거
  노트북, 제공 테스트 24케이스·학생 테스트 틀 포함)

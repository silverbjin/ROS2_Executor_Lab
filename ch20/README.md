# CH20 쿼터니언과 SLERP 보간, 그리고 고유값 문제 (학생용)

ROS 2 Jazzy 과정 20강 학생 공개본이다. 강의 180분(36장) + 실습 180분.
손 계산 → 일반화 → 로봇 응용 → NumPy 검산 순서로 학습한다.
성분 순서 규약: 쿼터니언 q=(w,x,y,z) 고정. ROS2·scipy 순서는
(x,y,z,w)이며 변환 지점마다 대응을 명시한다. 합성 q2⊗q1이
R2R1에 대응한다.

- 슬라이드·실습 ZIP·통합 패키지: GitHub Releases `ch20-v1` 자산
- 실습 가이드: `STUDENT_LAB_GUIDE_KO.md`, 환경 준비: `SETUP_KO.md`
- 연습문제 30문항(문제+힌트): `CH20_EXERCISE_SET_STUDENT_KO.md`
- 워크북 2양식: `CH20_WORKBOOK_KO.md`
- 실습 워크스페이스: `ch20_ws/` (Starter, TODO-1~6)

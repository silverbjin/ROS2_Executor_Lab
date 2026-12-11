# ROS 2 Executor Lab — 학생 실습 및 공개 CI
Ch09 V2 (R11 소스 / R12 초심자 가이드) · Ubuntu 24.04 WSL2 / ROS 2 Jazzy / Gazebo Harmonic / TurtleBot3 Waffle Pi. 교육용 시뮬레이션 전용.

## 학생 시작하기
1. [환경 설치·클론·빌드](student/ch09/SETUP_KO.md)
2. [학생용 데모 가이드](student/ch09/STUDENT_DEMO_GUIDE_KO.md)
3. [180분 학생용 실습 가이드](student/ch09/STUDENT_LAB_GUIDE_KO.md)
   - [초심자 터미널·오류 복구](student/ch09/BEGINNER_TERMINAL_KO.md) · [선택 로그 분석](student/ch09/TRACE_ANALYSIS_KO.md)
4. [고정 학생 소스 ZIP R11](student/ch09/Ch09_Executor_Student_V2_R11.zip) 및 [SHA256](student/ch09/SHA256SUMS)

```bash
git clone https://github.com/silverbjin/ROS2_Executor_Lab.git
cd ROS2_Executor_Lab
cd student/ch09
sha256sum -c SHA256SUMS
```
공통 가이드에서 추출과 빌드를 이어간다. R11 Owner 설치 환경에서 기술 검수 범위 한정; 신규 학생 PC, 수동 UI, 전체 강의 리허설 미검수.

## CI 및 공개 범위
기존 CI 브랜치·워크플로 유지. 이번 교육용 공개 범위는 student/ch09의 학생 가이드와 고정 검수 ZIP에 한정한다. 강사용 정답, 강사 전용 자료, 원본 검수 기록/개인 환경 정보 및 인증정보는 공개하지 않는다. 과거 공개 커밋은 변경하지 않는다. 기존 CI는 학생 GUI/안전 인증을 의미하지 않는다.
- Legacy CI: ci/ros2-executor-lab
- Gazebo P05 CI: ci/ch09-gazebo-serving-demo

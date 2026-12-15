# ROS 2 Executor Lab — 학생 실습 및 공개 CI
Ch09 V2 (R11 소스 / R12 초심자 가이드) · Ubuntu 24.04 WSL2 / ROS 2 Jazzy / Gazebo Harmonic / TurtleBot3 Waffle Pi. 교육용 시뮬레이션 전용.

## Ch10 Topic 통신 — P08-R02 / P09-R01
Ubuntu 24.04 WSL2 / ROS 2 Jazzy. Ch10 신규 실습은 로봇·Gazebo와 연결하지 않는 독립 Topic 통신이다. 180분 강의 + 180분 실습.
1. [환경·클론·빌드](student/ch10/SETUP_KO.md)
2. [학생용 데모 가이드 E01~E06](student/ch10/STUDENT_DEMO_GUIDE_KO.md)
3. [180분 학생용 실습 가이드 B00~B06](student/ch10/STUDENT_LAB_GUIDE_KO.md)
4. [CLI 장애 복구 상세 절차](student/ch10/B04_CLI_DEBUG_KO.md) · [결과 제출 양식](student/ch10/RESULT_TEMPLATE_KO.md)
학생은 자신의 작업 사본에서 Python TODO를 작성한다. 제공된 골격의 NOT_READY는 의도적이며 완성 코드는 공개하지 않는다. P09 Owner WSL2의 골격 빌드/실행명/차단 및 발행 계측은 범위 한정 검수; 신규 학생 PC와 전체 리허설은 NOT_RUN. Ch09와 Ch10을 동시에 실행하지 않는다. 공개 범위는 Ch10의 독립 작성 학생 가이드 및 제공 소스에 한정하며 원본 강의안/원본 캡처/Private 솔루션/Owner 원본은 제외한다.

## Ch09 R02 — 독립 ROS 2 Executor 실습 (Gazebo 없이)
- [패키지 및 시작 안내](student/ch09/executor_r02/README.md)
- [학생 데모 — 클론·빌드·실행](student/ch09/executor_r02/STUDENT_DEMO_GUIDE_KO.md)
- [학생 실습 — 단계별 코드 수정·결과 제출](student/ch09/executor_r02/STUDENT_LAB_GUIDE_KO.md)
- [결과 기록 양식](student/ch09/executor_r02/RESULT_TEMPLATE_KO.md)
기존 R11/R12 Gazebo 경로와 별도이며, 180분 실습을 이중으로 의무화하지 않는다.

## 학생 시작하기
- [CH09 R01 훈련생용 실습 가이드 — 180분 수업용 통합 실행·제출 안내](student/ch09/CH09_Student_Practice_Guide_R01_KO.md). 기존 R11 소스 및 R12 문서 재사용. 신규 PC 및 전체 수업 리허설 미검수.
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
기존 CI 브랜치·워크플로 유지. 교육용 공개 범위는 student/ch09의 기존 학생 가이드·검수 ZIP 및 독립 작성 R02 학생 패키지·가이드과 student/ch10의 독립 작성 학생 가이드·TODO·제공 코드에 한정한다. 강사용 정답, 강사 전용 자료, 원본 검수 기록/개인 환경 정보 및 인증정보는 공개하지 않는다. 과거 공개 커밋은 변경하지 않는다. 기존 CI는 학생 GUI/안전 인증을 의미하지 않는다.
- Legacy CI: ci/ros2-executor-lab
- Gazebo P05 CI: ci/ch09-gazebo-serving-demo

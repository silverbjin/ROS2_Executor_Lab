# ROS 2 Executor Lab — 학생 실습 및 공개 CI
Ch09 V2 (R11 소스 / R12 초심자 가이드) · Ubuntu 24.04 WSL2 / ROS 2 Jazzy / Gazebo Harmonic / TurtleBot3 Waffle Pi. 교육용 시뮬레이션 전용.

## 강의록 통합 인덱스 (CH13~CH20)

소스·문서는 이 저장소 main, PPTX·ZIP 바이너리는 GitHub Releases 자산으로 배포한다.
GitHub 자동 생성 Source code (zip)/(tar.gz)는 배포 파일이 아니다.

### ROS 2 Jazzy 모듈 (CH13~CH16, v3)

| 챕터 | 주제 | 학생 배포 | 실습 코드 | CI 검수 증거 |
|---|---|---|---|---|
| CH13 | QoS 정책과 DDS 미들웨어 + 선택 심화 "실무 QoS·DDS"(자율학습형) | [ch13-v3](https://github.com/silverbjin/ROS2_Executor_Lab/releases/tag/ch13-v3) | Python + C++ 본편·심화 (`ch13/`·`ch13_adv/`·`ch13_cpp/`·`ch13_adv_cpp/`) | 본편 #10 PASS, 심화 #29 PASS 22+HOLD 1 → #61 해소, C++판 #87 ALL PASS |
| CH14 | TF2 좌표 변환 + 선택 심화 "실무 TF2"(강의 90분+실습 120분) | [ch14-v3](https://github.com/silverbjin/ROS2_Executor_Lab/releases/tag/ch14-v3) | Python + C++ 본편·심화 (`ch14/`·`ch14_adv/`·`ch14_cpp/`·`ch14_adv_cpp/`) | 심화 #21 전 항목 PASS, C++판 #70 전 항목 PASS |
| CH15 | Lifecycle·Composition과 빌드·실행 + 선택 심화(자율학습형) | [ch15-v3](https://github.com/silverbjin/ROS2_Executor_Lab/releases/tag/ch15-v3) | Python + C++ 본편·심화 (`ch15/`·`ch15_adv/`·`ch15_cpp/`·`ch15_adv_cpp/`) | 심화 #36 PASS+HOLD 1, deb #56 PASS, C++판 #74 전 항목 PASS+HOLD 1 |
| CH16 | 디버깅·시각화·테스트(RViz2·rqt·rosbag, pytest·gtest) + 선택 심화(자율학습형) | [ch16-v3](https://github.com/silverbjin/ROS2_Executor_Lab/releases/tag/ch16-v3) | Python + C++ 본편·심화 (`ch16/`·`ch16_adv/`·`ch16_cpp/`·`ch16_adv_cpp/`) | 본편 #43 PASS+HOLD 1, 심화 #50 16 PASS, C++판 #69 19 PASS |

CH13~CH16 모든 챕터는 초급·중급·고급(선택 심화) 실습 패키지를 갖추며, 고급 심화는 실무 적용 사례 중심으로 설계한다.
심화 통과 기준: 총점 70점 이상, 회귀 검증 항목이 배점 절반 미만이면 총점과 무관하게 재수행, 본편 무가산.

### 선형대수·3D 좌표 변환 모듈 통합판 (CH17~CH20, v2)

원본 CH17~CH24 여덟 챕터를 네 챕터로 통합했다. 챕터당 전체 360분(강의 150분 + 실습 210분, 슬라이드 40장), 손 계산 → 구현 → 경계 → 판정·재현 순서, 난이도별 연습문제 30문항(문제+힌트) + 자율학습 부록, 워크북 2양식. 실습은 Starter(TODO 스텁)·출력 제거 노트북·워크스페이스를 병행한다(CH18~CH20은 pytest 제공 테스트 포함).

| 챕터 | 주제 (통합 원본) | 학생 배포 | 실습 코드 | CI 검수 증거 |
|---|---|---|---|---|
| CH17 | 벡터·행렬 연산과 내적·외적 (CH17+CH21) | [ch17-v2](https://github.com/silverbjin/ROS2_Executor_Lab/releases/tag/ch17-v2) | Python/NumPy (`ch17/`, `ch17_ws`·노트북) | CI #106 전 항목 PASS |
| CH18 | 회전 행렬과 오일러 각 (CH18+CH22, ZYX 규약) | [ch18-v2](https://github.com/silverbjin/ROS2_Executor_Lab/releases/tag/ch18-v2) | Python/NumPy (`ch18/`, `ch18_ws`·노트북·pytest) | CI #108 전 항목 PASS |
| CH19 | 동차 좌표 변환 4×4(SE(3))와 좌표 체인 (CH19+CH23+CH24 앞부분) | [ch19-v2](https://github.com/silverbjin/ROS2_Executor_Lab/releases/tag/ch19-v2) | Python/NumPy (`ch19/`, `ch19_ws`·노트북·pytest) | CI #110 전 항목 PASS |
| CH20 | 쿼터니언과 SLERP 보간, 그리고 고유값 문제 (CH20+CH24 뒷부분) | [ch20-v2](https://github.com/silverbjin/ROS2_Executor_Lab/releases/tag/ch20-v2) | Python/NumPy (`ch20/`, `ch20_ws`·노트북·pytest) | CI #112 전 항목 PASS |

CH21~CH24는 통합 안내로 대체됐다: [CH21](ch21/README.md)→CH17 통합판, [CH22](ch22/README.md)→CH18 통합판, [CH23](ch23/README.md)→CH19 통합판, [CH24](ch24/README.md)→앞부분 CH19 통합판·뒷부분 CH20 통합판.

이전 릴리스(ch13-v1·v2, ch14-v1·v2, ch15-v1·v2, ch16-v1·v2, ch17-v1~ch24-v1)는 이력으로 유지된다.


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

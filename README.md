# ROS2 Executor Lab

ROS 2 Jazzy / Ubuntu 24.04 기반 Executor, spin, Callback Group 교육용 가상 STOP 데모. 실제 모터나 AI 추론 모델을 제어하지 않습니다.

**R02 범위 한정 사용자 인수 승인 (2026-12-09).** 검증된 런타임 SHA: `871f2cc1782e0f748bbe5f51acd6afb484281a35`.

## 실행

WSL2 / WSLg에서 ROS 2 Jazzy 및 Python Tkinter가 설치되어 있어야 합니다. 다른 실험과 ROS Domain을 분리하고 동일한 Domain 설정을 두 터미널에 적용합니다. 신규 학생 PC 설치는 아직 미검수입니다.

```bash
git clone https://github.com/silverbjin/ROS2_Executor_Lab.git
cd ROS2_Executor_Lab
git checkout --detach 871f2cc1782e0f748bbe5f51acd6afb484281a35
sha256sum -c CI_SOURCE_SHA256SUMS
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=93
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
python3 demo/executor_visual_demo.py ui
```

터미널 2에서 동일 디렉터리 및 환경 설정 후 실행:

```bash
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=93
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
python3 demo/executor_visual_demo.py worker --mode single
```

GUI에서 RUN SCENARIO. Worker를 Ctrl+C로 종료한 뒤 `--mode default`, `--mode split`으로 순차 비교합니다. 동일 Domain/Topic에 Worker를 동시에 기동하지 않습니다.

CI: `bash tools/verify_ci.sh` (ROS Jazzy, Tkinter, Xvfb). 학생 실습용 반복 실행 및 분석 도구는 `tools/run_matrix.py --help`, `tools/analyze_results.py --help` 참조.

## 검수 및 인수

- [CI R02 PASS](https://github.com/silverbjin/ROS2_Executor_Lab/actions/runs/48262917393)
- [CI 검수 및 개발 지침](docs/CI_R02_DEVELOPMENT_POLICY_AND_RECEIPT_KO.md)
- [Owner WSLg 기술 검수](docs/OWNER_R02_ACCEPTANCE_RECEIPT_KO.md)
- [최종 사용자 승인 Receipt](docs/USER_R02_FINAL_ACCEPTANCE_RECEIPT_KO.md)
- [Owner 원본 증거 ZIP](evidence/owner-r02-evidence.zip)

R01 실패, CI 지연 목표 일부 초과, 실제 사용자 수동 조작/투사, 7시간 리허설, 신규 학생 PC 설치 및 전체 실습, 원본 Notion 대조 미검수를 보존합니다. 자동화 검수는 실제 로봇 안전 인증이 아닙니다. 강사용 PPTX, 지도서 및 교육 자료 패키지는 사용자에게 별도 제공되며 공개 저장소에는 게시하지 않습니다.

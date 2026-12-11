# 초심자 보조 자료 — Ubuntu 터미널과 실습 복구
이 문서는 필수 실습 180분에 추가 시간을 강제하지 않는 참고 자료입니다. ROS/Gazebo 설치 절차는 [SETUP_KO.md](SETUP_KO.md)를 따릅니다.

## Windows와 Ubuntu의 차이
Windows PowerShell 프롬프트에서 `wsl -d Ubuntu-24.04`를 입력하거나 Windows Terminal에서 Ubuntu를 선택합니다. Bash에서 `pwd`를 입력하면 /home/... 같은 경로가 나옵니다. Windows 경로 C:\와 혼동하지 않습니다. Ubuntu 홈 폴더에서 실습합니다.

## 자주 사용하는 명령
| 명령 | 의미 | 예시 |
|---|---|---|
| pwd | 현재 폴더 | pwd |
| ls | 파일 목록 | ls "$CH09" |
| cd | 폴더 이동 | cd "$CH09" |
| cat | 텍스트 출력 | cat "$RUNROOT/lab01/receipt.json" |
| head | 앞부분 출력 | head -n 5 파일명 |
| grep | 문자열 찾기 | grep -n control 파일명 |
| nano | 편집 | nano "$RUNROOT/RESULT_REPORT.md" |
| Ctrl+C | 현재 전경 프로그램 중단 | ros2 topic hz 종료 |
| echo $? | 직전 명령의 종료 상태 | 0 성공, 그 외 확인 필요 |

따옴표는 경로에 공백이 있어도 하나의 인자로 처리합니다. 파일명 대소문자를 구분합니다. `>`는 파일을 덮어쓰므로 원본 로그에 사용하지 않습니다. `| tee`는 출력 복사; pipefail을 켜면 앞 명령 실패도 확인할 수 있습니다.

## 새 터미널에서 이어가기
LAB00에서 출력한 실제 경로를 기록합니다. 새 터미널에 들어가면 아래 예시의 두 값을 자신의 출력으로 바꿉니다. 예시는 실행하지 않고 값만 바꿔 사용합니다.
```bash
source /opt/ros/jazzy/setup.bash
export CH09="/home/사용자/ch09-student-r11-실제문자"
export RUNROOT="/home/사용자/ch09-results-실제문자"
set -o pipefail
test -f "$CH09/SOURCE_MANIFEST.json"
test -d "$RUNROOT"
printf '%s\n' "$CH09" "$RUNROOT"
```
test 실패 시 실제 경로를 확인합니다. 새 터미널마다 mktemp를 다시 실행하지 않습니다. 수동 ROS 통신 A~D 세션은 별도로 동일 ROS_DOMAIN_ID와 LOCALHOST 설정을 합니다.

## 오류 진단표
| 증상 | 확인 | 조치 |
|---|---|---|
| command not found: ros2 | echo "$ROS_DISTRO" | source ROS setup; 미설치면 강사에게 보고 |
| No such file or directory | pwd, ls, echo "$CH09" | 작업 폴더/환경변수 복원 |
| ZIP hash FAIL | sha256sum -c SHA256SUMS | 원본을 다시 받아 검증, 무시 금지 |
| AMENT_TRACE_SETUP_FILES unbound | shell nounset 상태 | set +u 후 source ROS setup |
| DISPLAY 비어 있음 | echo "$DISPLAY" | WSLg/Ubuntu 세션 확인, 임의 GPU 설정 변경 금지 |
| pkg-config 실패 | pkg-config --exists gz-transport13 gz-msgs10; echo $? | ROS 라이브러리 설치/환경 확인 |
| topic이 안 보임 | ros2 node list, domain 설정 | 프로그램 실행 및 동일 discovery 환경 확인 |
| 결과 폴더 이미 존재 | ls "$RUNROOT" | 기존 결과 사용 또는 새 이름, 삭제·덮어쓰기 금지 |
| NotImplementedError | TODO 구현 여부 | LAB03/04 함수 확인 |
| SyntaxError/IndentationError | 오류 줄 번호 | nano로 수정, py_compile 재시도 |
| D03 장애물 도달 실패 | receipt, scan/control/odom 로그 | LP2 조건 확인, 강사 보고, guard 변경 금지 |
| Gazebo가 멈춤/잔류 | ps -eo pid,comm,args | 본인 실행 확인 및 강사 보고, 전체 kill 금지 |

로그를 보존하는 것이 중요합니다. 실패한 실습은 FAIL, 시도하지 않은 실습은 NOT_RUN입니다. 기존 참조 결과로 개념 학습은 가능하지만 내 실측 결과처럼 작성하지 않습니다. 학생 PC의 초기 설치 및 모든 환경 조합은 미검수입니다.

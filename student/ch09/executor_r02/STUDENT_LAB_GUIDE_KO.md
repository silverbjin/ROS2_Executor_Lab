# CH09 R02 초심자용 실습 워크북
2시간 E01~E32 강의의 최소 코드 연결 실습. 180분 선택 운영안(기존 R12 180분에 추가로 의무화하지 않음): 준비 25, Graph/Timer 20, Blocking/Worker/Group 55, Race/Future 35, TODO 25, 결과/퀴즈 20분. 최초 ROS 설치는 사전 과제. 기존 R12 Gazebo 통합은 별도 또는 선택 실습으로 운영한다.

## LAB00 (25분) 클론부터 실행 준비
[데모 가이드 1절](STUDENT_DEMO_GUIDE_KO.md)과 동일한 아래 명령을 한 줄씩 실행한다.

```bash
source /opt/ros/jazzy/setup.bash
sudo apt update
sudo apt install -y python3-colcon-common-extensions ros-jazzy-example-interfaces ros-jazzy-std-msgs
mkdir -p ~/ch09_r02_ws/src
cd ~/ch09_r02_ws/src
git clone --branch main https://github.com/silverbjin/ROS2_Executor_Lab.git
git -C ROS2_Executor_Lab rev-parse HEAD
cd ~/ch09_r02_ws
colcon build --base-paths src/ROS2_Executor_Lab/student/ch09/executor_r02/ch09_executor_lab --packages-select ch09_executor_lab --symlink-install
source install/setup.bash
ros2 pkg executables ch09_executor_lab
```
`source`는 현재 셸에서 ROS 실행 환경을 활성화하고, `colcon build`는 지정한 Python ROS 패키지를 설치 공간에 구성한다. 다른 터미널에서도 underlay와 overlay를 source한다. `export ROS_DOMAIN_ID=73`은 예시이며 강사 배정값을 사용한다. `ros2 pkg executables`에 다섯 실행명이 없으면 이후 실습을 중단하고 빌드 로그를 확인한다.

 `git rev-parse HEAD`, `ros2 pkg executables ch09_executor_lab` 출력 저장. `cd ~/ch09_r02_ws/src/ROS2_Executor_Lab/student/ch09/executor_r02/ch09_executor_lab; python3 -m unittest discover -s test -v`로 순수 Python 계측 검증. 설치된 Jazzy가 없다면 공식 설치 문서(https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html) 참조. 오류 발생 시 실패 로그와 환경을 기록한다.

## LAB01 (20분) 통신과 실행
데모 2절의 A/B/C를 실행한다. echo 출력 3줄, hz 값, 노드 목록을 저장한다. talker 종료 전후 listener가 어떻게 변하는지 기록한다. E04~06의 create_subscription과 create_timer를 observer.py에서 찾는다. 토픽 도착과 함수 실행이 다른 이유를 한 문장으로 쓴다.

## LAB02 (55분) 실행 지연 실무 진단
데모 3절을 수행한다. 실행 전에 각 모드의 제어 지연과 중첩을 예측한다. observer.py의 listener_callback에서 sleep, control_callback에서 perf_counter_ns 이벤트, main에서 executor 선택을 찾는다.
1. single vs short: 부하 제거와 기능 보존의 차이를 설명한다.
2. default vs split: 스레드 수가 동일한데 결과가 다른 이유를 설명한다.
3. reentrant: sensor_overlap_pairs가 0이면 발행/작업 시간과 스레드 가용성을 확인한다. 가능성이지 보장 아님.
4. worker: request/result, 독립 Timer, stale 이벤트, coalesced를 확인한다. 실제 추론 성능은 측정하지 않는다.
5. JSONL 한 쌍의 t_ns 차이를 1e6으로 나눠 ms를 계산한다. 결과표: mode / sensor_completed / control_count / max_control_gap_ms / sensor_windows_with_control / sensor_overlap_pairs / coalesced / 해석.
기존 D05 91.21→23.99ms와 D06/07 546.90/58.04/535.20/73.02/67.78ms는 R12 참조값이지 내 결과가 아니다. 발행 후 간격과 시작 간격을 직접 동일시하지 않는다.

## LAB03 (35분) 상태와 서비스
데모 4~5절 실행. Race의 두 read가 같은 값을 읽는 조건을 그린다. Lock이 읽기·계산·쓰기를 모두 감싸야 하는 이유를 기록한다. Service의 3조건 클라이언트 로그를 저장하고 callback_return과 future_done 순서를 비교한다. 무한 대기를 만들지 않는다. `spin_once(timeout_sec=.05)`가 50ms callback 실행 제한이 아닌 이유를 쓴다.

## LAB04 (25분) 학생 코드 수정
```bash
cd ~/ch09_r02_ws/src/ROS2_Executor_Lab
git switch -c student/ch09-r02-work
nano student/ch09/executor_r02/ch09_executor_lab/ch09_executor_lab/student_task.py
```
groups(node)가 센서 자체와 제어 자체의 중첩을 제한하면서 두 종류 간 동시 실행은 허용하도록 작성한다. 각 객체를 반환하는 순서를 확인한다. 예제의 설명과 공식 Callback Group 문서를 참고하되 자신의 구현을 작성한다. Ctrl+O, Enter, Ctrl+X. 
```bash
git diff -- student/ch09/executor_r02/ch09_executor_lab/ch09_executor_lab/student_task.py
cd ~/ch09_r02_ws
colcon build --base-paths src/ROS2_Executor_Lab/student/ch09/executor_r02/ch09_executor_lab --packages-select ch09_executor_lab --symlink-install
source install/setup.bash
```
A에서 talker --period 0.05, B에서 observer --mode student --out ~/ch09-r02-results/student.jsonl 실행(데모의 환경 설정 유지). TODO 상태의 NotImplementedError는 의도적이다. 정상 실행 후 split과 증거 비교. 실측 기준은 반드시 동일 발행/부하/제어 설정 사용. 제어 중첩이 관찰되지 않으면 재측정하고 실패 이유를 기록한다. 추가 심화: worker의 TTL을 다른 값으로 변경할 때 trade-off를 설명한다.

## LAB05 (20분) 제출과 복습
제출: git SHA와 diff, 빌드/테스트 로그, Graph/echo/hz, 7조건 summary 및 JSONL, race/lock 출력, 세 서비스 출력, student 결과, 원문 E31 5문항(10점). 각 결과는 PASS/FAIL/NOT_RUN으로 구분. 화면 캡처만으로 수치 결과를 대체하지 않는다. 
채점 예시: 실행 증거 30, 코드 변경 25, 계측 해석 25, 자기 설명 20. 강사에게 배정받은 제출 경로로 제출한다. 실제 로봇 및 Gazebo 연계는 [기존 R12](../STUDENT_LAB_GUIDE_KO.md)의 LAB05를 따른다. 전체 워크북 리허설은 아직 NOT_RUN.

제출 전 [결과 기록 양식](RESULT_TEMPLATE_KO.md)을 복사해 작성한다. JSONL은 직접 생성한 결과 파일을 보존한다. 재실행 전에 별도 결과 디렉터리를 사용하면 이전 관찰을 덮어쓰지 않는다.

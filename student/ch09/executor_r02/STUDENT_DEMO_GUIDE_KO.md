# CH09 R02 학생용 데모 가이드 (Jazzy)
기초 Publisher/Subscriber를 단계적으로 확장한다. 모든 명령은 Ubuntu 24.04 Bash에서 실행한다. 실제 로봇 명령을 발행하지 않는다. 새 패키지의 결과는 예상이며 기존 R12 실측값과 비교할 때 측정 경계를 구별한다.

## 1. 취득 및 빌드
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
예상: talker, observer, race, server, client가 표시된다. 새 터미널마다 다음을 입력한다. 교실에서는 강사가 배정한 서로 다른 Domain ID 사용(예시 73, 공용 환경에서 충돌하지 않는 값으로 변경). 
```bash
source /opt/ros/jazzy/setup.bash
source ~/ch09_r02_ws/install/setup.bash
export ROS_DOMAIN_ID=73
```

## 2. E04~06: 통신과 Timer
터미널 A: `ros2 run ch09_executor_lab talker --period 0.5`
터미널 B: `ros2 topic echo /ch09_r02/topic`
터미널 C: `ros2 node list; ros2 topic list; ros2 topic hz /ch09_r02/topic`
예상: Hello World 숫자 증가, 약 2Hz. A 종료 후 B는 계속 대기한다. Ctrl+C로 각각 종료. 기존 R12의 /chatter와 다른 교육용 토픽이다. rqt_graph는 선택: `rqt_graph` (설치된 경우).
A를 `ros2 run ch09_executor_lab talker --period 0.05`로 재시작, B에서 `ros2 run ch09_executor_lab observer --mode timer --out ~/ch09-r02-results/timer.jsonl`. 기본 5초, 20ms 목표. summary의 control_count, sensor_completed 확인. Timer가 별도 스레드를 생성하지 않는 이유를 설명한다.

## 3. E08~21: 제어 지연 비교
A를 종료한 뒤 단일 터미널에서 아래 실행:
```bash
bash ~/ch09_r02_ws/src/ROS2_Executor_Lab/student/ch09/executor_r02/run_matrix.sh ~/ch09-r02-results
```
7조건 timer/single/short/worker/default/split/reentrant. 50ms 센서 발행, 80ms sleep, 20ms 제어 목표. 각 조건에서 JSONL(시각 ns, 이벤트, id, 스레드)과 summary JSON 확인. 
```bash
cat ~/ch09-r02-results/{single,default,split,reentrant,worker}.summary.json
```
예상: single/default 긴 간격, short/worker/split 개선 가능, reentrant 자기 중첩 가능. 절대값 보장 없음. sensor_windows_with_control은 sensor_start/end 구간 내 control_start가 하나라도 있는 구간 수, sensor_overlap_pairs는 양의 길이로 겹친 쌍. max_control_gap_ms는 연속 시작 간격(기존 D06/07의 publish-after와 다름). Worker의 sensor 구간은 요청 전달이며 worker_start/end는 별도 이벤트다. worker_coalesced는 덮어쓴 미처리 요청 수. stale은 최신 결과 없음/수신 시각 기준 350ms 초과.
예상과 다르면 성공으로 기록하지 말고 원인을 분석한다.

## 4. E22~25: Race/Lock
```bash
ros2 run ch09_executor_lab race --mode race
ros2 run ch09_executor_lab race --mode lock
```
예상 state [1,10] / [2,20]. 두 Python 스레드 Barrier로 읽기 순서를 통제하는 모델이며 ROS 콜백 실행 자체의 측정이 아니다.

## 5. E26~29: 서비스
A: `ros2 run ch09_executor_lab server`
B: 아래를 차례로 실행한다.
```bash
ros2 run ch09_executor_lab client --mode external
ros2 run ch09_executor_lab client --mode blocking
ros2 run ch09_executor_lab client --mode async
```
예상: 2+3=5. external은 외부 executor에서 Future 대기, blocking은 동일 기본 그룹의 timer가 0.6초 대기하여 blocking_wait_end False → callback_return → future_done, async는 request_sent → callback_return → future_done. 서버 별도 프로세스. 서버 출력과 클라이언트 출력의 절대 순서는 단일 시계 증거가 아니다. A Ctrl+C 종료.

## 6. 문제 해결
패키지를 못 찾으면 source와 빌드 로그, 토픽이 안 오면 Domain ID와 A의 실행 여부를 확인한다. NO_EVIDENCE는 실패이며 임의 수치를 작성하지 않는다. Gazebo 원본 실습은 [R12 가이드](../STUDENT_LAB_GUIDE_KO.md)에서 이어 진행한다.

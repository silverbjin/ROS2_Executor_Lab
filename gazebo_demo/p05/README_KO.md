# P05 실습 실행 가이드 (개발 중)
> Gazebo 시뮬레이션 전용. 실제 로봇, 실제 비상정지, 인증 안전 제어 용도로 사용할 수 없다.
## 조건
- 기존 ROS 2 Jazzy / Gazebo Harmonic / TurtleBot3 Waffle Pi / ros_gz_bridge / ros_gz_image 설치 환경 재사용.
- ROS Domain 89, localhost, 시험마다 독립 GZ partition; 다른 Gazebo/ROS 실험과 동시 실행 금지.
- P05 런타임 PIN: 7094697a7dee601a9b8771c4ca1d8ca625887b9e. GUI 프로세스는 실행하나 학생 육안 확인/촬영은 별도 검수.
## 실행
```bash
git clone https://github.com/silverbjin/ROS2_Executor_Lab.git
cd ROS2_Executor_Lab
git checkout --detach 7094697a7dee601a9b8771c4ca1d8ca625887b9e
cd gazebo_demo/p05
python3 -m unittest -v test_contract
bash run_matrix.sh "$HOME/ch09-p05-demo-$(date +%Y%m%d-%H%M%S)" single default split
```
## 비교 관찰
1. 출발점: (0,0); 속도 명령 0.20m/s. 전방 LiDAR 1.10m 이하에서 2초 인지 작업(sleep 모사)을 요청.
2. 1.02m 이하에서 독립 관측 노드가 STOP 메시지를 전송한다. Controller의 STOP callback은 latch를 유지하며 TwistStamped 0 발행.
3. Single / Multi(4) 동일 기본 그룹 / Multi(4) 별도 그룹 비교. 실제 작업 시작/끝, STOP 요청/처리/0 발행, odom 속도 안정화 및 추가 이동량 확인.
4. ROS의 20ms 제어 타이머와 실제 시작 간격은 동일하지 않다. P04는 80ms 인지/20ms 제어의 짧은 부하, P05는 시각적 동기 부여를 위한 2초 모사. 서로 다른 실험을 혼용하지 않는다.
5. STOP→zero는 명령 발행 지연이며 물리 정지 완료 시간과 다르다. 추가 이동량은 Gazebo odometry 샘플 기준 추정. 시작/STOP 감지 거리 및 RTF도 비교한다.
## 증거
각 trial의 trace/events.jsonl, summary.json, console, server/GUI/bridge log, demo rc, exit codes; 매트릭스 source hash와 unit.log. 기존 종료 RED를 숨기지 않는다. Gazebo server 139가 발생해도 기능 측정 결과와 별도로 보고한다.
## 범위
D00 대표 사례이며 P05 반복 검증/종료 및 GUI 육안 검수 전 최종 강의 배포 금지. 전체 D01–D10, 실제 카메라 영상 연산, 기존 Humble 환경, 학생 PC는 별도 검수.

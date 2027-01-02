# LV2-D01 응답과 안정성 실습

수치 코어로 응답·지표·극점을 예측하고, ROS 2 플랜트·제어기 노드로
실행한 뒤 CSV 로그로 검증한다. D01에서는 OpenCR·Dynamixel 토크를
인가하지 않는다.

## 구성

- `core/`: 결정적 수치 계산과 그래프·CSV 분석
- `ros2_ws/src/lv2_d01_response_ros/`: ROS 2 노드 5종과 launch
- `tests/`: 수치 코어 테스트
- `data/fallback_response.csv`: ROS 2 실행이 막힐 때 쓰는 제공 로그
- `notebooks/response_exploration.ipynb`: 선택 탐색 노트북

## 수치 코어 실행

```bash
python3 -m pip install -r requirements.txt
python3 -m pytest -q
python3 -m core.visualize --output-dir output
```

## ROS 2 실행

학생·팀마다 서로 다른 `ROS_DOMAIN_ID`를 사용한다.

```bash
export ROS_DOMAIN_ID=42
cd ros2_ws
colcon build --symlink-install
source install/setup.bash
ros2 launch lv2_d01_response_ros d01_response.launch.py
```

다른 터미널에서 신호를 확인한다.

```bash
export ROS_DOMAIN_ID=42
ros2 topic list
ros2 topic echo /d01/output
ros2 bag record /d01/reference /d01/control /d01/output /d01/error /d01/disturbance
```

기본 샘플 주기는 100Hz다. 출력 제한과 발진 자동 정지가 켜져 있으며,
실제 모터 명령 토픽은 만들지 않는다.

## 제출

구현 코드, 테스트 로그, 응답·극점·게인 스윕 그래프, ROS 2 CSV 또는
제공 CSV 분석 결과, `report.md`를 제출한다.

# CH14 선택 심화 실습 워크스페이스 (C++판)

ROS 2 Jazzy / Ubuntu 24.04, C++17 / rclcpp. Python판 `ch14_adv_ws`와
패키지·노드·출력 계약이 동일하며, Python 코드와 비교하며 C++ 문법을
학습하도록 주석을 달았다. 각 파일 상단에 Python 원본 경로가 있다.
launch 파일은 ROS 2 표준대로 Python launch를 그대로 쓴다
(노드 본체만 C++로 교체).

```bash
bash tools/check.sh
source tools/env.sh
ros2 run ch14_adv_robot standard_check
ros2 launch ch14_adv_robot robot.launch.py pan_deg:=30.0
```

## TODO 힌트와 AI튜터

학생 과제 TODO-A1~A10은 각 패키지 `src/student_exercise.cpp`에 있다. 각 TODO 옆 주석에 기본 힌트(방향만)와 관련 심화 슬라이드(ADV-Sxx) 위치를 적어 두었다. 막히면 워크스페이스 루트의 `AI튜터_활용안내.md`를 AI 챗봇에 붙여넣고 힌트 2회를 거쳐 학습하라.

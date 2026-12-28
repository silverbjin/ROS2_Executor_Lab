# ch15_cpp_ws — CH15 실습 워크스페이스 (C++판)

Python판 `ch15_ws`의 C++ 대응판이다. 노드·토픽·파라미터·launch·출력
계약(READY/RECEIVED/STATE)은 Python판과 동일하며, 각 소스 파일 상단에
Python 원본 경로와 대응 관계를 적었다. C++ 문법 요소가 처음 등장하는
곳마다 Python과 비교하는 한국어 주석을 달았다.

패키지: ch15_interfaces(인터페이스, 동일), ch15_basic_cpp
(talker/listener/lifecycle_talker, rules 라이브러리+gtest),
ch15_components(C++ 컴포넌트, 주석 보강).

```bash
bash tools/check.sh          # rules gtest
bash tools/build.sh          # colcon 빌드
source install/setup.bash
ros2 launch ch15_basic_cpp demo.launch.py
ros2 launch ch15_basic_cpp multi.launch.py
ros2 run ch15_basic_cpp lifecycle_talker
```

launch 파일은 C++판에서도 Python으로 쓴다(launch 시스템 자체가
Python 기반). 달라지는 것은 package 이름뿐이다.

과제 TODO는 `src/ch15_basic_cpp/launch/exercise.launch.py`에 있으며,
기본 힌트와 관련 슬라이드 위치(S-15~S-17)를 주석으로 적어 두었다.
AI 튜터 활용법은 워크스페이스 루트의 `AI튜터_활용안내.md`를 참조하라.

# CH11 환경 준비·클론·빌드 가이드 R02 — 학생용 공개본
Ubuntu 24.04 WSL2 / ROS 2 Jazzy / B00 20분 / S01–S03, S13, S30. 이번 장은 ROS 통신만 다루며 GPU, Gazebo, 실제 로봇은 필요하지 않습니다. 최초 OS/ROS 설치와 휴식은 180분 밖의 사전 준비입니다. 신규 PC 및 학생 수동 실습은 실제 검수하지 않았습니다.

## 먼저 읽기: 오늘 만드는 작업 환경
**개념 이해(수업 전 읽기)**: Windows는 호스트, WSL2 Ubuntu는 Linux 실행 환경, ROS 2 Jazzy는 그 안의 통신 프레임워크입니다. ROS 패키지는 실행 가능한 프로그램과 의존성 정보를 묶은 단위입니다. Workspace는 내가 수정하고 빌드하는 디렉터리입니다.
~~~text
Windows ─ WSL2 Ubuntu 24.04
          /opt/ros/jazzy        (공통 Underlay, 수정 금지)
                 ↑ 참조
          CH11/ws/src           (내 Python 소스)
                 ↓ colcon build
          CH11/ws/install       (내 Overlay, 실행 등록)
                 ↓ source
          A/B/C/D 터미널에서 ros2 run
          RUNROOT               (빌드/실행/관측 로그, 소스와 분리)
~~~
**핵심 수행(20분)**: 승인된 Starter 확인 → 공통 환경 → preflight → 빌드 → 원본 NOT_READY gate → 빈 Graph. **실무 응용**: 환경 충돌과 잘못된 Overlay를 진단. 처음 보는 명령의 뜻은 아래 참고표를 사전에 읽고 실습 중에는 순서대로 실행합니다. 
| 터미널 | 하는 일 | 화면에 어떤 일이 생기는가 |
|---|---|---|
| A | 서버·설정 노드 | 실행 중 프롬프트가 돌아오지 않는 것이 정상 |
| B | Client·Goal | 요청 후 결과 출력, 종료 |
| C | CLI·Observer | 조회 또는 지속 관측, 지속 관측은 별도 종료 필요 |
| D | 편집·빌드·Graph·취소 | 명령 완료 후 다음 작업, C++ 취소 시만 전송 |
각 창의 제목에 A/B/C/D를 붙이거나 메모합니다. 새 창은 이전 창의 export/source를 자동으로 이어받는다고 가정하지 않습니다.
### Bash 기본 조작 (사전 참고, 새 실습 없음)
| 문법 | 의미 | 흔한 실수 |
|---|---|---|
| cd, pwd, ls | 이동, 현재 경로, 목록 | 다른 폴더에서 빌드 |
| "$CH11/ws" | 변수 값과 경로를 하나의 인자로 사용 | 따옴표를 삭제해 공백 경로 분리 |
| read -r -p | 질문을 표시하고 입력받음 | 명령 자체를 입력값으로 붙여넣음 |
| export | 현재 셸과 자식 프로세스에 환경 전달 | 다른 창에도 자동 적용된다고 생각 |
| source | 현재 셸에 환경 설정 로드 | 다른 셸에서 source |
| colcon build --symlink-install | 패키지 빌드 및 지원되는 설치 자산 링크 | build 성공=기능 성공으로 오해 |
| timeout | 외부 프로세스 시간 제한 | rc124/137을 통과로 판정 |
| 2>&1, tee | stderr를 stdout에 합치고 화면과 파일에 기록 | 기록 파일이 원본 로그와 동일하다고 가정 |
| $?, $PIPESTATUS | 직전 명령, 직전 Bash 파이프라인의 상태 배열 | 다른 명령을 먼저 실행해 값 변경 |
| diff -u | 변경 비교(rc1은 차이 있음) | rc1을 무조건 실패로 판정 |
| sha256sum -c | 파일 내용 해시 대조 | 해시를 경로로 입력 |
| Ctrl+C | 현재 앞에서 실행 중인 작업에 중단 신호 | 다른 터미널을 종료 |
nano에서는 방향키로 위치 이동, Ctrl+O → Enter로 저장, Ctrl+X로 종료합니다. 저장 여부를 물으면 파일명을 확인합니다. 예제의 프롬프트 기호나 출력 예시를 명령으로 입력하지 않습니다.
**공통 읽기 규칙**: 각 코드 블록의 직전 위치·조건을 확인하고 한 명령씩 실행합니다. 예상 rc와 다르면 다음 줄을 붙여넣지 않습니다. 여러 줄 블록은 rc 검사를 자동으로 수행하는 스크립트가 아닙니다. 출력 예시는 교육용이며 실제 출력 경로·순서는 달라질 수 있습니다.

## 0. 자료 접근 조건 (필독)
Ch11 Starter는 공개 ROS2_Executor_Lab의 고정 커밋 09712ab585eefd25ee7bbbcff20abeae876fbe98 에서 취득합니다. 강사용 저장소 접근권한이나 강사용 Solution은 필요하지 않습니다. 이 고정 커밋의 student/ch11/에는 Starter 패키지 9개, 도구 2개, LICENSE.md 및 SHA256SUMS가 있습니다. 원본 Git 클론은 보존하고 student/ch11/ws 및 tools만 별도 작업 Workspace에 복사합니다. 실제 학생 PC 및 수동 실습은 NOT_RUN이며 사전 환경 검사를 반드시 수행합니다. 자체 코드 BSD-3-Clause / 자체 가이드·강의록 CC BY 4.0의 적용 범위는 LICENSE.md 참조.

## 1. Windows/Ubuntu 확인 (사전 준비)
Windows PowerShell:
~~~powershell
wsl --status
wsl --list --verbose
~~~
Ubuntu 24.04 배포판 VERSION 2 확인. 미설치이면 https://learn.microsoft.com/windows/wsl/install 공식 안내로 사전 설치. 기존 배포판 삭제/재등록 금지.
이후 명령은 Ubuntu Bash의 새 창에서 수행합니다. 다음 출력에서 VERSION_ID=24.04, kernel microsoft, git/python3/colcon 설치를 확인합니다.
~~~bash
cat /etc/os-release
uname -r
command -v git
command -v python3
command -v colcon
test -r /opt/ros/jazzy/setup.bash; echo $?
~~~
마지막 rc0이어야 합니다. ROS 미설치 시 https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html 공식 설치 절차를 수업 전에 확인합니다. 이미 다른 ROS overlay를 source한 셸은 닫고 깨끗한 Bash를 사용합니다. 시스템 패키지 설치/변경은 강사 승인 후 별도로 수행하며 이 가이드가 자동 설치하지 않습니다.

## 2. 터미널 D: 공개 클론과 Starter 취득 (5분)
**실행 조건:** Ubuntu Bash, git 및 sha256sum 사용 가능, 인터넷에서 공개 GitHub 저장소 접근 가능. 새 독립 디렉터리를 사용합니다. 아래는 조건을 순서대로 검증하는 하나의 Bash 블록입니다. 실패 시 STOP 메시지와 함께 중단하며 다음 절로 넘어가지 않습니다. 기존 작업을 삭제하지 않습니다.
~~~bash
SOURCE_SHA=09712ab585eefd25ee7bbbcff20abeae876fbe98
MANIFEST_SHA=bd61c6d5d12169c59db15083304030268c9846ac019d18c3a8517cbc4da99e92
if BASE=$(mktemp -d "$HOME/ch11-lab-base-XXXXXX") &&
   git clone --branch main https://github.com/silverbjin/ROS2_Executor_Lab.git "$BASE" &&
   git -C "$BASE" checkout --detach "$SOURCE_SHA" &&
   test "$(git -C "$BASE" rev-parse HEAD)" = "$SOURCE_SHA" &&
   test -z "$(git -C "$BASE" status --porcelain)" &&
   CH11=$(mktemp -d "$HOME/ch11-work-XXXXXX") &&
   RUNROOT=$(mktemp -d "$HOME/ch11-results-XXXXXX") &&
   cp -a "$BASE/student/ch11/ws" "$BASE/student/ch11/tools" "$BASE/student/ch11/LICENSE.md" "$BASE/student/ch11/SHA256SUMS" "$CH11/" &&
   (cd "$CH11" && printf '%s  SHA256SUMS\n' "$MANIFEST_SHA" | sha256sum -c - && sha256sum -c SHA256SUMS) &&
   printf '%s\n' "$SOURCE_SHA" > "$CH11/source_commit.txt" &&
   printf '%s\n' "$SOURCE_SHA" > "$RUNROOT/source_commit.txt"; then
    export CH11 RUNROOT SOURCE_SHA
    printf 'BASE=%s\nCH11=%s\nRUNROOT=%s\nSOURCE_SHA=%s\n' "$BASE" "$CH11" "$RUNROOT" "$SOURCE_SHA"
else
    echo "STOP: 공개 clone, 고정 SHA, 복사 또는 해시 검사 실패"
    false
fi
~~~
**예상 결과**: checkout 결과 고정 SHA, SHA256SUMS 자체 해시 OK, 내부 12개 파일 모두 OK(빈 resource 및 __init__.py 포함), BASE/CH11/RUNROOT/SOURCE_SHA 표시. SHA가 일치하지 않거나 STOP이면 실행하지 않습니다. 인터넷 연결, GitHub 공개 저장소 접근, 복사 경로, 해시 오류를 차례로 확인합니다. 기존 파일/작업을 강제로 제거하지 말고 새 경로로 시도하거나 강사에게 오류를 전달합니다. Git commit SHA는 소스 형상, SHA256SUMS는 실제 복사된 파일의 무결성을 증명합니다. 강의록은 별도 전달합니다.
**중간 확인 B00-1**: 고정 SHA 및 12개 OK, ws/src/ch11_comm_py, tools/preflight.sh와 tools/admit.py가 있어야 합니다. CH11과 RUNROOT를 메모하고 다른 창에서 mktemp를 다시 실행하지 않습니다. SOURCE_SHA는 수정 전 원본 버전이고, 학생 수정은 diff 또는 제출 코드로 별도 보존합니다.

## 3. 공통 환경: A/B/C/D 모든 Bash
A=서버 또는 설정 노드, B=Client/Goal, C=CLI/상태 Observer, D=편집/빌드/검수 및 C++ 취소 요청. 각 창에서 실제로 얻은 CH11, RUNROOT 경로를 입력합니다.
~~~bash
read -r -p "CH11 절대경로: " CH11
read -r -p "RUNROOT 절대경로: " RUNROOT
export CH11 RUNROOT
export SOURCE_SHA="$(cat "$RUNROOT/source_commit.txt")"
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=95
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export PYTHONUNBUFFERED=1
printf '%s %s %s\n' "$ROS_DISTRO" "$ROS_DOMAIN_ID" "$ROS_AUTOMATIC_DISCOVERY_RANGE"
for key in ROS_STATIC_PEERS ROS_LOCALHOST_ONLY ROS_DISCOVERY_SERVER FASTDDS_DEFAULT_PROFILES_FILE FASTRTPS_DEFAULT_PROFILES_FILE CYCLONEDDS_URI; do
  if printenv "$key" | grep -q .; then printf 'CONFLICT: %s\n' "$key"; fi
done
~~~
jazzy 95 LOCALHOST 확인. CONFLICT가 있으면 중단하고 강사에게 변수 이름만 전달합니다. 기존 시스템 설정이나 타인의 환경을 변경하지 않습니다. 전용 PC/WSL 배포판에서 기존 Gazebo/로봇/다른 실험과 동시 실행 금지. Domain은 보안 격리 인증이 아니며 같은 PC의 domain95 작업은 충돌합니다.

## 4. D: 의존성 및 빌드 (약 10분)
~~~bash
set -o pipefail
bash "$CH11/tools/preflight.sh" 2>&1 | tee "$RUNROOT/preflight.txt"
echo "preflight rc=$PIPESTATUS"
~~~
rc0과 두 공식 Fibonacci 실행명, 두 인터페이스 타입, CLI 도움말을 확인. 필수 package: rclpy, example_interfaces, rcl_interfaces, action_tutorials_py/cpp/interfaces, action_msgs, ros2action/topic/service/param 및 PyYAML. 패키지 미발견이면 해당 이름을 기록. 공식 Action 설치가 없으면 강사는 apt-cache policy ros-jazzy-action-tutorials-py ros-jazzy-action-tutorials-cpp ros-jazzy-action-tutorials-interfaces 로 후보를 확인하고 승인된 설치만 별도 진행. 설치 불가 시 L3 해당 범위 HOLD; 새 Action Server를 대신 작성하지 않습니다.
~~~bash
cd "$CH11/ws"
timeout --signal=TERM --kill-after=5s 300s colcon build --symlink-install --packages-select ch11_comm_py 2>&1 | tee "$RUNROOT/build-initial.txt"
echo "build rc=$PIPESTATUS"
test -r "$CH11/ws/install/setup.bash"
source "$CH11/ws/install/setup.bash"
ros2 pkg prefix ch11_comm_py
ros2 pkg executables ch11_comm_py
~~~
성공: Summary 1 package finished, prefix가 내 ws/install 아래, add_server/add_client/control_node 실행명. 빌드 성공은 TODO 완료나 기능 성공이 아닙니다. 다른 overlay 경로가 나오면 새 창에서 3절부터 다시 source. 패키지명이 다르면 cd와 package.xml 확인. Build 오류 첫 원인부터 수정, workspace 삭제 금지.
각 A/B/C 창에서도 3절 후:
~~~bash
source "$CH11/ws/install/setup.bash"
ros2 pkg prefix ch11_comm_py
~~~

**중간 확인 B00-2**: preflight rc0은 필요한 환경/패키지 확인, build rc0은 설치 등록 확인입니다. 예시(순서 차이 가능):
~~~text
ch11_comm_py add_client
ch11_comm_py add_server
ch11_comm_py control_node
~~~
이름이 보이는 것과 실제 구현이 완료된 것은 다릅니다. 빌드 실패라면 이전 install이 남아 있어도 진행하지 않습니다. 빌드 로그의 첫 오류, pwd와 package.xml, 새 셸의 source 순서부터 확인합니다. 설치 권한이 필요하면 강사에게 패키지명만 전달합니다.

## 5. D: Gate와 Graph Admission (5분)
세 Starter 실행명은 원본 상태에서 NOT_READY와 rc1을 의도적으로 반환합니다. 이는 실제 노드 등록 전의 보호 장치입니다. D에서 각각 확인:
~~~bash
ros2 run ch11_comm_py add_server; echo $?
ros2 run ch11_comm_py add_client 3 4; echo $?
ros2 run ch11_comm_py control_node; echo $?
timeout --signal=TERM --kill-after=2s 12s python3 "$CH11/tools/admit.py" 2>&1 | tee "$RUNROOT/admit-before.txt"
echo "admit rc=$PIPESTATUS"
~~~
원본 gate는 3개 모두 rc1, admission rc0 및 probe만 관측되어야 합니다. 다른 node/unknown topic/service/action 또는 cmd_vel/Twist endpoint 발견 시 시작하지 않습니다. Probe 자체가 정상 관측되는 것은 빈 graph 계약의 일부입니다. 도구는 직접 graph를 수 초간 관측하며 타인 프로세스를 종료하지 않습니다. daemon/타인 노드를 무조건 kill하거나 ros2 daemon stop을 실행하지 않습니다. 직접 조회는 지원 옵션을 --help로 확인하고 --no-daemon --spin-time 2.0 사용. 기존 daemon이 graph에 보이면 충돌로 기록.

## 6. 편집·재빌드·증거 공통 규칙
D에서 파일 위치:
~~~bash
cd "$CH11/ws/src/ch11_comm_py/ch11_comm_py"
ls -l
grep -n 'TODO\|NotImplementedError' add_server.py add_client.py control_node.py
~~~
L1/L4의 TODO만 수정. 변경 전후 diff 또는 파일 복사본 보존, trace.py 및 setup.py와 guard는 수정하지 않습니다. 완료한 노드에 한해 TODO_READY를 True로 바꿉니다. 실행 중인 A/B/C를 본인 창에서 종료 후 재빌드. 새 build 로그명을 사용하고 4절의 build/source를 반복; 모든 실행 창에서 overlay 재-source. 각 실습의 run id/case id/고유 trace 파일 사용(Trace는 'x' 모드: 이미 존재하면 오류, 덮어쓰기 금지). 로그의 pid, process_start_ticks, monotonic_ns, seq, event/fields로 신원 및 사건 순서를 확인. CLI stdout/stderr와 종료 코드를 따로 기록. 파이프라인 바로 다음 echo "$PIPESTATUS"는 첫 명령의 종료 코드입니다. 각 실습 사이 프로세스 종료 및 admission 재확인; 휴식 중 서버 방치 금지. 단일 명령 outer timeout은 별도로 지정하고 timeout rc124/137은 정상 성공이 아닙니다. 명령의 rc가 예상과 다르면 후속 명령을 중단합니다.
**중간 확인 B00-3**: 원본 실행은 NOT_READY: S1/S2, NOT_READY: C1/C2/C3, NOT_READY: P1/P2/P3와 rc1이 예상됩니다. 이는 의도적인 미완성 보호이며 설치 오류가 아닙니다. admission rc0과 자신의 probe만 관측된 것을 확인해야 다음 실습을 시작합니다. 
| 증상 | 첫 확인 | 복구 |
|---|---|---|
| ros2 command not found | 현재 Bash/Underlay | 새 Bash에서 /opt/ros/jazzy/setup.bash |
| package not found | overlay와 prefix | 성공한 빌드 후 내 install/setup.bash |
| DENIED conflicting | 변수 이름, 기존 작업 | 작업 중단 및 강사 확인, 강제 종료/우회 금지 |
| NOT_READY | TODO 단계 | 원본 gate 검사에서는 정상, 구현 후에는 TODO/flag 확인 |
| Trace FileExistsError | 이전 로그 이름 | 새 시나리오 이름 및 경로 사용 |
기본 질문: 소스·설치·로그의 세 경로는 각각 어떤 목적인가? 네 창 중 어디서 빌드하는가? 심화: 동일 PC에서 domain95 작업을 동시에 실행하면 왜 충돌할 수 있는가? Namespace가 Domain의 대체가 아닌 이유는?

## 7. 다음 단계
STUDENT_LAB_GUIDE_KO.md의 L1로 진행. 이 문서는 P04 자동검수의 수동 실행 후보로 재구성했으며, 이번 문서 제작에서 신규 빌드·학생 실행은 하지 않았습니다. 공식 참고: https://docs.ros.org/en/jazzy/Tutorials/Beginner-Client-Libraries/Writing-A-Simple-Py-Service-And-Client.html

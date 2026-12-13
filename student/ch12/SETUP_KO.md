# CH12 환경 준비·Starter 취득 가이드
P11 R01 · 승인된 학생 공개판 (P10 교정 반영) · Ubuntu 24.04 WSL2 / ROS 2 Jazzy. 학생 PC·수동 경로·수업 리허설 NOT_RUN. 출력 예시는 기대값이며 실제 관측은 직접 기록한다.
## 0. 오늘 필요한 환경 (수업 전 읽기)
Windows는 호스트, WSL2 Ubuntu는 Linux 실행 환경, Jazzy는 통신 프레임워크. /opt/ros/jazzy는 공통 underlay, CH12/ws/src는 직접 작성할 소스, CH12/ws/install은 생성·설치된 overlay. RUNROOT는 증거용 별도 디렉터리. GPU/Gazebo/물리 로봇/Nav2 불필요.
| 터미널 | 역할 | 정상 화면 |
|---|---|---|
| D | 편집/빌드/관측 | 명령 후 프롬프트 |
| D-runtime | 실행 준비/검증(별도 셸 가능) | 명령 후 프롬프트 |
| A | Publisher | 유한 실행 뒤 프롬프트 |
| C | CLI echo | 한 메시지 후 종료 |
| B | 선택 Python Subscriber | 3개 수신 및 drain 뒤 종료 |
| Bash | 의미 | 주의 |
|---|---|---|
| cd/pwd/ls | 이동/현재 위치/목록 | cwd 확인 |
| nano | 편집기 | Ctrl+O→Enter 저장, Ctrl+X 종료 |
| export/source | 셸 환경 설정/읽기 | 새 창에 자동 전달되지 않음 |
| "$CH12/ws" | 경로를 한 인자로 전달 | 따옴표 유지 |
| timeout | 시간 상한 | rc124/137 실패 |
| $? | 직전 명령 rc | 즉시 기록 |
| sha256sum -c | 파일 내용 대조 | 승인 manifest digest 먼저 확인 |
| diff -u | 변경 비교 | rc1은 차이 있음 |
| Ctrl+C | 전경 실행 중단 요청 | 자신의 wrapper에만 사용 |
명령 블록은 순서 안내다. 각 명령 기대 rc 확인 후 다음 명령을 실행하고 실패 시 중단한다. 프롬프트/예상 출력은 입력하지 않는다. 최초 OS/ROS 설치와 휴식은 180분 밖이다.
## 1. 사전 환경
Windows PowerShell:
~~~powershell
wsl --status
wsl --list --verbose
~~~
Ubuntu 24.04 WSL VERSION 2 확인. 미설치면 강사의 승인된 설치 지침으로 사전 준비, 기존 배포판 삭제/재등록 금지. Ubuntu Bash 새 창 D에서:
~~~bash
cat /etc/os-release
uname -r
command -v git
command -v python3
command -v colcon
test -r /opt/ros/jazzy/setup.bash
echo "$?"
env | grep -E '^(ROS_|RMW_|AMENT_PREFIX_PATH|COLCON_PREFIX_PATH|CMAKE_PREFIX_PATH|FASTDDS_|FASTRTPS_|CYCLONEDDS_)'
~~~
VERSION_ID=24.04, microsoft kernel, 도구 경로 확인. 환경 grep rc1은 설정 없음. 이미 다른 overlay/미들웨어 설정이 있다면 새 깨끗한 셸/승인 환경 요청, 설정 우회 및 기존 노드 종료 금지.
## 2. 취득 전제
공개 저장소에서 S00만 취득한다. S01/S02는 강사가 B04/B05B 완료를 확인한 후 별도 제공하며 학생은 강사용 저장소를 clone하지 않는다. 기존 clone 또는 배포 경로가 있다면 덮어쓰지 말고 강사와 확인한다. D Bash의 새 경로에서:
~~~bash
git clone https://github.com/silverbjin/ROS2_Executor_Lab.git "$HOME/ros2_ch12_release" &&
git -C "$HOME/ros2_ch12_release" rev-parse HEAD &&
test -d "$HOME/ros2_ch12_release/student/ch12/ch12-delivery/S00" &&
mkdir -p "$HOME/ch12-delivery" &&
test ! -e "$HOME/ch12-delivery/S00" && test ! -L "$HOME/ch12-delivery/S00" &&
cp -a "$HOME/ros2_ch12_release/student/ch12/ch12-delivery/S00" "$HOME/ch12-delivery/S00"
echo "$?"
~~~
rc0 확인. 강사가 지정한 공개 release commit과 clone HEAD를 대조한다. 승인 S00 원본 pin: `57df97951d4f089d5bb867e36d32fe37a8468bb0`; SHA256SUMS 자체 digest: `ea69b4cd43c679b77c6ff350d7133c019798c991e6be62bace9592bd9986a66a`. 강사가 별도 신뢰 경로로 전달한 값과 대조한 뒤 아래 verify_stage에 입력한다. S00 payload의 과거 README HOLD 표기는 원본 보존 기록이며 P11 공개 승인에 의해 S00만 해제되었다. S01/S02 미수령 시 해당 단계 HOLD. 다음은 실제 전달 계약이다.
~~~text
ch12-delivery/S00/{source_commit.txt,SHA256SUMS,payload/}
ch12-delivery/S01/{source_commit.txt,SHA256SUMS,payload/}
ch12-delivery/S02/{source_commit.txt,SHA256SUMS,payload/}
~~~
각 payload는 승인 allowlist 6/13/5 파일(allowlist 자체 포함). source_commit.txt 40자리 소문자 SHA+개행, SHA256SUMS는 source_commit.txt 및 payload 모든 파일의 표준 sha256sum 상대경로 목록(해시+공백2개+경로). 강사가 별도 신뢰 경로로 manifest 자체의 SHA256 및 원본 pin 제공. 압축이면 승인된 해시 확인 후 안내된 깨끗한 디렉터리에 해제; 아래 명령은 해제 이후.
## 3. B00 D: 새 workspace/증거 및 S00

~~~bash
export CH12="$HOME/ch12_student"
export CH12_DELIVERY="$HOME/ch12-delivery"
test ! -e "$CH12" && test ! -L "$CH12"
echo "$?"
export RUNROOT="$(mktemp -d "$HOME/ch12_evidence.XXXXXXXX")"
printf 'CH12=%s\nRUNROOT=%s\n' "$CH12" "$RUNROOT"
test -d "$RUNROOT"
echo "$?"
~~~
CH12가 이미 존재하면 새 이름. 기록은 삭제하지 않는다. D에 함수 정의. verify_stage는 외부 승인 digest 및 원본 commit, 실제 파일 집합, 개수, 각 해시를 확인한다. 모든 검사 실패는 명시적으로 종료하며 검사 실패 후 복사하지 않는다. 실패한 묶음은 보존하고 강사와 확인한다.
~~~bash
verify_stage() (
  set -euo pipefail
  local stage="$1" n="$2" d="$CH12_DELIVERY/$1" expected actual approved bad expected_files actual_files expected_manifest actual_manifest
  [[ -d "$d/payload" && ! -L "$d/payload" && -f "$d/SHA256SUMS" && ! -L "$d/SHA256SUMS" && -f "$d/source_commit.txt" && ! -L "$d/source_commit.txt" ]] || exit 1
  read -r -p "$stage 승인 SHA256SUMS SHA256(64자리): " expected || exit 1
  read -r -p "$stage 승인 원본 commit(40자리): " approved || exit 1
  [[ "$expected" =~ ^[0-9a-f]{64}$ && "$approved" =~ ^[0-9a-f]{40}$ ]] || exit 1
  actual=$(sha256sum "$d/SHA256SUMS" | cut -d' ' -f1) || exit 1
  [[ "$actual" == "$expected" ]] || exit 1
  cd "$d" || exit 1
  bad=$(find payload ! -type f ! -type d -print) || exit 1
  [[ -z "$bad" ]] || exit 1
  [[ "$(wc -l < payload/FILE_ALLOWLIST.txt)" -eq "$n" ]] || exit 1
  expected_files=$(sort payload/FILE_ALLOWLIST.txt) || exit 1
  actual_files=$(cd payload && find . -type f -printf '%P\n' | sort) || exit 1
  [[ "$expected_files" == "$actual_files" ]] || exit 1
  expected_manifest=$( { printf 'source_commit.txt\n'; find payload -type f -print; } | sort) || exit 1
  actual_manifest=$(sed -E 's/^[0-9a-f]{64}  //' SHA256SUMS | sort) || exit 1
  [[ "$expected_manifest" == "$actual_manifest" ]] || exit 1
  sha256sum --check --strict SHA256SUMS || exit 1
  [[ "$(cat source_commit.txt)" == "$approved" ]] || exit 1
  [[ ! -e "$RUNROOT/$stage-manifest.sha256" && ! -L "$RUNROOT/$stage-manifest.sha256" ]] || exit 1
  printf '%s\n' "$actual" > "$RUNROOT/$stage-manifest.sha256" || exit 1
)
~~~

~~~bash
verify_stage S00 6 && {
  mkdir "$CH12" &&
  cp -a "$CH12_DELIVERY/S00/payload/." "$CH12/" &&
  cp "$CH12_DELIVERY/S00/source_commit.txt" "$RUNROOT/source_commit.txt" &&
  cp "$CH12/FILE_ALLOWLIST.txt" "$RUNROOT/S00-FILE_ALLOWLIST.txt"
}
echo "$?"
~~~
rc0와 파일 OK 확인. 실패 시 부분 복사본/로그 보존 후 강사 확인 및 새 경로. SOURCE_SHA는 원본 Starter provenance로 학생 수정본의 코드 해시/검수 합격과 다르다.
~~~bash
export SOURCE_SHA="$(cat "$RUNROOT/source_commit.txt")"
[[ "$SOURCE_SHA" =~ ^[0-9a-f]{40}$ ]]
echo "$?"
cd "$CH12"
pwd
find ws/src -maxdepth 2 -type f
test ! -e ws/src/my_interfaces
echo "$?"
~~~

~~~bash
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=96 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
printf '%s\n' "$ROS_DISTRO" "$ROS_DOMAIN_ID" "$ROS_AUTOMATIC_DISCOVERY_RANGE"
~~~
명령 로그/rc를 별도 RUNROOT에 저장하는 D 함수:
~~~bash
capture() {
  local name="$1"; shift
  local log="$RUNROOT/$name.log" rcfile="$RUNROOT/$name.rc" rc
  if [[ -e "$log" || -e "$rcfile" ]]; then echo "기존 기록 보존: 새 이름 필요"; return 1; fi
  "$@" > "$log" 2>&1
  rc=$?
  printf '%s\n' "$rc" > "$rcfile"
  cat "$log"
  printf 'rc=%s\n' "$rc"
  return "$rc"
}
~~~

~~~bash
capture B00-python-deps python3 -c 'import rclpy, yaml; print("PYTHON_DEPS_OK")'
capture B00-preflight bash tools/preflight.sh --stage underlay
capture B00-empty python3 tools/admit.py --phase empty
~~~
각 rc0, PREFLIGHT_OK underlay. OS/패키지/RMW/충돌과 Graph 확인; probe와 built-in은 허용. DENIED 또는 UNKNOWN_*이면 HOLD, 다른 노드·daemon을 종료하거나 domain/allowlist를 변경하지 않는다. D는 빌드용 underlay 유지; show/import는 subshell overlay source. D 재개 시 동일 실제 경로/환경 및 함수 재설정, 기존 기록 덮어쓰기 금지. capture의 첫 인자는 로그 라벨이다. 실패 원인을 교정한 뒤 동일 명령의 라벨만 B02-build-r02와 같이 새 이름으로 변경한다. 해당 로그를 읽는 후속 명령의 경로도 동일하게 바꾸고 보고서에 최초 실패와 재시도 경로를 함께 적는다. 성공한 패키지를 다시 만들거나 원본 백업을 덮어쓰지 않는다.
## 4. S01/S02 누적 제공
S00 README/allowlist 보존, 이후 같은 이름 파일은 RUNROOT에 stage별 보관. tools/ws/src만 신규 추가; 사전 충돌 검사. 전달 경로를 임의 편집하지 않고 검사 직후 복사한다.
~~~bash
add_stage() (
  set -euo pipefail
  local stage="$1" root="$CH12_DELIVERY/$1" d="$CH12_DELIVERY/$1/payload" f actual
  [[ -f "$RUNROOT/$stage-manifest.sha256" ]] || exit 1
  actual=$(sha256sum "$root/SHA256SUMS" | cut -d' ' -f1) || exit 1
  [[ "$actual" == "$(cat "$RUNROOT/$stage-manifest.sha256")" ]] || exit 1
  [[ "$(cat "$root/source_commit.txt")" == "$SOURCE_SHA" ]] || exit 1
  (cd "$root" && sha256sum --check --strict SHA256SUMS) || exit 1
  while IFS= read -r f; do
    case "$f" in README_KO.md|FILE_ALLOWLIST.txt) continue;; esac
    [[ "$f" == tools/* || "$f" == ws/src/* ]] || exit 1
    [[ "$f" != *..* && ! -e "$CH12/$f" && ! -L "$CH12/$f" ]] || exit 1
  done < "$d/FILE_ALLOWLIST.txt" || exit 1
  while IFS= read -r f; do
    case "$f" in README_KO.md|FILE_ALLOWLIST.txt) continue;; esac
    mkdir -p "$(dirname "$CH12/$f")" || exit 1
    cp -a -- "$d/$f" "$CH12/$f" || exit 1
  done < "$d/FILE_ALLOWLIST.txt" || exit 1
  cp -- "$d/README_KO.md" "$RUNROOT/$stage-README_KO.md" || exit 1
  cp -- "$d/FILE_ALLOWLIST.txt" "$RUNROOT/$stage-FILE_ALLOWLIST.txt" || exit 1
)
~~~
B04 네 show 및 강사 확인 후:
~~~bash
verify_stage S01 13 && add_stage S01
echo "$?"
~~~
B05B 필수 완료 및 강사 확인 후 선택자만:
~~~bash
verify_stage S02 5 && add_stage S02
echo "$?"
~~~
복사 실패 시 일부 신규 파일이 생길 수 있으므로 기존 파일·실패 기록을 보존하고 강사와 대조, 자동 overwrite/삭제 금지. verify_stage 성공 뒤 복사 전에 충돌만 발견되고 신규 파일이 전혀 생기지 않았음이 확인된 경우 강사 확인 후 add_stage만 재시도할 수 있다(함수에서 승인 manifest와 파일 해시 재검사). 일부 복사가 이미 진행됐거나 manifest가 바뀌었다면 HOLD하고 강사가 승인한 새 작업 위치에서 복구한다.
## 5. B05A 빌드 후 실행용 셸(A/C/D-runtime; B는 선택)
D에서 표시한 실제 절대경로를 각 깨끗한 새 Bash에 입력. D 편집/빌드는 underlay 유지.
~~~bash
read -r -p "CH12 절대경로: " CH12
read -r -p "RUNROOT 절대경로: " RUNROOT
export CH12 RUNROOT
export SOURCE_SHA="$(cat "$RUNROOT/source_commit.txt")"
test -d "$CH12/ws/install" && [[ "$SOURCE_SHA" =~ ^[0-9a-f]{40}$ ]]
echo "$?"
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=96 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
source "$CH12/ws/install/setup.bash"
cd "$CH12"
ros2 pkg prefix my_interfaces
ros2 pkg prefix ch12_interface_py
printf '%s\n' "$CH12" "$RUNROOT" "$SOURCE_SHA" "$ROS_DISTRO" "$ROS_DOMAIN_ID" "$ROS_AUTOMATIC_DISCOVERY_RANGE"
~~~
prefix가 내 CH12/ws/install 아래인지 확인. B06 C++ build 후 새 실행 셸에서 ros2 pkg prefix ch12_interface_cpp 확인. Runner가 CH12_RUN_ID/TRACE/EXPECT_READERS/Token 등 실행 변수 관리; 직접 만들지 않는다. [STUDENT_LAB_GUIDE_KO.md](STUDENT_LAB_GUIDE_KO.md) B01로 진행.

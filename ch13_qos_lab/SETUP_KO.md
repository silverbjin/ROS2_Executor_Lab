# CH13 학생 실습 준비 — Ubuntu 24.04 / ROS 2 Jazzy
학생 배포 자료입니다. 아래 절차는 강사가 공지한 소스 및 격리 환경 승인 후 실행합니다. 실제 학생 환경 실행은 아직 검증하지 않았습니다. 준비는 수업 전, B01은 20분 확인·빌드·기준 관측. 강사의 학생 전용 접근 공지, 40자리 학생 commit 또는 64자리 ZIP SHA-256, 배정 domain, 격리 환경이 모두 필요하다. 미공지면 HOLD, 아래 명령을 실행하지 않고 관측표 연습으로 전환한다.

## 1. 소스 취득 (A 또는 B 중 하나)
터미널을 열고, 한 블록씩 입력한다. 오류가 나오면 다음 블록 금지. 인터넷 연결은 승인된 다운로드/준비 단계에만 사용한다.
### A. 승인된 학생 리포지토리
```bash
read -r -p '강사가 공지한 학생 Git URL: ' STUDENT_URL
read -r -p '승인 학생 commit SHA: ' APPROVED_SOURCE
if [[ "$STUDENT_URL" == https://github.com/silverbjin/ROS2_Executor_Lab.git && "$APPROVED_SOURCE" =~ ^[0-9a-fA-F]{40}$ ]]; then
  WORK="$(mktemp -d "$HOME/ch13-student.XXXXXX")"
  if git clone --no-checkout "$STUDENT_URL" "$WORK/repo" &&
     git -C "$WORK/repo" checkout --detach "$APPROVED_SOURCE" &&
     [[ "$(git -C "$WORK/repo" rev-parse HEAD)" == "${APPROVED_SOURCE,,}" ]]; then
    LAB="$WORK/repo/ch13_qos_lab"
    export APPROVED_SOURCE LAB
    echo "취득 확인: $LAB"
  else
    unset LAB APPROVED_SOURCE; echo 'HOLD: clone/checkout 실패'
  fi
else
  unset LAB APPROVED_SOURCE; echo 'HOLD: 승인 정보 필요'
fi
```
404/인증 실패: 강사에게 학생 접근 상태를 알리고 B 방식 승인 파일을 기다린다. 다른 저장소, 다른 HEAD, 공유 계정·토큰을 사용하지 않는다.

### B. 승인된 학생 ZIP
강사가 제공한 ZIP을 내려받고 파일 절대경로와 별도 공지 SHA-256을 입력한다. ZIP의 루트에는 ch13_qos_lab 또는 common과 starter가 있어야 한다.
```bash
read -r -p 'ZIP 절대경로: ' STUDENT_ZIP
read -r -p '승인 SHA-256: ' APPROVED_SOURCE
unset LAB
if [[ -f "$STUDENT_ZIP" && "$APPROVED_SOURCE" =~ ^[0-9a-fA-F]{64}$ ]] &&
   [[ "$(sha256sum "$STUDENT_ZIP" | cut -d' ' -f1)" == "${APPROVED_SOURCE,,}" ]]; then
  WORK="$(mktemp -d "$HOME/ch13-student.XXXXXX")"
  if python3 - "$STUDENT_ZIP" "$WORK" <<'PY'
import sys, zipfile, pathlib, stat
with zipfile.ZipFile(sys.argv[1]) as z:
    for i in z.infolist():
        p=pathlib.PurePosixPath(i.filename)
        if p.is_absolute() or '..' in p.parts or '\\' in i.filename or stat.S_ISLNK(i.external_attr >> 16):
            raise SystemExit('HOLD: unsafe ZIP entry')
    z.extractall(sys.argv[2])
PY
  then
    if [[ -d "$WORK/ch13_qos_lab" ]]; then LAB="$WORK/ch13_qos_lab"; else LAB="$WORK"; fi
    export APPROVED_SOURCE LAB
  else unset APPROVED_SOURCE; fi
else
  unset APPROVED_SOURCE; echo 'HOLD: ZIP/hash 불일치'
fi
```
## 2. 격리 환경
공통: Ubuntu 24.04, Python 3.12, /opt/ros/jazzy/setup.bash, colcon, rclpy와 rmw_fastrtps_cpp, dpkg-query. 강사가 사전 준비한다. VM/WSL은 현재 collector 계약에서 제외. Native는 격리 승인된 전용 OS/계정·domain만; domain 자체는 보안 경계가 아니다. 컨테이너는 사전 확보하고 외부 검증한 이미지 digest, loopback-only 네트워크가 필수다. 미설치·미승인 시 HOLD.
컨테이너 선택 시 호스트에서 승인 digest가 붙은 이미지 참조를 확인 후 실행한다. 예시 명령(공지 값 없으면 중단):
```bash
read -r -p '승인된 OCI image ref (repository@sha256:...): ' IMAGE_REF
if [[ -n "${LAB:-}" && -d "$LAB" && "$IMAGE_REF" =~ @sha256:[0-9a-f]{64}$ ]] &&
   docker image inspect --format '{{range .RepoDigests}}{{println .}}{{end}}' "$IMAGE_REF" | grep -Fxq "$IMAGE_REF"; then
  docker run --rm -it --network none --mount "type=bind,src=$LAB,dst=/work" \
    -e "APPROVED_SOURCE=$APPROVED_SOURCE" -e LAB=/work \
    -e "CH13_CONTAINER_IMAGE_DIGEST=${IMAGE_REF##*@}" "$IMAGE_REF" bash
else
  echo 'HOLD: 승인된 로컬 image digest/작업 복사본 미확인'
fi
```
호스트와 컨테이너의 쉘은 다르다. 이후는 컨테이너 내부 또는 승인 Native 터미널. 컨테이너에서 결과를 보존하려면 /work 하위 RUNROOT 사용(바인드 경로); root 권한은 호스트 파일 소유권에 영향을 줄 수 있으므로 강사가 승인 계정과 쓰기 권한을 사전 확인한다. 외부 네트워크, host network, privileged 미사용.

### 준비 환경이 비어 있는 경우 (강사 사전 준비, 승인된 ROS Jazzy apt 저장소가 이미 구성된 Native 또는 이미지 빌드 환경)
아래는 필수 의존성 설치 후보이며 P09 실행 검증은 하지 않았다. 저장소 구성 또는 관리자 권한이 없으면 임의 키/미승인 스크립트 대신 강사 준비 이미지를 요청한다. 실습 격리 시작 전에만 실행한다.
```bash
sudo apt update && sudo apt install python3-colcon-common-extensions ros-jazzy-ros-base ros-jazzy-rmw-fastrtps-cpp ros-jazzy-std-msgs ros-jazzy-sensor-msgs
```
설치 실패/패키지 미발견 시 중단: apt 정책·Ubuntu 버전·승인 저장소를 강사가 확인한다. 학생 실습 컨테이너에 들어간 뒤 인터넷 설치하지 않는다.

## 3. 소스/환경 확인 및 빌드
```bash
: "${LAB:?HOLD: 승인 소스 없음}"
: "${APPROVED_SOURCE:?HOLD: 승인 소스 ID 없음}"
cd "$LAB" || exit 1
test -f common/tools/collect.py && test -d common/ws/src &&
test -f starter/policy_choices.py && test -f starter/workbook_inputs.json &&
test ! -e solution && test ! -e tools || { echo 'HOLD: 학생 패키지 구조 확인'; exit 1; }
cat /etc/os-release
python3 --version
source /opt/ros/jazzy/setup.bash || exit 1
read -r -p '강사 배정 ROS_DOMAIN_ID (0~101): ' DOMAIN
[[ "$DOMAIN" =~ ^(0|[1-9][0-9]?|10[01])$ ]] || exit 1
export ROS_DOMAIN_ID="$DOMAIN" ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST RMW_IMPLEMENTATION=rmw_fastrtps_cpp
# 전용 학습 환경에서만 상속 override 제거
unset ROS_STATIC_PEERS ROS_DISCOVERY_SERVER ROS_LOCALHOST_ONLY FASTRTPS_DEFAULT_PROFILES_FILE FASTDDS_DEFAULT_PROFILES_FILE RMW_FASTRTPS_USE_QOS_FROM_XML ROS_SECURITY_ENABLE ROS_SECURITY_KEYSTORE ROS_SECURITY_STRATEGY CYCLONEDDS_URI FASTDDS_BUILTIN_TRANSPORTS RMW_FASTRTPS_PUBLICATION_MODE
test ! -e DEFAULT_FASTRTPS_PROFILES.xml && test ! -e DEFAULT_FASTDDS_PROFILES.xml || exit 1
python3 -c 'from rclpy.utilities import get_rmw_implementation_identifier as g; print(g()); assert g()=="rmw_fastrtps_cpp"' || exit 1
dpkg-query -W ros-jazzy-rclpy ros-jazzy-rmw-fastrtps-cpp || exit 1
cd common/ws || exit 1
colcon build && source install/setup.bash || { echo 'HOLD: build/source 실패'; exit 1; }
cd "$LAB" || exit 1
export RUNROOT="$(mktemp -d "$LAB/ch13-results.XXXXXX")"
printf 'LAB=%s\nRUNROOT=%s\nSOURCE=%s\n' "$LAB" "$RUNROOT" "$APPROVED_SOURCE"
```
새 작업 복사본만 사용. 환경 또는 명령 오류는 원문을 저장하고 원인 해결 후 새 복사본/새 결과 경로로 재시도한다. 이전 overlay가 섞인 쉘이면 닫고 새 쉘에서 다시 준비한다. collector가 설치 모듈과 원본의 바이트 일치, 실제 RMW, 격리, graph, UDP(container)를 추가 검사한다. 실패하면 우회·수정 금지. 기준 관측은 STUDENT_DEMO_GUIDE_KO.md의 B01. 실제 학생 접근·환경·빌드·실행은 NOT_RUN/HOLD.

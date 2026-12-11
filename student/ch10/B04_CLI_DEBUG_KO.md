# B04 — CLI 통신 장애 해결(25분) R02 (초심자 상세판)
S38~S42 / 원문 L04. 먼저 [환경 설정](SETUP_KO.md) 및 [B01/B02](STUDENT_LAB_GUIDE_KO.md)를 완료한다. 이 실습은 기존 로봇과 분리된 /ch10/lesson/cmd_vel만 사용한다. 물리 로봇, Gazebo, Ch09는 실행하지 않는다. /cmd_vel로 변경하지 않는다.
## 0. 실험의 목적
~~~text
정상 : D의 CLI -- /ch10/lesson/cmd_vel      --> B
오류 : D의 CLI -- /ch10/lesson/cmd_velocity    B(기존 이름)
복구 : D의 CLI -- /ch10/lesson/cmd_vel      --> B
~~~
세 단계에서 타입/데이터는 유지하고 이름만 바꿉니다. B는 동일한 프로세스입니다. A의 Python Publisher는 꺼 둡니다. CLI 발행 성공과 B 수신 성공은 다릅니다.

## 1. 정상 통신 기준(4분)
B03의 A/B/C 및 관찰자는 모두 종료한다. 자신의 전용 domain94 CLI daemon만 종료하고 D에서 admit를 실행한다. 다른 작업이 발견되면 중단한다. A의 Python Publisher를 실행하지 않는다. B/D에서 SETUP 3절을 완료한 후 overlay source. B에서 새 trace를 지정해 구독자만 실행:
~~~bash
CH10_RUN_ID=b04 CH10_TRACE="$RUNROOT/b04-sub.jsonl" ros2 run ch10_topic_py velocity_subscriber
~~~
D에서 확인:
~~~bash
ros2 node list
ros2 topic list -t
ros2 topic info /ch10/lesson/cmd_vel -v
ros2 interface show geometry_msgs/msg/Twist
~~~
Publisher 0, Subscriber 1로 수렴해야 한다. B는 살아 있지만 데이터는 없다. Twist의 6성분은 linear와 angular 아래 각각 x,y,z. CLI의 예제는 전진 .2, 회전 기본값0으로 B01의 .2/.1과 구별한다.
## 2. 정상 주입(7분)
D에서 제한된 20회 발행:
~~~bash
timeout -s INT 20s ros2 topic pub -r 10 -t 20 -w 1 --max-wait-time-secs 8 --keep-alive 0.5 /ch10/lesson/cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.2}}' | tee "$RUNROOT/b04-normal.txt"
echo $?
~~~
YAML 인자 '{linear: {x: 0.2}}'는 Twist의 전진 성분만 지정하며 나머지는 기본 0입니다. 작은따옴표는 Bash에 이 전체 문자열이 한 인자임을 알립니다.
| 옵션 | 의미 |
|---|---|
| -r 10 | 목표 10Hz |
| -t 20 | 20회 발행 후 종료 |
| -w 1 | 구독자 하나 이상 매칭 대기 |
| --max-wait-time-secs 8 | 매칭 대기 제한 |
| --keep-alive 0.5 | 종료 전 유예 |
| timeout -s INT 20s | 바깥 실행 제한 |
오류 단계는 -w 0으로 매칭을 기다리지 않습니다. 따라서 발행 로그를 얻어도 B 수신을 의미하지 않습니다.

-r은 목표 발행율, -t는 발행 횟수, -w 1은 맞는 구독자 하나 이상을 기다림, --max-wait-time-secs는 최대 대기, --keep-alive는 종료 전 유예. timeout은 수동 명령의 바깥 제한이다. rc0과 발행 로그를 확인한다. B에서 0.20 m/s, 0.00 rad/s에 해당하는 값 및 callback 증가를 확인한다. Publisher 종료 및 graph 수렴 뒤:
~~~bash
grep -c '"event": "callback_entry"' "$RUNROOT/b04-sub.jsonl"
~~~
이 수를 N1로 보고서에 기록. P04 참조 수는 20이며 내 실험은 직접 세어 기록한다. 첫 발행 및 발견 시간에 따라 숫자가 다를 수 있다. B가 종료되지 않았는지 확인.
## 3. 이름 오류 재현(6분)
예측: 같은 메시지 타입과 데이터여도 Topic 이름이 다르면 B가 받을까? D에서 잘못된 교육용 이름으로만 발행. -w 0은 기다리지 않으므로 --max-wait-time-secs를 함께 지정하지 않는다.
~~~bash
timeout -s INT 20s ros2 topic pub -r 10 -t 20 -w 0 --keep-alive 0.5 /ch10/lesson/cmd_velocity geometry_msgs/msg/Twist '{linear: {x: 0.2}}' | tee "$RUNROOT/b04-wrong.txt"
echo $?
grep -c '"event": "callback_entry"' "$RUNROOT/b04-sub.jsonl"
~~~
발행 로그 20회 및 수신 누계 N2를 기록. B의 구독 이름은 그대로 /ch10/lesson/cmd_vel. 관측할 때 별도 C에서 동일 환경을 설정하고 위 발행 중 ros2 topic list -t와 ros2 topic info 두 이름을 확인할 수 있다. 발행 종료 후 잘못된 토픽이 사라지는 것은 정상이다. CLI 로그를 근거로 실제 발행을 확인한다. 안정 구간에서 N2-N1=0이 기대값. 정확한 관측 경계와 실제 로그를 기록한다. 0이라는 사실만으로 DDS 장애라고 판단하지 않는다.
## 4. 수정 및 회복(5분)
정상 명령을 새 출력 파일로 재실행:
~~~bash
timeout -s INT 20s ros2 topic pub -r 10 -t 20 -w 1 --max-wait-time-secs 8 --keep-alive 0.5 /ch10/lesson/cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.2}}' | tee "$RUNROOT/b04-restore.txt"
echo $?
grep -c '"event": "callback_entry"' "$RUNROOT/b04-sub.jsonl"
~~~
N3-N2가 회복 건수. B는 동일 구독 프로세스 유지. 정상/오류/복구 각 실측 건수를 기록. 기존 P04는 20/0/20, 학생 수동 결과는 독립적인 범위 한정 증거.
### 누계 해석 (가상 예시, 자신의 측정값 아님)
| 단계 | 누계 | 그 구간 수신 |
|---|---:|---:|
| 정상 N1 | 20 | 20 |
| 오류 N2 | 20 | N2-N1=0 |
| 복구 N3 | 40 | N3-N2=20 |
발행 명령 종료와 graph/콜백 안정화 후 자기 수치를 기록합니다. grep -c에서 0은 일치 없음(rc1 가능)이며 파일 없음 오류와 다릅니다. B를 재시작하면 비교 조건이 바뀝니다.

~~~bash
head -n 1 "$RUNROOT/b04-sub.jsonl"
tail -n 2 "$RUNROOT/b04-sub.jsonl"
~~~

trace PID와 B 창이 계속 실행 중인지 확인합니다. 중간에 B를 종료했다면 그 시도를 보존하고 새 결과 경로에서 처음부터 재시도합니다.

## 5. 진단 및 제출(3분)
node list는 노드 존재, topic list -t는 이름/타입, info -v는 endpoint/QoS, echo는 관찰 데이터, hz는 관찰 구독자의 수신율. graph만으로 callback 처리율이나 원인을 확정할 수 없다. 이름이 같다면 다음에 타입, QoS, domain/discovery, publisher 주기와 subscriber spin/콜백을 확인한다. 문제 해결을 위해 guard, QoS, domain을 임의 변경하지 않는다.
| 관찰 | 확인 |
|---|---|
| B 노드 없음 | 실행·overlay |
| 이름 다름 | list -t |
| 타입 다름 | interface show |
| endpoint 매칭 문제 | info -v, QoS, domain/discovery |
| endpoint 정상인데 수신 없음 | 발행 및 callback trace |
한 번에 여러 설정을 바꾸지 않고 guard는 유지합니다.

B를 Ctrl+C로 종료한 후 전용 domain의 본인 daemon만 정리하고 admit. 다른 작업이 있으면 강사에게 보고. normal/wrong/restore 로그, B trace, 각 rc와 N1/N2/N3, 이유를 보고서에 기록한다. 실패·재시도는 새 출력 경로를 사용한다.
다음 단계: B05에서 C++ 비교를 읽고, 필수 실습 미완료를 먼저 복구한다. 여유가 있으면 Queue 순번 실험을 수행한다.

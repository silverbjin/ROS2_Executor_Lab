# CH09 R02 runtime QA — 범위 한정
2026-12-15, 기존 Owner Ubuntu 24.04 WSL2 / ROS 2 Jazzy. 신규 학생 PC 검수 아님.
- 코드 기준 SHA: 1dd0e624c1f09a8f8185fefc8732cbde98b31185. 이 문서 이후 코드는 변경하지 않음.
- 초기 실패는 [QA_INITIAL_KO.md](QA_INITIAL_KO.md)에 보존. 재검수: colcon build 1 package PASS, 5 executables, 3/3 pure Python tests PASS, 7모드 runner exit 0, race/lock, 3 service modes PASS_SCOPE.
- 50ms publisher, 80ms sleep, 20ms control, 관찰 3초/조건 (학생 기본은 5초). 동일 PC 단회 관측. control_start 간격, R12 publish-after와 다른 지표.
| mode | control_count | sensor_completed | max gap ms | median gap ms | sensor windows with control | sensor overlap pairs | coalesced |
|---|---:|---:|---:|---:|---:|---:|---:|
| timer |151|62|20.721378|20.000843|0|0|0|
| single |39|37|88.437153|80.696375|0|0|0|
| short |151|62|20.406799|19.998976|0|0|0|
| worker |151|63|20.323858|20.001725|0|0|25|
| default |35|33|111.748238|89.512997|0|0|0|
| split |149|33|45.818565|20.025965|33|0|0|
| reentrant |143|62|98.046044|20.023636|61|74|0|
Race [1,10], Lock [2,20]. external future_done 5; blocking request_sent → blocking_wait_end False → callback_return → future_done 5; async request_sent → callback_return → future_done 5.
해석: split은 실제 중첩이 관찰되었으나 20ms 보장 아님. Reentrant의 최대값이 Split보다 작지 않음. Worker sensor window는 짧은 전달 구간이며 worker processing window가 아님. 25 coalesced는 대기 요청 덮어쓰기 수.
잔여 경고: 종료 시 "cannot use Destroyable because destruction was requested" 3회. 종료 코드 0 및 결과 확보, 무경고 종료·정확 원인 분석은 HOLD. 초기 Split 수신 0건의 정확한 원인은 확정하지 않음. 신규 학생 PC, 수동 rqt_graph, 전체 180분 리허설, Gazebo/실제 로봇 재검수 NOT_RUN. 기존 R12 이력 보존.

학생 TODO는 별도 복제본에서 강사용 정답을 적용하여 검수: 빌드 및 topic echo PASS, 3초 student control_count 146, sensor_completed 32, max gap 82.1188ms, sensor windows with control 32, overlap pairs 0, exit 0. 종료 Destroyable 경고 1회 추가. 공개 Starter는 정답 미포함 상태 유지. 정답은 강사용 Private에서만 관리.

# P05 — 음식점 World 정지 지연 반복 검수 (R01 + R02)

- 상태: FUNCTIONAL_REPEAT_PASS / CLEAN_SHUTDOWN_HOLD / GUI_VISUAL_CAPTURE_NOT_RUN
- 실제 실행 환경: Owner PC WSL2 Ubuntu 24.04, ROS 2 Jazzy, Gazebo Harmonic, TurtleBot3 Waffle Pi.
- Runtime PIN: `7094697a7dee601a9b8771c4ca1d8ca625887b9e`
- 검수 실행: R01 `job_40dfab351154` (3회); R02 `job_1193c65e6816` (6회).
- 원본: [R01](../../evidence/gazebo/p05-r01), [R02](../../evidence/gazebo/p05-r02).
- R02 증거 manifest 커밋: `57bd1e5783f583837065f3f5636563bf05100e8a`

## 고정 조건과 설계
모든 조건에서 새 Gazebo World를 별도 기동하고 동일 위치에서 로봇을 출발시켰다. 동일한 SDF, 제어 주기 20ms, 속도 명령 0.20m/s, 전방 LiDAR 1.10m 이하에서 인지 작업을 요청하고 1.02m 이하에서 독립 관측 노드가 STOP 요청을 발행한다. 인지 작업은 2초 sleep으로 지연을 모사한다. 실제 AI 추론 성능 검수가 아니다. SingleThreadedExecutor, MultiThreadedExecutor(4 threads) 기본 그룹, MultiThreadedExecutor(4 threads) 분리 그룹을 비교했다.
실행 순서: R01 single → default → split; R02 default → split → single → split → single → default. 동일 source.sha256 및 source_commit.txt를 cmp/직접 재조회했다.

## 검수 결과 (조건별 3회 중앙값)

| 항목 | Single | Multi 기본 | Multi 분리 |
|---|---:|---:|---:|
| STOP 요청→0속도 명령 발행(ms) | 1596.322476 | 1600.447159 | 5.891499 |
| STOP 요청 이후 Odometry 이동량(m) | 0.2972 | 0.2996 | 0.0046 |
| 최대 제어 Callback 간격(ms) | 2009.250721 | 2020.532167 | 25.359662 |
| 측정 RTF | 0.947684 | 0.940316 | 0.951818 |

각 실행의 STOP 지연(ms): single [1152.882183, 1596.322476, 1605.891406]; default [1600.447159, 1698.832324, 1484.916317]; split [6.873810, 1.836071, 5.891499].
추가 이동량(m): single [0.1712, 0.2972, 0.3064]; default [0.2996, 0.3198, 0.2762]; split [0.0046, 0.0014, 0.0052].
모든 trial demo_rc=0(9/9). 원본 이벤트에서 STOP 시각/0속도 발행 시각 차이, STOP 시점 pose와 settled pose의 평면 거리 및 vision 구간의 제어 실행 횟수를 독립 재계산하여 summary와 대조했다. R01/R02 source hashes 동일. 실제 로봇이나 실제 안전 성능 인증이 아니다. 정지 거리는 Gazebo odometry이고 독립적인 ground truth와 동일시하지 않는다. RTF 변동(특히 첫 Single 0.659)은 물리 이동량에 영향을 미치는 요인이므로 개별값도 유지한다. 3회/조건은 교육용 재현성 확인이며 통계적 보장이나 hard real-time 보장이 아니다.

## 보존된 RED/HOLD
- Gazebo 서버 종료 시 139: 9/9. Gazebo GUI 종료 시 139: 3/9. 기능 성공과 종료 실패를 별도 기록한다.
- 최종 프로세스 조회에서 대상 Gazebo/launch/bridge/demo 잔류 프로세스 없음. 이것이 정상 종료를 의미하지는 않는다.
- GUI 프로세스 실행은 확인했으나 실제 화면 육안 확인, 캡처, 시각적 전시 품질은 NOT_RUN.
- 실제 카메라 영상 처리 및 D01~D10 전수 실습, 준제품형 통합, 신규 학생 PC, Humble/Ubuntu 22.04 호환성 NOT_RUN.
- 기존 main 및 이전 검수 자산 보존; main 병합/외부 배포/최종 인수 미수행.

## Runtime SHA256
```
9a07d1311f9c263ac34ec0a2f93a07d571787a22658d7b0c942d78c03f6b10fe  model.py
7a14d844d8b8f7bd1285b0d7691feda2f2498ec85d7052a0f219bf8527cbdab0  stop_demo.py
cd83772eed394481d64cce82c38d3b88be4375619616690a86cfdfc56efd8ba9  restaurant.sdf
aff6173b72b895567443184937adb0aff809a68ba9c858dbee88c12fefc362a4  run_matrix.sh
6df3527c2e22cbca1feaf221f2c24c3ba198c26d604ffdabda116911eb56699f  test_contract.py
```

## 다음 개발
P05 종료 원인 분리 검수 및 실제 GUI 화면 확보 → P06 실측 기반 대표 강의 슬라이드/스크립트 → P07 원문 요구사항별 실행 실습 단계 확대. 이전 실패를 삭제하거나 성공한 실행을 무의미하게 반복하지 않는다. 모든 신규 설계·코드·검수 결과를 동일 GitHub 개발 브랜치에 기록한다.
# Executor Lab 개발·검수 운영 지침 및 R02 종료 원장

## 개발 운영 지침 (2026-12-09 사용자 지시)

- CI 실행 직후 대화를 종료하는 것을 기본 작업 방식으로 삼지 않는다.
- 실행 중인 CI의 결과에 의존하지 않는 후속 코드 검토, 자료 개발, 검수 도구 및 인수 준비를 병행한다.
- 실행 SHA를 고정하고, 실행 중인 기준 소스는 변경하지 않는다. 후속 변경은 분리된 커밋/브랜치에 기록한다.
- 종료 시 Workflow, Job, Artifact 및 원본 증거를 결합해 판정한다. CI success만으로 전체 사용자 인수를 선언하지 않는다.
- 완료된 성공 증거를 재사용한다. 실패 시 원인과 영향 범위를 파악하고 필요한 최소 검수만 다시 수행한다.
- 결과 의존 작업은 게이트가 충족되기 전 완료 처리하지 않는다. 도구 접근, 승인, 실행 환경 등 실제 차단 요인은 명시한다.
- 표준 무료 공개 저장소 Runner만 활용한다. 유료 자원 생성 및 불필요한 재실행을 피한다.
- 동일 WSL2 호스트의 기존 작업과 충돌하지 않도록 동시 실행 여부를 확인한다.
- 현재 대화에서 수행 가능한 작업을 진행한다. 별도 지속 실행 기능 없이 대화 종료 후 자동 후속 개발을 약속하지 않는다.

## R02 — CI 종료 판정

- Runtime SHA: `871f2cc1782e0f748bbe5f51acd6afb484281a35`
- Branch: `ci/ros2-executor-lab`
- Run: https://github.com/silverbjin/ROS2_Executor_Lab/actions/runs/48262917393
- Job: 148161042681
- Artifact ID: 16263823149 (25,187 bytes)
- Artifact SHA256: `87a752a8c93f4f3fd109157eb50efcf8b126351dfb17b4de362fb0077b1e96f0`
- CI conclusion: success; exit_code=0
- Artifact created: 2026-12-09 08:43:03 UTC; GitHub expiry: 2026-12-16 08:43:03 UTC
- Environment: Ubuntu 24.04 ROS Jazzy container, Python 3.12.3, rclpy 7.1.13, Fast DDS RMW 8.4.5 installed, Tkinter and Xvfb.
- R01 Run 48262583474: original test file checksum mismatch; failure preserved. R02 restored original bytes.

## 독립 검수

Downloaded artifact SHA256 equals GitHub digest; ZIP integrity test passed. Parsed eight raw CSV files independently: 36 unique trial IDs, no duplicate or missing row relative to the expected counts, 35 ACK and one intended no_spin TIMEOUT. ACK timing values finite, nonnegative, callback-enter latency <= ACK latency (0.01 ms tolerance), AI observed duration >= 2900 ms. Future response success plus independent timer messages in future_gate.log. Unit log 17 tests passed. All CI evidence gates passed. This is CI-scope acceptance only; WSLg is not Xvfb.

| Study | Trials | Result |
|---|---:|---|
| basic | 9 | PASS |
| spin | 4 | PASS; one expected timeout |
| application | 8 | PASS |
| threads | 4 | PASS |
| groups | 4 | PASS |
| work | 2 | PASS |
| process | 2 | PASS |
| gui | 3 | PASS |
| Future service | 1 | PASS |

### Measured STOP-to-ACK latency (ms)

| Basic condition | Raw values | Median | Maximum |
|---|---|---:|---:|
| Single | 2748.320, 2748.767, 2748.151 | 2748.320 | 2748.767 |
| Multi/default | 3524.584, 2857.302, 3030.187 | 3030.187 | 3524.584 |
| Multi/split | 1.025, 0.773, 151.531 | 1.025 | 151.531 |

All three Single and Multi/default trials crossed the virtual boundary; none of the Multi/split trials crossed it. GUI single/default/split (n=1 each): 2741.444 / 2908.784 / 10.982 ms. The 151.531 ms split outlier is preserved, not removed. Sample sizes are small: do not claim hard real-time guarantees. AI is simulated workload, not real inference or actuator control. The 1-thread multi-executor research case emits rclpy's advisory warning; no run failure.

Other one-shot observations: spin_once loop delay 0/0.5 s -> 2748.561/3248.880 ms; split CPU/wait -> 11.148/1.019 ms; separate-process CPU -> 0.687 ms versus split CPU 11.260 ms. These are individual observations, not generalized performance estimates.

## 재개 지점

State: READY_EXECUTOR_OWNER_WSLG_ACCEPTANCE_PREPARATION.
- CI: PASS; do not rerun without a changed source or identified evidence gap.
- Prepare immutable SHA checkout and WSL2/WSLg preflight (ROS Jazzy, Python/Tk, display, available resources).
- Reuse existing CI artifact for lecture examples, marked CI measurements. Keep actual WSL2 GUI and manual demo validation separate.
- On owner host, verify only required scenarios and record actual visual observation; retain any failures. Do not alter other projects or bypass existing permissions.
- Before final user acceptance, verify lecture/lab linkage, student instructions, Notion original scope when access exists, and actual WSL2 results.
- Public source branch is not merged to main; instructor materials are not published by this record.


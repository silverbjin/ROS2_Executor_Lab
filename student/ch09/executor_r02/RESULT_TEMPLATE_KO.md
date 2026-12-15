# CH09 R02 실습 결과
가이드 R03 | 실행 코드 R02 | 각자 실제 결과만 입력
학생: / 날짜: / Ubuntu·ROS 버전: / Domain ID:
결과 폴더 RUN: / Discovery 설정: / 관찰 시간(초): / 발행·부하·제어 설정(초):
기준 Git SHA: / 변경 diff:
빌드 로그: / 순수 Python 테스트 결과:
## Graph
노드 목록, 토픽 목록, echo 3줄, hz 출력:
발행자 종료 후 구독자 관찰:
timer_basic.summary.json의 control_count / sensor_completed / max gap / 종료 코드:
통신 정상 증거와 실행 정상 증거의 차이:
## 실행 조건 (각자 실측, 단위 ms)
| mode | sensor completed | control count | max gap | median gap | sensor windows with control | overlap pairs | worker coalesced | 해석 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| timer | | | | | | | | |
| single | | | | | | | | |
| short | | | | | | | | |
| worker | | | | | | | | |
| default | | | | | | | | |
| split | | | | | | | | |
| reentrant | | | | | | | | |
| student | | | | | | | | |
기록 시작 시각 간격 계산 예:
Single vs Short:
Default vs Split:
Reentrant의 위험:
Worker의 결과 최신성/병합:
worker_start/end 및 fresh/stale 기록 수:
metrics_check.txt 재계산 일치 여부(각 조건):
student의 변경 파일, 동시 실행 제한/허용 설계 근거, split과 비교:
## 상태·서비스
Race/Lock 출력과 설명:
External/Blocking/Async 클라이언트 로그:
제한시간과 교착의 차이:
## 미니 퀴즈 (E31, 10점)
1.
2.
3.
4.
5.
## 실패/미실행 및 복구
PASS/FAIL/NOT_RUN 항목, 오류 로그, 다음 진단:
참조 실측과 내 실측의 측정 경계/조건 차이:
첨부 파일 목록(워크북 LAB05 체크표 참고):

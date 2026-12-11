# 선택 심화 — 로그에서 Executor의 실행 증거 찾기
LAB03 필수 분석은 이미 analyze_lab03.py로 수행합니다. 다음은 빠른 학습자를 위한 추가 설명입니다. 원본 로그를 수정하지 않고 읽기만 합니다.

## 1. 이벤트와 시간
events.jsonl은 한 줄에 하나의 JSON 이벤트입니다. ns(단조 시계 정수), event(이름), tid(스레드 ID), task(작업 번호, 해당 이벤트만)를 확인합니다. 시스템 달력 시간이나 Gazebo sim time과 혼동하지 않습니다.
```bash
head -n 5 "$RUNROOT/lab03/stationary/d07-split/events.jsonl"
python3 "$CH09/exercises/analyze_lab03.py" "$RUNROOT/lab03/stationary"
```
count는 control 이벤트 수, max_gap_ms는 연속 control publish-after 간격의 최대값입니다. windows는 시작/종료가 짝지어진 scan 작업 수, control_overlap은 엄격한 내부에 control이 하나 이상 있는 작업 수, scan_pairs는 양의 시간 길이를 공유하는 scan 작업 쌍 수입니다.

## 2. 숫자로 읽는 연습
가상의 scan 구간 100~600ms 및 control 이벤트 90, 150, 200, 250, 650ms가 있습니다. 150/200/250은 scan 내부이므로 이 구간의 overlap은 1입니다(제어 이벤트 3개라는 뜻이 아님). 최대 연속 gap은 400ms입니다. 실제 시간 단위 ns에서 ms는 1,000,000으로 나눕니다. scan 시작/끝과 동일한 시각은 내부 중첩에 포함하지 않습니다. task 쌍이 없거나 중복되면 분석 실패로 기록합니다.

## 3. Notebook (선택)
기존 Jupyter와 matplotlib 설치 환경이 있을 때만 진행합니다. 수업 중 설치 때문에 필수 실습을 미루지 않습니다.
```bash
cd "$CH09/exercises"
python3 -m jupyter lab LAB03_EXECUTOR_ANALYSIS.ipynb
```
Notebook을 열고 위에서부터 실행합니다. 첫 입력에 실제 RUNROOT/lab03/stationary 절대 경로를 입력합니다. 분석표와 최대 gap 그래프를 관찰합니다. 50ms 점선은 목표이지 보장된 마감 시간이 아닙니다. 설치되지 않으면 CLI 분석만으로 충분합니다. Notebook은 5조건 baseline 전용이며 수정 2조건은 summary.json에서 읽습니다.

## 4. 생각해 볼 질문
- 같은 tid에서 여러 callback이 실행됐다는 것이 동일 그룹에 속한다는 증거인가?
- control_overlap이 증가했어도 50ms 목표를 보장하지 않는 이유는?
- Reentrant의 scan_pairs가 실행마다 다른 이유와 공유 상태 보호 필요성은?
- 실제 로봇에서 평균뿐 아니라 최악 간격, freshness, 종료 상태를 확인해야 하는 이유는?

원본 실측과 가상의 연습 데이터를 구분합니다. 본인 로그와 설명을 함께 제출하며 실제 실행하지 않은 데이터는 NOT_RUN으로 표시합니다.

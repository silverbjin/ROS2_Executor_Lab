# CH12 결과 보고서 및 독립 평가 양식
P11 R01 · 승인된 학생 공개판 (P10 교정 반영) · Ubuntu 24.04 WSL2 / ROS 2 Jazzy. 학생 PC·수동 경로·수업 리허설 NOT_RUN. 출력 예시는 기대값이며 실제 관측은 직접 기록한다.
## 1. 식별
교육용 ID ____ / 날짜 ____ / CH12 ____ / RUNROOT ____ / OS/ROS/RMW ____ / domain/discovery ____ / source_commit ____ / manifest SHA256 S00 ____ S01 ____ S02 ____ (미수령 NOT_RUN). 학생 수정 파일 hash/diff ____; 원본 pin과 내 편집 증거 구분.
## 2. 기본 결과
| 블록 | 기대 | 실제/rc/상태 | 파일 참조/미실행 이유 | 자기 설명 |
|---|---|---|---|---|
| B00 | S00 환경/empty | | | |
| B01 | 패키지 뼈대 | | | |
| B02 | 두 msg build/show | | | |
| B03 | srv build/show | | | |
| B04 | 네 show | | | |
| B05A | rc1 gate/완료 build/READY | | | |
| B05B | 두 Python/negative/cleanup | | | |
| B06 | C++ 선택 또는 필수 복구 | | | |
| B07 | 평가·제출·종료 | | | |
## 3. 상세 관측
| case | 기대 pub/sub/echo | 실제 | count/frame/stamp/내용 | verify rc/status | evidence root |
|---|---|---|---|---|---|
| student-py EMPTY | 3/0/1 | | | | |
| student-py MULTI | 3/0/1 | | | | |
| student-cpp EMPTY 선택 | 3/3/0 | | | | |
| student-cpp MULTI 선택 | 3/3/0 | | | | |
| BAD_COUNT offline | EXPECTED_REJECT rc2 | | | | |
| final empty | rc0 | | | | |
env.json, role start/end, graph_pre/startup/active/post, admission.json/token, publisher trace, echo.stdout/py_sub.jsonl, SHA256SUMS, independent_report, wrapper rc, build/show/gate/diff/hash 경로를 참조. 기대 파일 누락 시 상태 기록. raw case 변경 금지. 
## 4. 독립 5문항 (7분, 각2점)
Q01. 독립 예제로 고정 길이 배열과 가변 길이 배열을 선언하고 의미 차이를 설명하시오.
답: __________________________________
Q02. 공유 인터페이스를 소비자와 분리하는 이유 및 의존 방향을 설명하시오.
답: __________________________________
Q03. Python/C++ 생성 타입이 만들어지는 도구·시점과 실행 시점 차이를 설명하시오.
답: __________________________________
Q04. 평탄 배열 대신 구조화된 항목 배열을 고려하는 이유를 설명하시오.
답: __________________________________
Q05. Header의 시간/좌표계 식별 의미 및 별도 처리할 부분을 설명하시오.
답: __________________________________
총10점, 합격선/가중치 미확정. S47 형성평가와 별개.
## 5. 제출 및 종료 (8분)
실패 블록/창/명령/rc/증거 ____; 예상과 관측 차이 ____; H1/H2/H3 ____; 확인 원인/불확실 ____; 최소 수정 및 새 case ____; 이전 실패 참조 ____; own role end와 final empty graph ____; 잔여 FAIL/HOLD/NOT_RUN/UNKNOWN ____. 실제 본인 증거만 기록. 선택 미수행은 NOT_RUN. 강사 집계 복사 금지.

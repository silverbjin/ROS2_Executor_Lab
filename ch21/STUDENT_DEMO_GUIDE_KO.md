# CH21 학생 데모 가이드 R01
데모 D-01~D-10은 손 계산 재확인→구현→경계→판정·재현 순서로
진행합니다(D-09 시각화는 선택·판정 제외). 각 데모마다 예상값을
먼저 기록하고 `python3 src/check_demos.py --numpy-only` 및
노트북 셀 실행 결과와 대조합니다. 경계 계약(ValueError·eps
스케일 단서·arccos 클립·법선 부호 집합·isclose 판정)을
데모마다 명세합니다.

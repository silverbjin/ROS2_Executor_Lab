# LV2-D05 FK 실습

9강 FK 이론과 13강 동차변환 체인 구현을 연결하는 하루 실습이다.

## 규약

- 길이 단위는 m, 각도 단위는 rad이다.
- `T_AB`는 B 좌표계의 점을 A 좌표계로 표현하는 변환이다.
- standard DH를 사용한다.
- 판정 모델은 링크 길이 `L1=0.30m`, `L2=0.25m`인 평면 2링크 팔이다.
- RM-X52-TNM은 관찰·강사 시연 장비이며 이 실습의 판정 장비가 아니다.

## 준비

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Windows에서는 가상환경 활성화 명령이 다르다. 강사 안내에 따라 같은 패키지를 설치한다.

## TODO 순서

1. `src/transforms.py`의 TODO 1~3
2. `src/fk.py`의 TODO 4
3. `src/visualize.py`의 TODO 5~6

각 TODO에는 기본 힌트와 관련 슬라이드 ID(TODO 1=S16, TODO 2=S18, TODO 3=S29, TODO 4=S35, TODO 5=S43, TODO 6=S45)가 적혀 있다. 정답 코드나 판정 수치는 들어 있지 않다.

## 점검

```bash
python -m pytest -q
python -m src.visualize --output-dir outputs --theta1-deg 20 --theta2-deg -35
```

생성되는 그림은 `outputs/arm_pose.png`와 `outputs/workspace.png`다.

## 제출

- `src/`
- `tests/` 실행 로그
- 자세 그림과 작업공간 그림
- `report_template.md`를 복사해 작성한 `report.md`

노트북 `notebooks/fk_exploration.ipynb`는 선택 탐색 도구이며 판정에 사용하지 않는다.

# 미니 프로젝트 스타터 — 카메라가 본 물체는 로봇 기준으로 어디에, 어떤 자세로 있는가?

5인 1팀(테크 리드 1·구현 리드 2·데이터/검증 담당 2), 2일 수행. CH17~CH20 내용을 실제 코드로 구현한다.

## 구조
- `notebooks/25_pipeline.ipynb` 마일스톤 1, `26_interpolation.ipynb` 마일스톤 2, `27_pose_estimation.ipynb` 마일스톤 3
- `src/rotation.py`, `src/transform.py` 제공 완성 모듈. `src/pose_pipeline.py`, `src/interpolation.py`, `src/estimation.py` 팀 구현(TODO)
- `tests/` 제공 테스트. 팀 테스트를 추가하라.

## 실행
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
jupyter lab
```
노트북은 프로젝트 루트에서 실행한다. SciPy가 없으면 대조 셀은 건너뛰고 그 사실을 기록한다.

## 게이트와 제출
게이트 0 환경, 1 왕복 오차, 2 SLERP 단위성·최단 경로, 3 경유점·경계 조건, 4 det=1·회전 오차, 5 오차 그래프·한계 문장, 최종 Restart & Run All·pytest. 제출물: 노트북 3종(출력 포함), src, tests, requirements, 애니메이션, 발표 자료, 팀 로그.

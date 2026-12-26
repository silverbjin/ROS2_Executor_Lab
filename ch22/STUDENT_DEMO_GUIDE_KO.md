# CH22 학생 데모 가이드 R01
데모 D-01~D-11은 손 계산 재확인→구현→경계→판정·재현 순서로
진행합니다(D-09 시각화는 선택·판정 제외, D-10 로드리게스는
선택·scipy는 해설 한정). 각 데모마다 예상값을 먼저 기록하고
`python3 src/check_demos.py --numpy-only`, 노트북 셀 실행,
pytest 결과와 대조합니다.
- D-01 축별 회전·규약·앵커, D-02 합성 순서·오일러 표기,
  D-03 역회전·det·SO(3), D-04 누적 오차 정량화,
  D-05 Gram-Schmidt 재직교화, D-06 모듈 분리·import 경로,
  D-07 pytest 성질 테스트와 맹점, D-08 앵커·학생 작성 테스트,
  D-09 (선택) 3D 시각화, D-10 (선택·해설) 로드리게스·scipy,
  D-11 재현·제출(Restart & Run All)
규약·경계 계약(능동 열벡터 R@p·오른손 규칙·합성은 오른쪽 먼저 적용·오일러 ZYX, 스칼라 각도 계약(배열·NaN·inf는 ValueError, 비수치는 TypeError), 직교+det 결합 판정(det·직교 단독 금지), 재직교화 임계값 1e-12와 오차 노름 기록, Gram-Schmidt 퇴화 가드·det 부호 보존, isclose/allclose 판정(배열 == 판정 금지), pytest skip은 PASS가 아님)을 데모마다 명세합니다.

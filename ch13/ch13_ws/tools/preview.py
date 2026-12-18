"""수업 전 예측용 계산기. ROS/DDS 통신이나 시간 흐름을 재현하지 않는다."""
import sys
from pathlib import Path

src = Path(__file__).resolve().parents[1] / 'src'
for package in ('ch13_basic', 'ch13_state', 'ch13_watchdog'):
    sys.path.insert(0, str(src / package))

from ch13_basic.rules import Profile, compatible
from ch13_state.rules import late_join_receives, queue_model
from ch13_watchdog.rules import RECOMMENDED, deadline_missed

print('계산 모형 / 실제 발행 및 수신 없음')
print('[호환성] 발행자 -> 구독자')
for pub_rel in ('best_effort', 'reliable'):
    for sub_rel in ('best_effort', 'reliable'):
        ok, reason = compatible(Profile(pub_rel), Profile(sub_rel))
        print(f'  {pub_rel} -> {sub_rel}: {"연결" if ok else "연결 안 됨"} ({reason})')
for pub_dur in ('volatile', 'transient_local'):
    for sub_dur in ('volatile', 'transient_local'):
        ok, reason = compatible(Profile('reliable', pub_dur),
                                Profile('reliable', sub_dur))
        print(f'  durability {pub_dur} -> {sub_dur}: '
              f'{"연결" if ok else "연결 안 됨"} ({reason})')
print('[늦은 접속] 발행 뒤 접속한 구독자')
for pub_dur in ('volatile', 'transient_local'):
    for sub_dur in ('volatile', 'transient_local'):
        got = late_join_receives(pub_dur, sub_dur)
        print(f'  pub={pub_dur} sub={sub_dur}: {"이전 메시지 수신" if got else "수신 없음"}')
kept, dropped = queue_model([1, 2, 3, 4, 5], depth=2)
print(f'[큐] KeepLast depth=2에 5건 도착: 남음={kept} 버림={dropped}')
print('[설계표]')
for topic, (reliability, durability, depth, _why) in RECOMMENDED.items():
    print(f'  {topic}: {reliability}, {durability}, depth={depth}')
print(f'[deadline] 마지막 수신 0.0s, 지금 0.4s: missed={deadline_missed(0.0, 0.4)}')
print(f'[deadline] 마지막 수신 0.0s, 지금 0.6s: missed={deadline_missed(0.0, 0.6)}')

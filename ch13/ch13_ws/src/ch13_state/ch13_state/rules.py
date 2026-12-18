"""늦은 접속과 큐 오버플로 판정 규칙. ROS 없이도 시험할 수 있다.

Transient Local은 발행자가 보관한 메시지를 늦게 온 구독자에게 건네는
약속이다. 양쪽이 모두 그 약속을 해야 실제로 전달된다.
"""

# 지도 상태처럼 한 번 발행되고 잘 안 바뀌는 데이터의 기본 설정.
STATE_RELIABILITY = 'reliable'
STATE_DURABILITY = 'transient_local'
STATE_DEPTH = 1
MAP_STATE_TEXT = 'map_state version=1 rooms=3'


def late_join_receives(pub_durability, sub_durability, depth=STATE_DEPTH,
                       published_before_join=True):
    """구독자가 발행 뒤에 접속했을 때 이전 메시지를 받는지 판정한다.

    보관 깊이가 0이면 발행자가 남겨 둘 메시지가 없으므로 받을 수 없다.
    """
    if not published_before_join:
        return False
    return (pub_durability == 'transient_local'
            and sub_durability == 'transient_local'
            and depth >= 1)


def queue_model(messages, depth, history='keep_last'):
    """(남는 메시지 목록, 버려진 개수)를 돌려준다.

    KeepLast는 큐가 가득 차면 가장 오래된 것부터 버린다. depth를 키우면
    덜 버리지만, 그만큼 오래된 값을 처리하게 될 수 있다.
    """
    items = list(messages)
    if history == 'keep_all':
        return items, 0
    if history != 'keep_last':
        raise ValueError(f'unknown history: {history}')
    if depth < 1:
        raise ValueError('depth must be at least 1')
    kept = items[-depth:]
    return kept, len(items) - len(kept)

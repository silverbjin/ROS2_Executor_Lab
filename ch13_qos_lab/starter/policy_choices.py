"""학생 TODO: 아래 세 정책 반환값만 결정한다. 미선택은 실행 성공이 아니다."""
def reliability_request(offer, task_context):
    raise NotImplementedError('TODO-R1: 구독 요청 Reliability 선택')

def durability_offer(task_context):
    raise NotImplementedError('TODO-D2: 발행 제공 Durability 선택')

def durability_request(offer, task_context):
    raise NotImplementedError('TODO-D3: 구독 요청 Durability 선택')

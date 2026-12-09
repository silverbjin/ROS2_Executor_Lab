"""Pure trial state and statistics; no ROS dependency. All times are monotonic seconds."""
from dataclasses import dataclass, field
import math
import uuid


def p95(xs):
    return sorted(xs)[math.ceil(.95 * len(xs))-1] if xs else None

@dataclass
class Trial:
    created: float
    timeout: float = 15.0
    trial: str = field(default_factory=lambda: uuid.uuid4().hex)
    busy: float | None = None
    requested: float | None = None
    ack: float | None = None
    callback_enter: float | None = None
    done: float | None = None
    mode: str = '?'
    work: str = '?'
    threads: int | None = None
    delay: float | None = None
    error: str = ''
    error_at: float | None = None
    worker_cpu_ms: float | None = None
    ai_cpu_ms: float | None = None
    periods: dict = field(default_factory=lambda: {'control': [], 'sensor': []})
    def receive(self, data, now):
        if data.get('event') == 'periodic':
            if self.busy is not None and not self.finished(now):
                k = data.get('kind')
                if k in self.periods and data.get('interval_ms') is not None:
                    self.periods[k].append(float(data['interval_ms']))
            return
        if data.get('trial') != self.trial or self.finished(now):
            return
        event = data.get('event')
        if event == 'busy' and self.busy is None:
            self.busy = now
            self.mode = data.get('mode', '?')
            self.work = data.get('work', '?')
            self.threads = data.get('threads')
            self.delay = data.get('delay')
        elif event == 'ack' and self.requested is not None and self.ack is None:
            self.ack = now
            self.callback_enter = data.get('entered')
        elif event == 'done':
            self.done = now
            self.worker_cpu_ms = data.get('worker_cpu_ms')
            self.ai_cpu_ms = data.get('ai_cpu_ms')
        elif event == 'error':
            self.error = data.get('reason', 'worker error')
            self.error_at = now
    def stop_due(self, now):
        return self.busy is not None and self.requested is None and now >= self.busy + .25 and not self.finished(now)
    def finished(self, now):
        return bool(self.error or (self.ack is not None and self.done is not None) or now >= self.created + self.timeout)
    def result(self, now):
        if self.error: return 'ERROR'
        if self.ack is not None and self.done is not None: return 'ACK'
        if now >= self.created + self.timeout: return 'TIMEOUT'
        return 'RUNNING'
    def motion(self, now):
        if self.busy is None: return 0.0
        end = self.ack if self.ack is not None else min(now, self.created+self.timeout, self.error_at if self.error_at is not None else now)
        return min(690.0, max(0.0, (end-self.busy)*220))
    def row(self, now):
        def ms(a,b): return round((b-a)*1000, 3) if a is not None and b is not None else ''
        row = dict(trial=self.trial, mode=self.mode, work=self.work, threads=self.threads, delay_s=self.delay,
                   result=self.result(now), stop_to_ack_ms=ms(self.requested,self.ack),
                   stop_to_callback_ms=ms(self.requested,self.callback_enter),
                   ai_observed_ms=ms(self.busy,self.done), virtual_travel_px=round(self.motion(now),1),
                   boundary_crossed=int(120+self.motion(now)>=500), error=self.error,
                   worker_cpu_ms=self.worker_cpu_ms, ai_cpu_ms=self.ai_cpu_ms)
        for k, xs in self.periods.items():
            row[k+'_samples'] = len(xs)
            row[k+'_p95_ms'] = round(p95(xs),3) if xs else ''
            row[k+'_max_ms'] = round(max(xs),3) if xs else ''
        return row

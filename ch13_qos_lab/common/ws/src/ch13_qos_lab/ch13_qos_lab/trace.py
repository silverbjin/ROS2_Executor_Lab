"""Append-only events with per-process identity and monotonic time."""
import json
import os
import re
import time
from pathlib import Path

def ticks(pid):
    # /proc stat comm may contain spaces/parentheses; starttime is field 22.
    return int(Path(f'/proc/{pid}/stat').read_text().rsplit(')', 1)[1].split()[19])

def guard(namespace, name, topic):
    if not re.fullmatch(r'/ch13/r_[a-f0-9]{32}/c_d0[123]_[a-z]+', namespace):
        raise ValueError('not a CH13 run namespace')
    if name not in ('publisher', 'subscriber', 'graph', 'supervisor'):
        raise ValueError('unexpected role')
    if topic not in (namespace + '/seq', namespace + '/scan'):
        raise ValueError('unsafe topic')

class Trace:
    def __init__(self, path, run_id, case_id, epoch, actor, process_uuid):
        self.file = Path(path).open('x', encoding='utf-8', buffering=1)
        self.meta = dict(schema_version=1, run_id=run_id, case_id=case_id, epoch=epoch,
                         actor=actor, process_uuid=process_uuid, pid=os.getpid(),
                         start_ticks=ticks(os.getpid()))
        self.index = 0

    def emit(self, event, **fields):
        self.index += 1
        record = dict(self.meta, local_event_index=self.index, mono_ns=time.monotonic_ns(),
                      event=event, fields=fields)
        self.file.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + '\n')
        self.file.flush()
        return record

    def close(self):
        self.file.flush()
        os.fsync(self.file.fileno())
        self.file.close()

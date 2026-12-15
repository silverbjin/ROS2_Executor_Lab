"""EX08-09: deterministic lost-update experiment, pure Python threads."""
import argparse
import json
import threading

def trial(locked):
    state = [(0,0)]
    lock = threading.Lock()
    barrier = threading.Barrier(2, timeout=2)
    def update():
        if locked:
            with lock:
                n, total = state[0]
                state[0] = (n+1,total+10)
        else:
            n, total = state[0]
            barrier.wait()
            state[0] = (n+1,total+10)
    threads = [threading.Thread(target=update) for _ in range(2)]
    for t in threads: t.start()
    for t in threads: t.join(timeout=3)
    if any(t.is_alive() for t in threads):
        raise RuntimeError('thread did not finish')
    return state[0]

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--mode',choices=['race','lock'],default='race')
    a=p.parse_args()
    result=trial(a.mode=='lock')
    print(json.dumps({'mode':a.mode,'state':result}))
    if result != ((2,20) if a.mode=='lock' else (1,10)):
        raise SystemExit('unexpected result')

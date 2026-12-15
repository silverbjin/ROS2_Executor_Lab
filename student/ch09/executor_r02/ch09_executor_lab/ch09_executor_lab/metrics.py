"""Pure Python measurement: no ROS imports."""
from statistics import median

def summarize(events):
    starts = sorted(t for name, t, _, _ in events if name == 'control_start')
    gaps = [(b-a)/1e6 for a,b in zip(starts, starts[1:])]
    began = {i:t for name,t,i,_ in events if name == 'sensor_start'}
    ended = {i:t for name,t,i,_ in events if name == 'sensor_end'}
    windows = [(t, ended[i]) for i,t in began.items() if i in ended]
    pairs = sum(max(a,c)<min(b,d) for k,(a,b) in enumerate(windows)
                for c,d in windows[k+1:])
    return dict(control_count=len(starts), sensor_completed=len(windows),
                max_control_gap_ms=max(gaps) if gaps else None,
                median_control_gap_ms=median(gaps) if gaps else None,
                sensor_windows_with_control=sum(any(a<t<b for t in starts) for a,b in windows),
                sensor_overlap_pairs=pairs)

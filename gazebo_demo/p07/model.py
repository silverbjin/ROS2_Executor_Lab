"""Deterministic contracts used by D03 and D10."""
import math
SCAN_TTL=.35
ODOM_TTL=.35
SPEED=.08
def safe_speed(now,scan,odom_at,limit=1.05,speed=SPEED):
    if scan is None or odom_at is None:return 0.
    d,t=scan
    if not all(math.isfinite(x) for x in (now,d,t,odom_at,limit,speed)):return 0.
    if not 0<=now-t<=SCAN_TTL or not 0<=now-odom_at<=ODOM_TTL or d<=limit:return 0.
    return min(SPEED,max(0.,speed))
def mean_sample(data,step=97):
    if not data or step<=0:raise ValueError("empty image or invalid sampling")
    sample=data[::step]
    return sum(sample)/len(sample)

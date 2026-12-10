"""P08 simulation-only geometry, state and guard contracts. SI units."""
from dataclasses import dataclass
import math
HOME=(-1.65,0.)
TABLES={"T01":(-1.05,1.35),"T02":(-1.05,-1.35)}
# Conservative swept radius including lidar offset; collision footprint <.24m.
TURN_CLEAR=.40
FRONT_CLEAR=.95
MAX_V=.08
MAX_W=.55
SCAN_TTL=ODOM_TTL=.35
ORDER_TTL=.6
IMAGE_TTL=1.
POSE_TOL=.035
YAW_TOL=.045
def wrap(a):return math.atan2(math.sin(a),math.cos(a))
def route(table):
    x,y=TABLES[table]
    return ((x-HOME[0],y-HOME[1]),(0.,0.))
def clearance_box(x,y,box):
    cx,cy,hx,hy=box
    return math.hypot(max(abs(x-cx)-hx,0),max(abs(y-cy)-hy,0))
BOXES=((1.4,0,.1,.4),(.5,1.35,.4,.325),(.5,-1.35,.4,.325))
def route_clearance(table):
    dest=TABLES[table]
    return min(clearance_box(HOME[0]+(dest[0]-HOME[0])*i/1000,HOME[1]+(dest[1]-HOME[1])*i/1000,b) for i in range(1001) for b in BOXES)
def scan_clearances(ranges,angle_min,increment,lo,hi):
    # Positive infinity is a valid no-return observation, not a zero-distance hit.
    # Require complete finite/positive-inf coverage; reject NaN, negative inf, out-of-range values.
    if len(ranges)<300 or not all(math.isfinite(x) for x in (angle_min,increment,lo,hi)) or increment<=0 or hi<FRONT_CLEAR or abs(len(ranges)*increment-2*math.pi)>.12:return None
    vals=[];front=[]
    for i,r in enumerate(ranges):
        if r==math.inf:r=hi
        if not math.isfinite(r) or not lo<=r<=hi:return None
        vals.append(r)
        if abs(wrap(angle_min+i*increment))<=math.radians(18):front.append(r)
    return (min(front),min(vals)) if front else None
@dataclass(frozen=True)
class Snapshot:
    pose:tuple|None=None
    odom_at:float|None=None
    scan:tuple|None=None
    scan_at:float|None=None
    image_at:float|None=None
    order_at:float|None=None
def fresh(now,at,ttl):
    return at is not None and math.isfinite(at) and 0<=now-at<=ttl
def guard(now,s,v,w):
    for reason,at,ttl in (("odom_stale",s.odom_at,ODOM_TTL),("scan_stale",s.scan_at,SCAN_TTL),("image_stale",s.image_at,IMAGE_TTL),("order_stale",s.order_at,ORDER_TTL)):
        if not fresh(now,at,ttl):return reason
    if s.pose is None or s.scan is None or not all(math.isfinite(x) for x in (*s.pose,*s.scan)):return "invalid_sensor"
    if s.scan[1]<=TURN_CLEAR:return "footprint_clearance"
    if v>0 and s.scan[0]<=FRONT_CLEAR:return "front_clearance"
    if abs(v)>MAX_V or abs(w)>MAX_W:return "speed_limit"
    return None
def command(pose,target,heading=None):
    x,y,yaw,*_=pose
    dx,dy=target[0]-x,target[1]-y
    d=math.hypot(dx,dy)
    if d<=POSE_TOL:
        e=wrap(heading-yaw) if heading is not None else 0.
        return (0.,0.,True) if abs(e)<=YAW_TOL else (0.,max(-MAX_W,min(MAX_W,2*e)),False)
    e=wrap(math.atan2(dy,dx)-yaw)
    w=max(-MAX_W,min(MAX_W,2*e))
    if abs(e)>.12:return 0.,w,False
    return min(MAX_V,max(.025,.8*d)),w,False

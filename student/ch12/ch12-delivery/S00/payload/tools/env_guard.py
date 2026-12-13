"""Schema-independent guard; never changes system settings."""
import os, re
from pathlib import Path
TOPIC='/ch12/lesson/obstacles'
NS='/ch12/lesson'
TYPE='my_interfaces/msg/ObstacleArray'
CONFLICTS=('ROS_STATIC_PEERS','ROS_LOCALHOST_ONLY','ROS_DISCOVERY_SERVER','FASTDDS_DEFAULT_PROFILES_FILE','FASTRTPS_DEFAULT_PROFILES_FILE','CYCLONEDDS_URI','RMW_FASTRTPS_USE_QOS_FROM_XML','ROS_SECURITY_ENABLE','ROS_SECURITY_STRATEGY','ROS_SECURITY_KEYSTORE','ROS_SECURITY_ENCLAVE_OVERRIDE')
def check_env():
    if (os.getenv('ROS_DISTRO'),os.getenv('ROS_DOMAIN_ID'),os.getenv('ROS_AUTOMATIC_DISCOVERY_RANGE'))!=('jazzy','96','LOCALHOST'):
        raise ValueError('DENIED environment')
    if any(os.getenv(k) for k in CONFLICTS): raise ValueError('DENIED middleware override')
    import rclpy
    rmw=rclpy.get_rmw_implementation_identifier()
    if rmw not in ('rmw_fastrtps_cpp','rmw_fastrtps_dynamic_cpp','rmw_cyclonedds_cpp'):
        raise ValueError('DENIED unsupported RMW '+rmw)
    return rmw
def start_ticks(pid):
    return int(Path('/proc',str(pid),'stat').read_text().rsplit(')',1)[1].split()[19])
def identity_alive(pid,ticks):
    try: return start_ticks(pid)==ticks
    except (FileNotFoundError,ProcessLookupError): return False
def run_fields():
    d={k:os.environ[k] for k in ('CH12_RUN_ID','CH12_SOURCE_SHA','CH12_FIXTURE')}
    if not re.fullmatch(r'[a-zA-Z0-9_-]+',d['CH12_RUN_ID']) or not re.fullmatch('[a-f0-9]{40}',d['CH12_SOURCE_SHA']) or d['CH12_FIXTURE'] not in ('EMPTY','MULTI'): raise ValueError('DENIED run identity')
    return dict(run_id=d['CH12_RUN_ID'],source_sha=d['CH12_SOURCE_SHA'],case=d['CH12_FIXTURE'])

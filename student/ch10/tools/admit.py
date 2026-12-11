"""One-shot graph admission. Run only before starting any lesson process."""
import os,time,rclpy
from rclpy.node import Node
def main():
    if os.getenv('ROS_DOMAIN_ID')!='94' or os.getenv('ROS_AUTOMATIC_DISCOVERY_RANGE')!='LOCALHOST' or any(os.getenv(k) for k in ('ROS_LOCALHOST_ONLY','ROS_STATIC_PEERS')):
        raise SystemExit('DENIED: use dedicated domain94 and LOCALHOST')
    rclpy.init()
    n=Node('ch10_admission_probe',enable_rosout=False)
    try:
        time.sleep(2)
        others=[x for x in n.get_node_names_and_namespaces() if x[0]!=n.get_name()]
        if others or n.count_publishers('/cmd_vel') or n.count_subscribers('/cmd_vel'):
            raise SystemExit('DENIED: domain occupied; do not stop other workloads')
        print('ADMITTED: empty graph observed; exclusive use still required')
    finally:
        n.destroy_node()
        rclpy.try_shutdown()
if __name__=='__main__':main()

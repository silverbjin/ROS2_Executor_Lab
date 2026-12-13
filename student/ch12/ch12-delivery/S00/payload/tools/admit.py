"""Graph readback, adapted from Ch11 admission. No termination operations."""
import argparse,json,time,sys
from pathlib import Path
from env_guard import check_env,NS,TOPIC,TYPE,identity_alive
PROBE=NS+'/admission_probe'
ROLES={'py_pub':NS+'/obstacle_publisher','cpp_pub':NS+'/obstacle_publisher_cpp','py_sub':NS+'/obstacle_subscriber'}
TOPICS={'/rosout':'rcl_interfaces/msg/Log','/parameter_events':'rcl_interfaces/msg/ParameterEvent',TOPIC:TYPE}
SERVICES={'describe_parameters':'rcl_interfaces/srv/DescribeParameters','get_parameter_types':'rcl_interfaces/srv/GetParameterTypes','get_parameters':'rcl_interfaces/srv/GetParameters','list_parameters':'rcl_interfaces/srv/ListParameters','set_parameters':'rcl_interfaces/srv/SetParameters','set_parameters_atomically':'rcl_interfaces/srv/SetParametersAtomically','get_type_description':'type_description_interfaces/srv/GetTypeDescription'}
def fq(n,ns): return ns.rstrip('/')+'/'+n
def allowed_roles(root,live=False):
    result={}
    for p in Path(root).glob('role-*.start.json'):
        row=json.loads(p.read_text()); role=row['role']
        if live and not identity_alive(row['pid'],row['start_ticks']): continue
        if role=='echo': result[role]='/_ros2cli_'+str(row['pid'])
        else: result[role]=ROLES[role]
    return result
def snapshot(node):
    from rclpy.action.graph import get_action_names_and_types
    names=sorted(fq(n,ns) for n,ns in node.get_node_names_and_namespaces())
    topics=sorted([[n,sorted(t)] for n,t in node.get_topic_names_and_types()])
    services=sorted([[n,sorted(t)] for n,t in node.get_service_names_and_types()])
    endpoints=[]
    for name,_ in topics:
        for kind,infos in [('pub',node.get_publishers_info_by_topic(name)),('sub',node.get_subscriptions_info_by_topic(name))]:
            for e in infos:
                endpoints.append(dict(topic=name,kind=kind,node=fq(e.node_name,e.node_namespace),type=e.topic_type,qos=dict(reliability=e.qos_profile.reliability.name,durability=e.qos_profile.durability.name,history=e.qos_profile.history.name,depth=e.qos_profile.depth)))
    return dict(monotonic_ns=time.monotonic_ns(),nodes=names,topics=topics,services=services,actions=get_action_names_and_types(node),endpoints=endpoints)
def safe(s,roles,empty=False):
    names=s['nodes']; allowed={PROBE,*roles.values()}
    if len(names)!=len(set(names)) or any(n not in allowed for n in names): raise ValueError('UNKNOWN_NODE '+str(names))
    for name,types in s['topics']:
        if name.endswith('/cmd_vel') or name not in TOPICS or types!=[TOPICS[name]] or (empty and name==TOPIC): raise ValueError('UNKNOWN_TOPIC '+name)
    if s['actions']: raise ValueError('UNKNOWN_ACTION')
    for name,types in s['services']:
        owner,_,suffix=name.rpartition('/')
        if owner not in allowed or suffix not in SERVICES or types!=[SERVICES[suffix]]: raise ValueError('UNKNOWN_SERVICE '+name)
    for e in s['endpoints']:
        if e['node'] not in allowed or e['topic'] not in TOPICS or e['type']!=TOPICS[e['topic']]: raise ValueError('UNKNOWN_ENDPOINT '+repr(e))
        if e['topic']==TOPIC:
            expected={roles.get('py_pub'):'pub',roles.get('cpp_pub'):'pub',roles.get('py_sub'):'sub',roles.get('echo'):'sub'}
            if empty or expected.get(e['node'])!=e['kind']: raise ValueError('ENDPOINT_DIRECTION')
            q=e['qos']
            if q['reliability']!='RELIABLE' or q['durability']!='VOLATILE':raise ValueError('ENDPOINT_QOS '+repr(e))
UNKNOWN_DDS='_NODE_NAMESPACE_UNKNOWN_/_NODE_NAME_UNKNOWN_'
def startup_ready(s,roles):
    # Exact RMW placeholder is unresolved, never an admitted endpoint.
    pending=[e for e in s['endpoints'] if e['node']==UNKNOWN_DDS]
    for e in pending:
        if e['topic'] not in TOPICS or e['type']!=TOPICS[e['topic']] or e['kind'] not in ('pub','sub'):
            raise ValueError('UNSAFE_UNRESOLVED_ENDPOINT '+repr(e))
        if e['topic']==TOPIC and (e['qos']['reliability']!='RELIABLE' or e['qos']['durability']!='VOLATILE'):
            raise ValueError('UNSAFE_UNRESOLVED_QOS')
    known=dict(s,endpoints=[e for e in s['endpoints'] if e['node']!=UNKNOWN_DDS])
    safe(known,roles)
    required={(name,'pub' if role in ('py_pub','cpp_pub') else 'sub') for role,name in roles.items()}
    observed={(e['node'],e['kind']) for e in known['endpoints'] if e['topic']==TOPIC}
    return not pending and required==observed and set(roles.values())<=set(s['nodes'])
def probe():
    import rclpy
    from rclpy.node import Node
    check_env();rclpy.init(args=[])
    return Node('admission_probe',namespace=NS,enable_rosout=False,start_parameter_services=False)
def capture(node,roles,empty=False,seconds=2.):
    import rclpy
    rows=[]; deadline=time.monotonic()+seconds
    while time.monotonic()<deadline:
        rclpy.spin_once(node,timeout_sec=.05)
        s=snapshot(node);safe(s,roles,empty);rows.append(s);time.sleep(.15)
    return rows
def main():
    a=argparse.ArgumentParser();a.add_argument('--phase',choices=['empty','active'],required=True);a.add_argument('--run-root');x=a.parse_args()
    import rclpy
    n=None
    try:
        n=probe();time.sleep(2)
        roles={} if x.phase=='empty' else allowed_roles(x.run_root,live=True)
        print(json.dumps(capture(n,roles,x.phase=='empty')));return 0
    except Exception as e: print('DENIED',e,file=sys.stderr);return 2
    finally:
        if n:n.destroy_node()
        rclpy.try_shutdown()
if __name__=='__main__':sys.exit(main())

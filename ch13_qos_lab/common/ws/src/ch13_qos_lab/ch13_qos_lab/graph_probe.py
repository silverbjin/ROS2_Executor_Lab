"""Graph-only observer: never subscribes to the target topic."""
import sys
from .worker import Controlled, parser, serve, qos_dict

class GraphProbe(Controlled):
    def snapshot(self):
        items = []
        for kind, getter in [('publisher',self.get_publishers_info_by_topic),
                             ('subscriber',self.get_subscriptions_info_by_topic)]:
            for e in getter(self.topic):
                items.append(dict(kind=kind, resolved_name=self.topic, node_name=e.node_name,
                                  namespace=e.node_namespace, type=e.topic_type,
                                  gid=bytes(e.endpoint_gid).hex(), qos=qos_dict(e.qos_profile)))
        s = dict(endpoints=items, nodes=[list(x) for x in self.get_node_names_and_namespaces()],
                 topics=[list(x) for x in self.get_topic_names_and_types()])
        self.trace.emit('endpoint_snapshot', **s)
        return s

def main():
    a = parser().parse_args()
    if a.actor != 'graph':
        raise ValueError('graph role required')
    return serve(a,GraphProbe)

if __name__ == '__main__':
    sys.exit(main())

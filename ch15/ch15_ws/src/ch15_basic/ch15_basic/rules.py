"""ROS-independent rules for CH15 (unit-testable without rclpy)."""

def absolute_topic(namespace, topic):
    """Return the absolute topic name for a relative topic in a namespace."""
    topic = topic.lstrip("/")
    ns = (namespace or "").strip("/")
    return f"/{ns}/{topic}" if ns else f"/{topic}"

def publish_allowed(state):
    """Lifecycle publisher may publish only in the active state."""
    return state == "active"

def valid_transition(state, transition):
    table = {
        ("unconfigured", "configure"): "inactive",
        ("inactive", "activate"): "active",
        ("active", "deactivate"): "inactive",
        ("inactive", "cleanup"): "unconfigured",
        ("unconfigured", "shutdown"): "finalized",
        ("inactive", "shutdown"): "finalized",
        ("active", "shutdown"): "finalized",
    }
    return table.get((state, transition))

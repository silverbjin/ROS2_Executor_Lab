"""LAB07 automated evidence: actual rosbag2 CLI, installed node, input-only replay."""
import math
import os
from pathlib import Path
import signal
import subprocess
import time
import uuid

import rclpy
from std_msgs.msg import Float64

out = Path("runs/bag_qa").resolve()
out.mkdir(parents=True, exist_ok=True)
ns = "/ch16_bag_" + uuid.uuid4().hex[:12]
speed, distance = ns + "/speed", ns + "/stop_distance"
bag = out / "recorded"
procs = []
logs = []

def start(name, args):
    log = (out / (name + ".log")).open("w")
    logs.append(log)
    p = subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    procs.append(p)
    return p

def stop(p):
    if p.poll() is None:
        os.killpg(p.pid, signal.SIGINT)
        try:
            p.wait(timeout=15)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()
            raise RuntimeError("process did not stop cleanly")

def wait(predicate, seconds, label):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        rclpy.spin_once(probe, timeout_sec=.1)
        if predicate():
            return
    raise AssertionError(label)

rclpy.init()
probe = rclpy.create_node("bag_qa_probe")
received = []
pub = probe.create_publisher(Float64, speed, 10)
sub = probe.create_subscription(Float64, distance, lambda msg: received.append(msg.data), 10)
expected = [4/3, 1/3, 3.0]
try:
    node = start("node", ["ros2", "run", "ch16_safety", "safety_node", "--ros-args", "-r", "__ns:="+ns])
    wait(lambda: pub.get_subscription_count() >= 1 and sub.get_publisher_count() >= 1, 20, "NODE_DISCOVERY")
    rec = start("record", ["ros2", "bag", "record", "-s", "mcap", "-o", str(bag), speed, distance])
    wait(lambda: pub.get_subscription_count() >= 2 and probe.count_subscribers(distance) >= 2, 25, "RECORDER_DISCOVERY")
    for v, exp in zip([2., 1., 3.], expected):
        n = len(received)
        pub.publish(Float64(data=v))
        wait(lambda: len(received)>n, 5, "LIVE_OUTPUT")
        assert math.isclose(received[-1], exp, abs_tol=1e-6), received
        time.sleep(.4)
    stop(rec)
    assert (bag / "metadata.yaml").is_file()
    info = subprocess.run(["ros2", "bag", "info", str(bag)], check=True, capture_output=True, text=True)
    (out/"bag_info.txt").write_text(info.stdout)
    print(info.stdout, flush=True)
    import yaml
    metadata = yaml.safe_load((bag / "metadata.yaml").read_text())["rosbag2_bagfile_information"]
    counts = {x["topic_metadata"]["name"]: x["message_count"] for x in metadata["topics_with_message_count"]}
    assert counts == {speed: 3, distance: 3}, counts
    probe.destroy_publisher(pub)
    received.clear()
    play = start("play", ["ros2", "bag", "play", str(bag), "--topics", speed, "--delay", "3"])
    wait(lambda: len(received) >= 3 or play.poll() not in (None, 0), 30, "REPLAY_OUTPUT")
    assert play.wait(timeout=15) == 0
    assert len(received) == 3 and all(math.isclose(a,b,abs_tol=1e-6) for a,b in zip(received,expected)), received
    print(f"PASS LAB07 bag topics={counts}; replay outputs={received}", flush=True)
finally:
    for p in reversed(procs):
        stop(p)
    probe.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()
    for log in logs:
        log.close()

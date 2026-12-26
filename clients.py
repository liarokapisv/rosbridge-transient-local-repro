"""Subscribes three rosbridge clients one after another, and then a plain ROS 2 node."""

import asyncio
import json
import time

import rclpy
from rclpy.qos import DurabilityPolicy, QoSProfile
from std_msgs.msg import String
from tornado.websocket import websocket_connect

TOPICS = ["/one_publisher", "/three_publishers"]


async def rosbridge_client(received):
    ws = await websocket_connect("ws://rosbridge:9090")
    for topic in TOPICS:
        await ws.write_message(json.dumps({"op": "subscribe", "topic": topic}))
    while True:
        message = json.loads(await ws.read_message())
        if message["op"] == "publish":
            received[message["topic"]].append(message["msg"]["data"])


async def rosbridge_clients():
    results = []
    tasks = []
    for _ in range(3):
        received = {topic: [] for topic in TOPICS}
        results.append(received)
        # The earlier clients stay connected.
        tasks.append(asyncio.create_task(rosbridge_client(received)))
        await asyncio.sleep(2)
    for task in tasks:
        if task.done():
            task.result()  # raises if the client failed
    return results


def ros_subscriber():
    received = {topic: [] for topic in TOPICS}
    rclpy.init()
    node = rclpy.create_node("subscriber")
    qos = QoSProfile(depth=10, durability=DurabilityPolicy.TRANSIENT_LOCAL)
    for topic in TOPICS:
        node.create_subscription(
            String, topic, lambda m, topic=topic: received[topic].append(m.data), qos
        )
    end = time.monotonic() + 3
    while time.monotonic() < end:
        rclpy.spin_once(node, timeout_sec=0.1)
    return received


time.sleep(8)  # let rosbridge start and discover the publishers
results = {f"rosbridge client {i}": r for i, r in enumerate(asyncio.run(rosbridge_clients()), 1)}
results["ROS 2 subscriber"] = ros_subscriber()

for topic in TOPICS:
    print(f"\n{topic}")
    for name, received in results.items():
        print(f"  {name}: {' '.join(sorted(received[topic]))}")

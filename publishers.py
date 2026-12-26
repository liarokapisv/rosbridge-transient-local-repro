"""Publishes on two transient_local topics and then only keeps the publishers alive.

/one_publisher:     one publisher with depth 5 that publishes 0 to 4.
/three_publishers:  three publishers with depth 1 that publish one message each.
"""

import rclpy
from rclpy.executors import SingleThreadedExecutor
from rclpy.qos import DurabilityPolicy, QoSProfile
from std_msgs.msg import String


def publish(name, topic, messages):
    node = rclpy.create_node(name)
    qos = QoSProfile(depth=len(messages), durability=DurabilityPolicy.TRANSIENT_LOCAL)
    publisher = node.create_publisher(String, topic, qos)
    for message in messages:
        publisher.publish(String(data=message))
    return node


rclpy.init()
executor = SingleThreadedExecutor()
executor.add_node(publish("publisher", "/one_publisher", ["0", "1", "2", "3", "4"]))
for name in ["a", "b", "c"]:
    executor.add_node(publish(f"publisher_{name}", "/three_publishers", [name]))
executor.spin()

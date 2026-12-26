#!/bin/bash
set -e
src=/ws/src/rosbridge_suite
echo "ROS distro:  $ROS_DISTRO"
echo "OS:          $(. /etc/os-release && echo "$PRETTY_NAME")"
echo "RMW:         $(python3 -c 'import rclpy; print(rclpy.get_rmw_implementation_identifier())')"
echo "rosbridge:   $(ros2 pkg xml rosbridge_server --tag version) ($(git -C $src rev-parse HEAD))"
echo "loaded from: $(python3 -c 'import rosbridge_library; print(rosbridge_library.__path__[0])')"
echo "tornado:     $(python3 -c 'import tornado; print(tornado.version)')"

ARG BASE_IMAGE
FROM ${BASE_IMAGE}

ARG ROSBRIDGE_REPO
ARG ROSBRIDGE_REF
RUN git clone ${ROSBRIDGE_REPO} /ws/src/rosbridge_suite \
 && git -C /ws/src/rosbridge_suite checkout --detach ${ROSBRIDGE_REF}

RUN apt-get update \
 && rosdep update \
 && rosdep install -y --from-paths /ws/src --ignore-src

RUN . /opt/ros/${ROS_DISTRO}/setup.sh \
 && cd /ws \
 && colcon build --packages-up-to rosbridge_server --cmake-args -DBUILD_TESTING=OFF

COPY entrypoint.sh publishers.py clients.py versions.sh /repro/
ENTRYPOINT ["/repro/entrypoint.sh"]

# rosbridge-transient-local-repro

Shows that rosbridge only forwards the first retained message of a `transient_local` topic to clients that subscribe while another client is already subscribed.

## Running

You only need Docker with the Compose plugin. For Jazzy with rosbridge 2.8.0:

```bash
docker compose run --build --rm clients
docker compose down
```

For Rolling with the `ros2` branch at `707bbb4e30`:

```bash
docker compose --env-file rolling.env run --build --rm clients
docker compose --env-file rolling.env down
```

rosbridge is built from source, so the first run takes a few minutes. Set `ROSBRIDGE_REF` (and `ROSBRIDGE_REPO` for a fork) to test any other commit, for example a fix:

```bash
ROSBRIDGE_REPO=https://github.com/<user>/rosbridge_suite ROSBRIDGE_REF=<commit> docker compose run --build --rm clients
```

## What it does

`publishers.py` publishes on two `transient_local` topics before any client connects:

* `/one_publisher` has one publisher with depth 5, which publishes `0` to `4`.
* `/three_publishers` has three publishers with depth 1, which publish `a`, `b` and `c`.

`clients.py` then connects three rosbridge clients one after another, while the earlier ones stay connected. At the end it subscribes with a plain ROS 2 node, which shows what a late subscriber should receive.

## Result

```
ROS distro:  jazzy
OS:          Ubuntu 24.04.5 LTS
RMW:         rmw_fastrtps_cpp
rosbridge:   2.8.0 (5a501d77e9d2524cbf4aa8d30bf1be520111cba5)
loaded from: /ws/install/rosbridge_library/lib/python3.12/site-packages/rosbridge_library
tornado:     6.4

/one_publisher
  rosbridge client 1: 0 1 2 3 4
  rosbridge client 2: 0
  rosbridge client 3: 0
  ROS 2 subscriber: 0 1 2 3 4

/three_publishers
  rosbridge client 1: a b c
  rosbridge client 2: a
  rosbridge client 3: a
  ROS 2 subscriber: a b c
```

Rolling gives the same result. For `/three_publishers`, which message clients 2 and 3 receive may vary.

The base images and the rosbridge commits are pinned. The apt dependencies are not, since the ROS repositories only keep the latest versions, so `versions.sh` prints the relevant ones on each run.

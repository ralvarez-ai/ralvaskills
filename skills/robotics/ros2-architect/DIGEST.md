# ros2-architect (digest)

ROS2 standards for Lyrical Luth and Jazzy Jalisco LTS (Kilted EOL Nov 2026): colcon and ament layout, lifecycle and composable nodes, explicit QoS, DDS/Zenoh isolation, sim-time discipline, Python launch; Pixi + RoboStack dev environment.

## Always-on rules
- Lyrical Luth (LTS, Python 3.14) is the default for new projects; Jazzy Jalisco (LTS, Python 3.12) for existing fleets or unported deps. Kilted Kaiju hit EOL Nov 30, 2026 - migrate to Lyrical.
- Avoid Python 3.13/3.14-only syntax (e.g. PEP 649 without future import) in Jazzy packages.
- Pixi owns the dev environment (`[workspace]` + `robostack-<distro>`); commit `pixi.lock`; no `sudo apt install` on contributor machines.
- `colcon build --symlink-install` in dev; drop it for release builds. `colcon test && colcon test-result --verbose --all` in CI.
- `src/` holds packages; `_msgs` holds only interfaces (`rosidl_interface_packages`); `_bringup` holds launch/config + buildfile, no source.
- One package per responsibility; one node per job; no business logic in `main` or launch files.
- Lifecycle nodes for open connections (activated via launch events or manager); `ComposableNodeContainer` with `use_intra_process_comms=True` for high-rate sensor pipelines; single-threaded executor by default.
- Explicit QoS on every publisher/subscriber (must match). Sensors: best-effort + KEEP_LAST(N). Low-rate state: reliable + KEEP_LAST(10). Latched (`/tf_static`, `/map`): reliable + `TRANSIENT_LOCAL`.
- Set `ROS_DOMAIN_ID` per robot/CI; `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST` for single-host (not deprecated `ROS_LOCALHOST_ONLY`); explicit `RMW_IMPLEMENTATION` (`rmw_zenoh_cpp` over Wi-Fi/routed subnets).
- Use `get_clock().now()` and ROS timers (never wall clock); propagate `use_sim_time` in sim and bag replay.
- Services under ~100 ms; actions for navigation, manipulation, and planning.
- Declare parameters with `ParameterDescriptor`; validate on change; resolve YAML in `_bringup` via `FindPackageShare`.
- Python launch files (`*.launch.py`); `package.xml` `format="3"`; `ament_lint_*` in tests; ROS2 logger (never `printf`/`print`).
- Deploy headless `osrf/ros:lyrical-ros-base` (or `jazzy-ros-base`), never `-desktop` or EOL `kilted` images.

## Hard constraints
- Never call a service synchronously inside a topic callback; use `call_async` or `async_send_request`.
- Reliable + KEEP_ALL on a high-rate topic is a memory leak; never do it.
- Never mix ROS distros in one workspace or put code at the workspace root.
- Rolling only for contributor development against ROS2 itself.

Invoke the full skill when: scaffolding or reviewing a ROS2 workspace, choosing a distro, writing QoS/lifecycle/composable nodes, configuring DDS/Zenoh or `use_sim_time`, or writing launch files and `launch_testing`.

Full guide: invoke the ros2-architect skill.

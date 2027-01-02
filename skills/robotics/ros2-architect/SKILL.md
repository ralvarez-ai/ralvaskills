---
name: ros2-architect
version: 1.3.0
description: ROS2 standards for Lyrical Luth and Jazzy Jalisco LTS (Kilted Kaiju EOL Nov 2026) - colcon + ament_cmake/ament_python layout, lifecycle and composable nodes, explicit QoS (including TRANSIENT_LOCAL), DDS/Zenoh isolation, sim-time discipline, services/actions, parameters, Python launch DSL. Cross-platform dev env via Pixi + RoboStack. C++ (rclcpp) and Python (rclpy) equal first-class. Use when scaffolding or reviewing a ROS2 workspace.
---

# ROS2 Architecture

Covers the two active ROS2 LTS distributions (plus EOL status for Kilted Kaiju); patterns apply consistently with version-specific notes called out where they diverge. C++ (`rclcpp`) and Python (`rclpy`) treated as equal first-class targets. **Development environment via Pixi + RoboStack** - the modern, cross-platform alternative to `sudo apt install ros-*`. See [STACK.md](STACK.md) for distro details and pinned tool versions.

Python-side `rclpy` nodes inherit typing, dataclass, asyncio, and testing rules from [python-architect](../../languages/python-architect/SKILL.md) - **watch the Python version gap**: **Lyrical** ships Python **3.14** (Ubuntu 26.04), while **Jazzy** ships Python **3.12** (Ubuntu 24.04). Avoid Python 3.13/3.14-only syntax (such as PEP 649 annotations without `from __future__ import annotations`, or new 3.14 stdlib APIs) in packages targeting Jazzy.

## 0. Distribution selection

| Distro | Type | Released | EOL | When to pick |
|---|---|---|---|---|
| **Lyrical Luth** | LTS | May 2026 | May 2031 | **Default for new projects.** Mature LTS on Ubuntu 26.04 / Python 3.14 with first-class Zenoh support and a 5-year runway. |
| **Jazzy Jalisco** | LTS | May 2024 | May 2029 | Supported LTS for existing fleets or third-party packages not yet ported to Lyrical (Ubuntu 24.04 / Python 3.12). |
| **Kilted Kaiju** | non-LTS | May 2025 | Nov 30, 2026 | **End-of-life.** Do not start new projects on Kilted; migrate existing deployments directly to Lyrical Luth. |

- **Kilted is past EOL** (Nov 30, 2026) - migrate directly to Lyrical Luth (LTS).
- **Jazzy -> Lyrical migration** is straightforward; check Python 3.12 -> 3.14 compatibility and third-party package availability.
- **`ros2-architect`'s patterns apply across both active LTS distros** - version-specific differences are called out where they matter.

## 1. Workspace layout

A ROS2 workspace is the root of one or more packages built together by `colcon`. Pixi sits at the workspace root and gives every contributor the same ROS distro, the same compiler, the same Python - on Linux, macOS, or Windows. Full tree in [RECIPES § Workspace layout](RECIPES.md#workspace-layout).

- **`src/` holds packages**, never code at the workspace root.
- **One package, one responsibility** - drivers, navigation, perception, custom messages, bringup. Don't put everything in one `my_robot` package.
- **`_msgs` packages hold ONLY interfaces** (msg/srv/action). Rebuilt rarely, consumed by everyone.
- **`_bringup` package** holds launch files and config for assembling the full robot stack. No source code.

## 2. Pixi for the development environment

Pixi solves the historical ROS2 pain: needing a specific Ubuntu version, conflicting Python installs, broken updates from `apt`. RoboStack channel on conda-forge distributes ROS distros as conda packages, so Pixi can install ROS2 anywhere conda runs - Linux, macOS, Windows. Skeleton: [RECIPES.md § `pixi.toml` - workspace manifest](RECIPES.md#pixitoml---workspace-manifest).

- **`pixi.lock` is committed.** Reproducibility is the whole point.
- **`platforms = [...]`** declares every OS/arch your team uses. CI uses the same lockfile.
- **No `sudo apt install` on contributor machines.** Pixi's `.pixi/` directory is isolated; the system stays clean.
- **CI uses Pixi too.** `pixi run build` in GitHub Actions = the same env every developer uses.
- **`colcon build --symlink-install`** in dev - Python changes hot-reload without rebuilding. Drop the flag for release builds.

## 3. Package structure - `ament_cmake` vs `ament_python`

The build type is declared in `package.xml`. Use `ament_cmake` for C++ (and for interface-only `_msgs` packages); `ament_python` for pure-Python packages. Skeletons: [RECIPES.md § `package.xml` - `ament_cmake`](RECIPES.md#packagexml---ament_cmake-c), [§ `_msgs`](RECIPES.md#packagexml---_msgs-rosidl-interface-package), and [§ `ament_python`](RECIPES.md#packagexml---ament_python).

- **`format="3"`** for `package.xml`. Older formats still work but lack features.
- **Every dep declared.** Implicit dependencies (`std_msgs` showing up because something else pulled it) is a latent bug.
- **`depend`** vs `build_depend` / `exec_depend`: prefer the unified `<depend>` tag when the dependency is needed at both build and runtime. Split only when they differ.
- **Tests declared as `test_depend`.**

## 4. Nodes - lifecycle, executors, single-responsibility

A **node** is the unit of computation. One process can host one or many nodes (`rclcpp::executors::MultiThreadedExecutor` / `rclpy.executors`).

- **One node, one job.** A node that publishes IMU data, listens for joystick input, *and* runs path planning has three responsibilities. Three nodes.
- **Lifecycle nodes** for anything with non-trivial init: `unconfigured → inactive → active → finalized`. Allows the launch system to bring up nodes in the right order, retry init, and gracefully shut down. Use for any node that holds an open connection (camera, motor controller, network socket).
- **Standard `Node`** for stateless or trivially-init nodes.
- **Single-threaded executor by default**; switch to multi-threaded only when callbacks genuinely contend (e.g. a long-running service callback shouldn't block fast topic callbacks). Multi-threaded executors require thread-safe callback groups - easy to get wrong.
- **Node names: lowercase snake_case**, namespaced by component (`/imu_driver`, `/path_planner`).
- **Composable nodes for high-rate pipelines.** Load co-located sensor/perception nodes (cameras, lidar, point clouds) as components inside a `ComposableNodeContainer` with `use_intra_process_comms=True` to get zero-copy IPC instead of DDS serialization overhead.
- **Use ROS clock, never wall clock.** Call `this->get_clock()->now()` / `self.get_clock().now()` and ROS timers instead of `std::chrono::system_clock` or `time.time()`. Propagate `use_sim_time` to every node in simulation and bag replay (`--clock`), or TF2 lookups and message timestamps break.
- **No business logic in `main.cpp` / `main.py`.** Construct the node, spin, shut down. Logic lives in node classes.

## 5. Topics & QoS - explicit profiles

Every publisher / subscriber declares an explicit QoS profile. Default behavior **bites**. Profile reference + C++/Python snippets in [RECIPES § QoS](RECIPES.md#qos---explicit-profiles).

- **Topic names use plural / hierarchical paths**: `/sensors/imu/data`, `/control/cmd_vel`. Namespace by subsystem.
- **Publisher and subscriber QoS must match.** Mismatched QoS means subscribers silently fail to connect (visible only in `ros2 topic info -v`).
- **Sensor streams = best-effort + KEEP_LAST(N).** High-rate, drop the old.
- **Low-rate state = reliable + KEEP_LAST(10).** `/robot/battery`, `/system/status`.
- **Latched static/state topics = reliable + `TRANSIENT_LOCAL` durability.** Use for `/tf_static`, `/map`, and `/robot_description` so late-joining subscribers receive the latest message.
- **Reliable + KEEP_ALL on a high-rate topic is a memory leak.**

## 6. Services and actions

| | Service | Action |
|---|---|---|
| Purpose | Synchronous request/response | Long-running task with feedback + cancellation |
| Pattern | `Add(a, b) → c` | `MoveToGoal(pose) → feedback(progress) → result(success)` |
| Use when | Operation completes in < 100 ms | Operation takes seconds-to-minutes |
| Pitfall | Blocking callbacks freeze the executor | Action server complexity (goal/feedback/result/cancel) |

- **Services for short queries**: parameter get/set, mode change, calibration trigger.
- **Actions for everything navigation-like, manipulation-like, planning-like.**
- **Never call a service synchronously from inside a topic callback.** That's an executor deadlock. Use `async_send_request` (C++) / `call_async` (rclpy) and handle the future.

## 7. Parameters - declared, typed, validated

- **Declare every parameter on node init** with `declare_parameter(name, default, descriptor)`. Undeclared parameters fail to read.
- **Provide a `ParameterDescriptor`** with type and description. Visible in `ros2 param describe`.
- **Validate on change** via `add_on_set_parameters_callback` - reject bad values; never silently accept and crash later.
- **YAML config files** in the `_bringup` package, loaded by launch via `Node(parameters=[config_path])`. Per-robot, per-environment configs live there.
- **Use ranges and choices in the descriptor:** `IntegerRange`, `FloatingPointRange`, `additional_constraints` - the parameter system enforces them.

## 8. Launch files - Python DSL

Launch files describe how to bring up a system: which nodes to run, with which parameters, in which order, on which conditions. Skeleton: [RECIPES.md § Launch file - Python DSL](RECIPES.md#launch-file---python-dsl).

- **Always Python launch (`*.launch.py`)** - XML launch is legacy.
- **Launch arguments for environment differences** (`use_sim`, `robot_model`). One launch file, many configurations.
- **Compose smaller launch files** with `IncludeLaunchDescription` - reuse the camera launch in both sim and real robot.
- **No business logic in launch files.** Launch files orchestrate; nodes compute.

## 9. Testing

- **Unit tests inside the package.** C++: GTest. Python: pytest.
- **`ament_lint_*`** in every package's test suite - `ament_cppcheck`, `ament_cpplint` (C++), `ament_flake8`, `ament_pep257` (Python). Failures fail CI.
- **Integration tests via `launch_testing`** - spin up a launch graph, assert nodes reach expected states, topics carry expected messages.
- **`ros2 doctor`** in CI before tests - catches missing deps, network issues, ROS_DOMAIN_ID conflicts.
- **Run tests in Pixi:** `pixi run test` → `colcon test && colcon test-result --verbose --all`.

## 10. Logging, middleware isolation, debugging, deployment

- **`RCLCPP_INFO` / `self.get_logger().info()`** - ROS2 logger, integrates with the launch logger and external aggregators. Not `printf` / `print`.
- **Severity levels** (DEBUG / INFO / WARN / ERROR / FATAL) match the rest of our skills (e.g. [observability-architect §3](../../infra/observability-architect/SKILL.md#3-logging-structured-leveled-correlated)).
- **Middleware & discovery isolation:**
  - Set **`ROS_DOMAIN_ID`** (0-101 portable range) per robot, team, or CI job to prevent cross-robot topic pollution.
  - Set **`ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`** for single-host dev/CI (replaces deprecated `ROS_LOCALHOST_ONLY`).
  - Set **`RMW_IMPLEMENTATION`** explicitly (`rmw_cyclonedds_cpp`, `rmw_fastrtps_cpp`, or `rmw_zenoh_cpp`). Prefer **`rmw_zenoh_cpp`** over flaky DDS multicast on Wi-Fi or routed subnets (first-class on Lyrical).
- **`ros2 topic echo`, `ros2 node info`, `ros2 service list`** are the field-debugger toolkit - make sure your nodes / topics / services are discoverable (correct namespace, QoS, lifecycle state).
- **`ros2 bag record --all` / `ros2 bag play --clock`** for capturing real-robot data; integration tests replay against the same bag with `use_sim_time:=true`.
- **Containerized deploys:** Docker image built FROM a Pixi-installed base, or from headless **`osrf/ros:lyrical-ros-base`** (or `osrf/ros:jazzy-ros-base` for Jazzy fleets). Do **not** deploy bloated multi-GB `-desktop` GUI images (or EOL `kilted` images) onto robots; reserve `-desktop` for dev workstations. Multi-arch (amd64 + arm64) per [docker-architect §5](../../infra/docker-architect/SKILL.md#5-multi-arch-builds) for robot vs dev machine.

## 11. Robot description, frames & control

- **`tf2` frames (REP-103 / REP-105):** follow REP-103 (right-handed, `+X` forward, `+Y` left, `+Z` up; SI units: meters, radians, seconds) and REP-105's frame chain `map -> odom -> base_link` (or `base_footprint`). Keep `odom -> base_link` smooth and continuous; localization jumps belong in `map -> odom`. Publish static sensor extrinsics on `/tf_static` (latched `TRANSIENT_LOCAL` QoS) with `StaticTransformBroadcaster`, never on a high-rate timer.
- **`urdf` / `xacro`:** author robot descriptions as parameterized `xacro` macros (single source of truth for sim and real hardware), validate with `check_urdf`, keep simplified collision geometry separate from high-poly visual meshes, and publish via `robot_state_publisher` (`/robot_description`, `TRANSIENT_LOCAL`).
- **`ros2_control`:** declare `<ros2_control>` command and state interfaces inside the URDF/xacro and separate `hardware_interface` plugins from controllers managed by `controller_manager`. Run the control update loop separately from non-RT planning/perception nodes so swapping mock, Gazebo/sim, and real hardware is a config change rather than a controller rewrite.

## 12. Cross-skill ties

- [docker-architect](../../infra/docker-architect/SKILL.md) - multi-arch builds for robot hardware (often arm64); the Pixi-in-Docker pattern for deployment.
- [observability-architect §3](../../infra/observability-architect/SKILL.md#3-logging-structured-leveled-correlated) - structured logging conventions; ROS2 logger forwards to aggregators.
- [grafana-architect](../../infra/grafana-architect/SKILL.md) - robot telemetry dashboards (CPU per node, topic latency, lifecycle states).
- [repo-tooling-architect](../../tooling/repo-tooling-architect/SKILL.md) - Pixi here partially overlaps with `mise`/`proto` (env management) and Task (task running). For ROS2 workspaces, Pixi covers both jobs; for polyglot repos with ROS2 + other services, mise + Pixi can coexist (Pixi owns the ROS2 environment).
- [python-architect](../../languages/python-architect/SKILL.md) - `rclpy` node implementations follow Python conventions where they don't conflict with ROS2 patterns (callback structure, lifecycle). C++ (`rclcpp`) is equal first-class alongside Python (not Go; no separate C++ language skill exists yet).

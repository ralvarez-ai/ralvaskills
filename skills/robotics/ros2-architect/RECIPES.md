# ROS2 Recipes

Reference scaffolds extracted from [SKILL.md](SKILL.md). Use these as templates when bootstrapping a workspace or a new package; the rules and *why* stay in the skill body.

## Workspace layout

```
my_robot_ws/
├── pixi.toml                          # Pixi manifest: ROS distro + Python + tasks
├── pixi.lock                          # cross-platform lockfile (committed)
├── .gitignore                         # ignore build/ install/ log/ .pixi/
├── src/                               # all source packages
│   ├── my_robot_msgs/                 # custom interfaces (msg/srv/action)
│   │   ├── package.xml
│   │   ├── CMakeLists.txt
│   │   ├── msg/
│   │   ├── srv/
│   │   └── action/
│   ├── my_robot_drivers/              # C++ ament_cmake package
│   │   ├── package.xml
│   │   ├── CMakeLists.txt
│   │   ├── include/my_robot_drivers/
│   │   └── src/
│   ├── my_robot_navigation/           # Python ament_python package
│   │   ├── package.xml
│   │   ├── setup.py
│   │   ├── setup.cfg                  # required by ament_python/colcon
│   │   ├── resource/
│   │   │   └── my_robot_navigation    # empty ament index marker file
│   │   ├── my_robot_navigation/
│   │   └── launch/
│   └── my_robot_bringup/              # launch + config only; no code
│       ├── package.xml
│       ├── CMakeLists.txt             # installs launch/ and config/ into share/
│       ├── launch/
│       └── config/
├── build/                             # colcon build outputs (gitignored)
├── install/                           # colcon install dir (gitignored)
└── log/                               # colcon logs (gitignored)
```

- `src/` holds packages, never code at the workspace root.
- One package, one responsibility - drivers, navigation, perception, custom messages, bringup. Don't put everything in one `my_robot` package.
- `_msgs` packages hold ONLY interfaces (msg/srv/action). Rebuilt rarely, consumed by everyone - keep code out.
- `_bringup` packages hold launch files and config for assembling the full robot stack. No source code.

## QoS - explicit profiles

```cpp
// rclcpp - explicit QoS for a camera feed
auto qos = rclcpp::SensorDataQoS();   // best-effort, depth=5
auto pub = create_publisher<sensor_msgs::msg::Image>("/camera/image", qos);
```

```python
# rclpy - same idea
from rclpy.qos import qos_profile_sensor_data
self.pub = self.create_publisher(Image, '/camera/image', qos_profile_sensor_data)
```

Profile reference:

| QoS profile | When |
|---|---|
| **Sensor data** (`SensorDataQoS`) | High-rate sensor topics (camera, IMU, lidar) - best-effort, keep-last, drop on overflow |
| **System default** | Slow, important data - reliable, keep-last 10 |
| **Latched state** (`RELIABLE` + `TRANSIENT_LOCAL`, depth 1) | Static/map topics (`/tf_static`, `/map`, `/robot_description`) so late joiners receive the latest value |
| **Parameters / services** (`ParametersQoS`) | Configuration, infrequent reliable delivery |
| **Custom** | None of the above fit - declare every QoS attribute explicitly |

- Reliable + KEEP_ALL on high-rate topics is a memory leak - a slow subscriber backs up the publisher's queue.
- Best-effort + KEEP_LAST(N) is right for "tell me the latest, drop the rest" - sensor streams.
- Reliable + KEEP_LAST(10) for low-rate state (`/robot/battery`, `/system/status`).
- Reliable + `TRANSIENT_LOCAL` for latched topics (`/tf_static`, `/map`, `/robot_description`) so late-joining nodes do not miss initial state.
- Mismatched QoS between publisher and subscriber means subscribers silently fail to connect (visible only in `ros2 topic info -v`).

## `pixi.toml` - workspace manifest

Replace `<distro>` with `lyrical` (default) or `jazzy` consistently across the file. Pick once per workspace per [STACK.md](STACK.md#supported-distributions).

```toml
# pixi.toml
[workspace]
name = "my_robot_ws"
channels = ["https://prefix.dev/conda-forge", "https://prefix.dev/robostack-<distro>"]
platforms = ["linux-64", "linux-aarch64", "osx-arm64", "win-64"]
description = "My robot workspace"

[dependencies]
python                   = "3.14.*"   # Lyrical; use "3.12.*" for Jazzy
# Use ros-<distro>-ros-base for headless robot/CI builds; desktop for dev workstations
ros-<distro>-ros-base    = "*"
ros-<distro>-rclcpp      = "*"
ros-<distro>-rclpy       = "*"
ros-<distro>-launch      = "*"
ros-<distro>-launch-ros  = "*"
colcon-common-extensions = "*"
compilers                = "*"        # C++ toolchain (gcc / clang / MSVC)
cmake                    = "*"

[tasks]
build = "colcon build --symlink-install"
test  = "colcon test && colcon test-result --verbose --all"
clean = "rm -rf build/ install/ log/"
run   = { cmd = "bash -c 'source install/setup.bash && ros2 launch my_robot_bringup robot.launch.py'", depends-on = ["build"] }
```

On Windows, substitute `install/setup.ps1` (PowerShell) or `install/setup.bat` (cmd).

```bash
pixi install                # one-time: install ROS + toolchain into .pixi/
pixi shell                  # enter the env
pixi run build              # build everything
pixi run run                # launch the robot
```

## `package.xml` - `ament_cmake` (C++)

```xml
<package format="3">
  <name>my_robot_drivers</name>
  <version>0.1.0</version>
  <description>Hardware drivers for My Robot</description>
  <maintainer email="me@example.com">Me</maintainer>
  <license>Apache-2.0</license>

  <buildtool_depend>ament_cmake</buildtool_depend>
  <depend>rclcpp</depend>
  <depend>std_msgs</depend>
  <depend>my_robot_msgs</depend>

  <test_depend>ament_lint_auto</test_depend>
  <test_depend>ament_lint_common</test_depend>

  <export><build_type>ament_cmake</build_type></export>
</package>
```

## `package.xml` - `_msgs` (`rosidl` interface package)

```xml
<package format="3">
  <name>my_robot_msgs</name>
  <version>0.1.0</version>
  <description>Custom ROS2 interfaces for My Robot</description>
  <maintainer email="me@example.com">Me</maintainer>
  <license>Apache-2.0</license>

  <buildtool_depend>ament_cmake</buildtool_depend>
  <buildtool_depend>rosidl_default_generators</buildtool_depend>
  <depend>std_msgs</depend>
  <exec_depend>rosidl_default_runtime</exec_depend>
  <member_of_group>rosidl_interface_packages</member_of_group>

  <test_depend>ament_lint_auto</test_depend>
  <test_depend>ament_lint_common</test_depend>

  <export><build_type>ament_cmake</build_type></export>
</package>
```

## `package.xml` - `ament_python`

```xml
<package format="3">
  <name>my_robot_navigation</name>
  <version>0.1.0</version>
  <description>Navigation logic for My Robot</description>
  <maintainer email="me@example.com">Me</maintainer>
  <license>Apache-2.0</license>

  <exec_depend>rclpy</exec_depend>
  <exec_depend>my_robot_msgs</exec_depend>

  <test_depend>ament_copyright</test_depend>
  <test_depend>ament_flake8</test_depend>
  <test_depend>ament_pep257</test_depend>
  <test_depend>python3-pytest</test_depend>

  <export><build_type>ament_python</build_type></export>
</package>
```

## Launch file - Python DSL

Lifecycle node (configured and activated on startup unless `use_sim:=true`) plus a standard node with `use_sim_time` propagated and YAML config resolved via `FindPackageShare`. For multi-node managed stacks (e.g. Nav2), prefer `nav2_lifecycle_manager`.

```python
# launch/robot.launch.py
import lifecycle_msgs.msg
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, EmitEvent, RegisterEventHandler
from launch.conditions import UnlessCondition
from launch.event_handlers import OnProcessStart
from launch.events import matches_action
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import LifecycleNode, Node
from launch_ros.event_handlers import OnStateTransition
from launch_ros.events.lifecycle import ChangeState
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    use_sim = LaunchConfiguration('use_sim')
    planner_config = PathJoinSubstitution([
        FindPackageShare('my_robot_bringup'),
        'config',
        'path_planner.yaml',
    ])

    camera_driver = LifecycleNode(
        package='my_robot_drivers',
        executable='camera_driver',
        name='camera_driver',
        namespace='sensors',
        parameters=[{'frame_rate': 30, 'use_sim_time': use_sim}],
        condition=UnlessCondition(use_sim),
        output='screen',
    )

    configure_on_start = RegisterEventHandler(
        OnProcessStart(
            target_action=camera_driver,
            on_start=[
                EmitEvent(
                    event=ChangeState(
                        lifecycle_node_matcher=matches_action(camera_driver),
                        transition_id=lifecycle_msgs.msg.Transition.TRANSITION_CONFIGURE,
                    )
                )
            ],
        )
    )

    activate_on_inactive = RegisterEventHandler(
        OnStateTransition(
            target_lifecycle_node=camera_driver,
            goal_state='inactive',
            entities=[
                EmitEvent(
                    event=ChangeState(
                        lifecycle_node_matcher=matches_action(camera_driver),
                        transition_id=lifecycle_msgs.msg.Transition.TRANSITION_ACTIVATE,
                    )
                )
            ],
        )
    )

    path_planner = Node(
        package='my_robot_navigation',
        executable='path_planner',
        name='path_planner',
        output='screen',
        parameters=[{'use_sim_time': use_sim}, planner_config],
    )

    return LaunchDescription([
        DeclareLaunchArgument('use_sim', default_value='false'),
        configure_on_start,
        activate_on_inactive,
        camera_driver,
        path_planner,
    ])
```

---
title: Unblock the vtitan test sweep
priority: p1
section: test-sweep
topics:
    - sweep
    - python
---
The vtitan sweep stopped at step 5 (verify): no test env. The repo defines typecheck, lint and tests only through pixi (`pixi run -e dev test|lint|typecheck`, src/python/pixi.toml:280-284), and `src/python/.pixi` does not exist.

Needs two decisions:
- Approve `pixi install -e dev` in src/python (a package install), or point to an existing env.
- Scope: src/python only, or also other/ml/hailo/tests, auto-annotator/ml-service/tests, gazebo/runtime/tests, src/tools/tests.

Facts from the blocked pass: 124 test_*.py files. Sleeps appear in 7 test files, not the 28 the tracker recorded. Call-count asserts cluster in tests/ros2/test_navigation_node*.py, test_vision_node.py, test_command_channel.py and test_ackermann_motor_node.py. Proposed commits: join the thread instead of polling is_alive (test_command_channel:73); inject a clock in test_race_tracker (:131); rename scripts/hardware/test_motors.py (not a test, 0 test defs).

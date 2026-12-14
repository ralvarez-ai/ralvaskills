---
title: Triage the 38 failing vtitan unit tests at baseline
priority: p1
section: test-sweep
topics:
    - sweep
    - python
---
Baseline run of `pixi run -e dev test` in src/python, on master, before any sweep change: 38 failed, 1892 passed, 5 skipped, 12 xfailed, 4 xpassed (321 s). Failing by file (second run, 38 failed and 5 errors): test_obstacles_challenge_sim.py 14, ros2/test_navigation_node.py 9, unit/test_parking.py 4, unit/test_deviation_recovery.py 4, ros2/test_navigation_node_blind.py 3, unit/test_sim_lidar_sensor_model.py 2, unit/test_gazebo_urdf_matches_chassis.py 1, unit/test_core_navigator_router_during_maneuver.py 1. The 5 errors were not grouped yet. Full list: rerun `pixi run -e dev pytest -q -rf --tb=no`.

Also at baseline: `pixi run -e dev lint` reports 4456 errors (ruff, e.g. EXE002 on test_wheel_odometry.py), and `pixi run -e dev typecheck` reports 84 errors in 20 files (e.g. src/simulation/scenario_simulator/simulator.py:582 and :1229).

Action: capture the failing list, classify each failure with the flake triage (hidden wait, shared state, ambient time, real race, environment), and file one item per cause. Do not raise timeouts or add retries.

Status (2026-12-12): baseline grouped by file (38 failed, 5 errors). Triage not started. Environment check: the 14 obstacles-sim failures and the navigation-node failures share a file group and should be looked at first.

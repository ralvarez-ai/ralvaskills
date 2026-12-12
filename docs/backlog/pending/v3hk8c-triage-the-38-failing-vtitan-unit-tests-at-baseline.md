---
title: Triage the 38 failing vtitan unit tests at baseline
priority: p1
section: test-sweep
topics:
    - sweep
    - python
---
Baseline run of `pixi run -e dev test` in src/python, on master, before any sweep change: 38 failed, 1892 passed, 5 skipped, 12 xfailed, 4 xpassed (321 s). The failures include tests/unit/test_obstacles_challenge_sim.py (blind-sign discovery and signs-engage scenarios). The full failing list was not captured.

Also at baseline: `pixi run -e dev lint` reports 4456 errors (ruff, e.g. EXE002 on test_wheel_odometry.py), and `pixi run -e dev typecheck` reports 84 errors in 20 files (e.g. src/simulation/scenario_simulator/simulator.py:582 and :1229).

Action: capture the failing list, classify each failure with the flake triage (hidden wait, shared state, ambient time, real race, environment), and file one item per cause. Do not raise timeouts or add retries.

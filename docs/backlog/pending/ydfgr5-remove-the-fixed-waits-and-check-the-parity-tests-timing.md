---
title: Remove the fixed waits and check the parity tests' timing
priority: p2
section: ralvasend
topics:
    - sleeps
---
Four files sleep. The parity tests (hover and focus at fixed times) depend on timing as well.

Action: Replace the waits with signals. Keep the fixed-time visual checks only where the time is the thing under test, and say so.

Acceptance: No fixed waits remain outside named, bounded polls.

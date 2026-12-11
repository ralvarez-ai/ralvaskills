---
title: Decide how to land the ralvafi sweep branch
priority: p2
section: ralvafi
topics:
    - tests
    - git
---
Seven sweep commits sit on test/sweep-sleeps (migration and in-memory helpers, the sleep removals, and the WithClock store option). The branch was created because master is the default branch. Nothing is pushed.

Decide: merge to master, or open a PR for review. The gRPC e2e failure (see p6t3qf) should be settled first.

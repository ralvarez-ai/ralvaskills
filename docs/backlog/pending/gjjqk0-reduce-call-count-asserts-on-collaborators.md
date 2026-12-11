---
title: Reduce call-count asserts on collaborators
priority: p2
section: ralvafi
topics:
    - mocks
    - go
---
About 190 assert lines check calls on fakes or mocks rather than results. The fakes are hand-written, which is the right shape, so only the call asserts are the problem.

Action: Start with the 20 files that have the most call asserts. Replace each with an assertion on the fake's state or the returned value.

Acceptance: Call-count asserts on collaborators fall by half, and the suite stays green.

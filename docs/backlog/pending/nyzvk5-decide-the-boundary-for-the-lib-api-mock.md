---
title: Decide the boundary for the lib/api mock
priority: p3
section: plc-workbench
topics:
    - decision
    - mocks
---
`vi.mock('../lib/api')` appears in 7 web test files. Same question as the coding-agents API client mock.

Action: Use the decision from coding-agents once it is made. Do not migrate separately.

Acceptance: Same as the coding-agents item, applied here.

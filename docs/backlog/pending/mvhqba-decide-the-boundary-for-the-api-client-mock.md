---
title: Decide the boundary for the API client mock
priority: p3
section: coding-agents-benchmarks
topics:
    - decision
    - mocks
---
`vi.mock('../api')` appears in about 47 web test files. It stubs the app's HTTP wrapper: at the boundary, but it hides the request shape.

Action: Decide whether a fake transport replaces it. Record the decision in test-designer LANGUAGES.md section 3. Do not migrate until decided.

Acceptance: A decision is written in the skill, and either the mocks stay or a fake transport replaces them in one file as the pilot.

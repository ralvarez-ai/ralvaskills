---
title: Finish the router stub decisions
priority: p3
section: coding-agents-benchmarks
topics:
    - router
    - tests
---
29 test files stub `Link` as a plain anchor and 21 stub hooks from the router. The 9 that assert navigation are migrated. `useSearchNavigate.test.tsx` no longer asserts the `replace` option.

Action: Leave the Link stubs unless a test needs real link behaviour. Add the `replace` assertion by checking history length on the memory router.

Acceptance: `replace` behaviour is asserted, or the gap is recorded as accepted.

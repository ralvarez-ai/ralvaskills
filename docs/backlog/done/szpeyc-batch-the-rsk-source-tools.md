---
title: Batch the rsk source tools
priority: p3
section: ralvaskills
topics:
    - mcp
---
The source tools (`add_source`, `remove_source`, `test_source`, `scan_source`, `resolve_reference`) took exactly one item per call, so registering, testing, or resolving a group meant one call and one approval per item.

Scope:
- Accept either the single-item fields or an `items` array of full per-item payloads, mutually exclusive, with a clear error for a mixed or empty form.
- Return the single output unchanged for one item; a batch returns `{results: [{index, ok, value?, error?}], succeeded, failed}` in input order and keeps going after a failure.
- `dry_run` on a write batch applies to every item.
- Cover batch order, partial failure, mixed/empty rejection, and the unchanged single output with tests.

Done when all five tools accept both forms and `internal/mcp` tests and lint pass.

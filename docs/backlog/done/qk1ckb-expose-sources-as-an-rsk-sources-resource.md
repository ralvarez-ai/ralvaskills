---
title: Expose sources as an rsk://sources resource
priority: p3
section: ralvaskills
topics:
    - mcp
---
The `rsk mcp` server already exposes the skill catalog as the `rsk://catalog` resource but had no resource for the machine's skill sources, so a client that supports resources still had to call the `list_sources` tool to read them.

Scope:
- Add a read-only `rsk://sources` resource returning the same JSON inventory as `list_sources` (built-in and declared sources with their trust state, private sources hidden).
- Register it alongside `rsk://catalog` and cover it with a test that declares a source and reads the resource.

Done when a client can read `rsk://sources` and gets the same data as `list_sources`, with the MCP package tests green.

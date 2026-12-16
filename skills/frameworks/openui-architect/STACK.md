# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

| Dependency | Version | Purpose |
|---|---|---|
| @openuidev/lang-core | 1.3 | Framework-agnostic parser, prompt generation and runtime types |
| @openuidev/react-lang | 1.3 | React component library, renderer and streaming parser |
| @openuidev/react-headless | 0.20 | Headless chat, threads and streaming adapters |
| @openuidev/react-ui | 0.20 | Prebuilt chat layouts and built-in component libraries |
| @openuidev/server | 0.9 | Node server utilities for OpenUI and its gateway |
| openui-server | 0.9 | Python server utilities (PyPI) |
| @openuidev/langchain | 0.0 | LangChain and LangGraph streaming integration |
| @openuidev/cli | 0.6 | Scaffolding, spec export and prompt generation |
| zod | 4.6 | Component prop schemas via `zod/v4` (peer accepts ^3.25 or ^4) |
| react / react-dom | 19.3 | Renderer and chat UI (the library targets React 19) |

## Notes

- React and TypeScript conventions inherit from [react-architect](../react-architect/SKILL.md);
  the renderer targets React 19 and Zod 4 (`zod/v4`).
- OpenUI Lang specification is 1.0. The packages above were current at the last review; check
  peers before upgrading (`react-headless` also accepts `ai` 6 or 7 and `zustand` ^4.5.5,
  `langchain` needs `@langchain/langgraph` ^1.4.5).
- `@openuidev/react-ui` ships its own styles and component library. Apps with an existing
  design system should define their own library with `@openuidev/react-lang` and skip the
  `react-ui` stylesheet.
- Non-JS backends embed a prompt generated from the exported library spec; they do not
  import the React packages.

_Last reviewed: 2026-12-15_
_Skill version at last review: 0.1.0_

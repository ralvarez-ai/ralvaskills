# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

| Dependency | Version | Purpose |
|---|---|---|
| remotion | 4.0 | Core: compositions, `interpolate`, `spring`, `Sequence`, `Img` |
| @remotion/cli | 4.0 | `remotion studio` / `render` / `still` |
| @remotion/media | 4.0 | `<Video>` and `<Audio>` (recommended media components) |
| @remotion/transitions | 4.0 | `TransitionSeries` and transition presets |
| @remotion/renderer | 4.0 | `renderMedia`, `selectComposition` (server-side rendering) |
| @remotion/bundler | 4.0 | `bundle()` for SSR |
| @remotion/lambda | 4.0 | AWS Lambda rendering (opt-in) |
| @remotion/player | 4.0 | Embed a composition in a React app (opt-in) |
| react / react-dom | per `create-video` template | Declared by the Remotion template; follow it |

## Notes

- **Every `remotion` and `@remotion/*` package must be the exact same version, no `^`/`~`.** Upgrade with `npx remotion upgrade`.
- Add Remotion packages with `npx remotion add <pkg>` so the version matches automatically.
- Zod and `@remotion/zod-types` are opt-in for props schemas; install via `npx remotion add zod`.
- React-side conventions defer to [react-architect](../react-architect/SKILL.md).

_Last reviewed: 2026-11-09_
_Skill version at last review: 1.1.0_

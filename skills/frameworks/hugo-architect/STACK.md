# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

| Dependency | Version | Purpose |
|---|---|---|
| hugo | 0.161 | Static-site generator (Extended edition mandatory) |
| go | 1.27 | Required for Hugo Modules - see [go-architect](../../languages/go-architect/STACK.md) |
| dart-sass | external (`sass` on `PATH`) | SCSS compilation - NOT bundled in Hugo Extended (install externally and pass `transpiler = "dartsass"` to `css.Sass`) |
| postcss | 8.5 | Optional - Tailwind / autoprefixer chain invoked via `css.PostCSS` (requires `postcss-cli`) |
| tailwindcss | 4.3.5 | Optional - `@tailwindcss/postcss`, automatic source detection (`@source` for extra paths) |
| node | 26.15.1 LTS | Required only when PostCSS / Tailwind are in use |

## Notes

- **Hugo Extended edition is mandatory.** Standard edition cannot compile SCSS, cannot run image processing, and is missing several pipeline features. Pin the `-extended` build in CI.
- **Hugo Modules over git submodules** for themes and shared layouts - SemVer-versioned, resolved via Go's module proxy. Vendor with `hugo mod vendor` for reproducible builds.
- **Hugo Pipes is the asset pipeline** - no Webpack, no Vite. PostCSS lives outside Hugo and is invoked from the pipe chain when needed.
- **Page Bundles (`index.md` + co-located assets)** are the default for any page with images; flat `.md` files are acceptable only for text-only posts.
- **Fingerprinting is mandatory in production.** `hugo --minify` plus `resources.Fingerprint` produces immutable URLs for long-cache headers.
- **Tailwind v4 changes the build model** - `@tailwindcss/postcss` plugin, no `tailwind.config.js` required; CSS-first configuration via `@theme` directive with automatic source detection (`@source` for extra paths).
- **Dart Sass must be installed separately.** Hugo Extended shipped LibSass (deprecated/removed), never Dart Sass. Ensure `sass` is on `PATH` locally and in CI.

_Last reviewed: 2027-01-01_
_Skill version at last review: 1.2.1_

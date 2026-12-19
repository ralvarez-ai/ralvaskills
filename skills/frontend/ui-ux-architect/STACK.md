# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

| Dependency | Version | Purpose |
|---|---|---|
| tailwindcss | 4.3 | Utility-first CSS, native CSS variable theme system, container queries |
| @radix-ui/react-* | 1.x (per primitive) | Headless accessible primitives (Dialog, Dropdown, Combobox, etc.) |
| shadcn/ui | recipe-based (no version) | Copy-paste component layer over Radix + Tailwind; lives in your repo |
| lucide-react | latest stable | Default icon set - open-source, broad, well-curated |
| class-variance-authority | latest | Variant-based component composition (`cva()`) |
| tailwind-merge | latest | Conflict-resolving className merge utility |
| @axe-core/playwright | latest | Accessibility violations in end-to-end tests (`jest-axe` or `vitest-axe` for component tests) |
| @testing-library/react | 16.3 | Component tests by role/label/text (see [react-architect](../../frameworks/react-architect/STACK.md)) |
| @playwright/test | 1.60 | End-to-end a11y + interaction tests |
| motion | 15.0 | MIT. Default React motion layer (`motion/react`): layout, exits, shared elements, gestures, springs, scroll |
| gsap | 3.15 | Timelines, ScrollTrigger, SplitText, Flip, SVG morphing; free for commercial under GreenSock's no-charge license (not OSI) |
| animejs | 5.1 | MIT. Vanilla/SVG/Canvas engine; v5 is a fresh breaking major, no React layer |

## Notes

- **Radix primitives + Tailwind + shadcn/ui recipes** - components live in your repo, not as a dependency tree.
- **Design tokens in `@theme` (Tailwind 4)** with OKLCH colors, semantic naming (`--color-primary`, not `--color-blue-500`), dark mode via `prefers-color-scheme`.
- **One icon set per project** (Lucide default). Never icon fonts.
- **Container queries (`@container`)** for components that adapt to their parent, not the viewport.
- **No MUI/Mantine/Chakra** - they ship more JS and constrain visual design; headless + Tailwind is the better trade in 2026.
- **Motion:** CSS and WAAPI first. If a library is needed, Motion (`motion/react`) is the React default, GSAP only for timeline-heavy set pieces (ScrollTrigger, SplitText, Flip, SVG), anime.js only for vanilla/SVG once stable. Keep the library lazy, honor reduced motion, one motion system per project. See [MOTION.md](MOTION.md#9-motion-libraries).
- **Inherits the `react-architect` stack** for client patterns.

_Last reviewed: 2026-12-19_
_Skill version at last review: 1.7.0_

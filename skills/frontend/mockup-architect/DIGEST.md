# mockup-architect (digest)

Self-contained HTML UI mockups: dated folders, shared assets, CSS tokens, `pv-bar`, lo-fi wireframes, lifecycle, verification.

## Always-on rules
- Standalone `.html` opens from `file://` (no build/CDN/app imports); link pinned `mockups/_shared/vN/` (tokens, chrome, fonts, `pv-bar`, verifier); breaking changes create `vN+1`.
- Layout `mockups/<collection>/<YYYY-MM-DD>/` with `index.html`, short `README.md` (status, question, variants, supersedes), and one-line root index row. Statuses: `proposal`/`decided`/`shipped`/`superseded`/`dropped`; delete losing proposals + update tracking index on promotion; prune unlinked/capture dirs (50 MB review).
- Use CSS vars matching app tokens (`--bg`, `--card`, `--text`, `--muted`, `--line`, `--accent`, etc.) with `:root[data-<axis>=<value>]` variants; existing web screens use `scripts/snapshot.py` + `proposal.css`; native/desktop use device/window screenshots + platform shapes/targets/corners.
- One question + recommendation per page; honest or marked-sample data. Option pages use `pv-bar.{css,js}` (`pv-config` JSON, `?key=value` overrides, `pv-clear` on last section); check contrast on every variant.
- Structure not settled yet? Lo-fi wireframe first: grayscale boxes, system font, size classes (not devices), the data states, no tokens and no `pv-bar`; promote to high fidelity in the same round folder.
- Verify: `python3 scripts/check_mockups.py <root> --round <dir>`, plus full WCAG 2.2 AA axe (via local server) per page x variant x theme, 1440/390 shots, no overflow or console errors.

## Hard constraints
- Never import app code or edit app source from mockups; never edit completed rounds; never click in verification scripts (use `?query` URLs).

Full guide: invoke the mockup-architect skill.

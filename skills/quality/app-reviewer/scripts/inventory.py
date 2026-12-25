#!/usr/bin/env python3
"""Design inventory: what the pages render, and how the source is built.

Rendered (measured in the browser, every route of the manifest): font families, sizes, weights,
colors, backgrounds, radii, shadows, control variants and heading styles.
Source (read from <app dir>, skipping build/cache/node_modules trees): CSS variables used but never defined, including variables a
package imported by the source defines; color literals outside theme files; arbitrary Tailwind
values; raw controls outside a components/ui folder; components over 300 lines; component names
repeated in several folders.

    python3 inventory.py app.toml --src <app dir> --out inventory.md [--width 1440]

The manifest is the one capture.py reads (base, routes, ready, themes, theme_key, storage_state,
init_script, reduced_motion). Start the app first. Mark dev-only overlays with the attribute
data-inventory-skip so they are left out. Packages the source imports are looked up under
<app dir>/node_modules and parent workspace node_modules directories; the report lists any that
are missing, because their variables would then be reported as undefined. Only navigates (GET).
Needs Python Playwright with Chromium.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import tomllib
from collections import Counter, defaultdict
from pathlib import Path

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright

# Names the frameworks generate at runtime; they are not expected in the source.
GENERATED = ("--tw-", "--radix-", "--color-", "--spacing", "--font-", "--text-", "--radius")
DECLARED = re.compile(r"(--[a-zA-Z][\w-]*)\s*:")
USED = re.compile(r"var\((--[a-zA-Z][\w-]*)\s*\)")
QUOTED_VARIABLE = re.compile(r"""['"](--[a-zA-Z][\w-]*)['"]""")
# A bare package specifier in a stylesheet or a side-effect import: @import "pkg/x.css", import "@scope/pkg".
# Relative paths and URLs do not match; a package's variables are read from its own CSS.
PACKAGE_IMPORT = re.compile(r"""(?:@import\s*(?:url\(\s*)?|\bimport\s+)['"]((?:@[\w.-]+/)?[a-z][\w.-]*)(?:/[^'"]*)?['"]""")
LITERAL = re.compile(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b(?=[;'\"\s)])|rgba?\(")
ARBITRARY = re.compile(r"(?<![\w-])(?:text|p[xytblr]?|m[xytblr]?|gap|w|h|rounded|leading|tracking)-\[[^\]\s]+\]")
RAW_TAG = re.compile(r"<(button|input|select|textarea|table|dialog)\b")
NOT_THEME = re.compile(r"theme|token|tailwind|index\.css|global", re.IGNORECASE)
HEIGHTS = {320: 568, 390: 844, 768: 1024, 1440: 900, 1920: 1080}
SOURCE_SUFFIXES = {".tsx", ".ts", ".jsx", ".js", ".mjs", ".css", ".scss", ".astro", ".vue", ".svelte"}
UI_SUFFIXES = {".tsx", ".jsx", ".vue", ".svelte", ".astro"}
SKIP_DIRS = {
    ".git", ".hg", ".svn", "node_modules", ".next", ".nuxt", ".svelte-kit",
    ".astro", ".output", ".turbo", ".cache", "dist", "build", "out",
    "coverage", "vendor", "public", "__pycache__", ".venv", "venv",
    "storybook-static", "playwright-report", "test-results",
}
SKIP_FILE = re.compile(r"\.test\.|\.spec\.|\.gen\.|\.d\.ts$|/gen/|schema\.d")
LARGE_LINES = 300

RENDERED_JS = """() => {
  const seen = (e) => { const r = e.getBoundingClientRect(), s = getComputedStyle(e);
    return r.width > 1 && r.height > 1 && s.visibility !== "hidden" && s.display !== "none" && s.opacity !== "0"; };
  const bg = (v) => v === "rgba(0, 0, 0, 0)" ? "none" : v;
  const out = { family: [], size: [], weight: [], color: [], background: [], radius: [], shadow: [], controls: [], headings: [] };
  for (const e of document.querySelectorAll("body *")) {
    if (e.closest("[data-inventory-skip]") || !seen(e)) continue;
    const s = getComputedStyle(e);
    const text = [...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
    if (text) {
      out.family.push(s.fontFamily.split(",")[0].replace(/"/g, ""));
      out.size.push(s.fontSize); out.weight.push(s.fontWeight); out.color.push(s.color);
    }
    if (bg(s.backgroundColor) !== "none") out.background.push(s.backgroundColor);
    if (s.borderTopLeftRadius !== "0px") out.radius.push(s.borderTopLeftRadius);
    if (s.boxShadow !== "none" && !/^(rgba\\(0, 0, 0, 0\\)[^,]*,? ?)+$/.test(s.boxShadow)) out.shadow.push(s.boxShadow.slice(0, 60));
    if (e.matches("button,input,select,textarea,[role=button],[role=combobox],[role=tab]")) {
      const h = Math.round(e.getBoundingClientRect().height);
      out.controls.push([`${e.getAttribute("role") || e.tagName.toLowerCase()} h${h} r${s.borderTopLeftRadius} ${s.fontSize}/${s.fontWeight} px${s.paddingLeft} bg:${bg(s.backgroundColor)} border:${s.borderTopWidth}`,
        (e.getAttribute("aria-label") || e.textContent || e.type || "").trim().slice(0, 18)]);
    }
    if (/^H[1-4]$/.test(e.tagName)) out.headings.push(`${e.tagName.toLowerCase()} ${s.fontSize}/${s.fontWeight}`);
  }
  return out;
}"""


def _find_package_dir(root: Path, name: str) -> Path | None:
    """Resolve a package from root/node_modules or hoisted parent node_modules."""
    resolved = root.resolve()
    for base in (resolved, *resolved.parents):
        candidate = base / "node_modules" / name
        if candidate.is_dir():
            return candidate
    return None


def rendered(manifest: dict, width: int, root: Path | None = None) -> tuple[dict, dict, dict, list[str]]:
    """Measure every route and theme at one width; return totals, control examples, heading styles, failures."""
    totals: dict[str, Counter] = defaultdict(Counter)
    controls: dict[str, list[str]] = defaultdict(list)
    headings: dict[str, set] = defaultdict(set)
    failed: list[str] = []
    themes = manifest.get("themes") or ["light"]
    state = manifest.get("storage_state")
    theme_key = manifest.get("theme_key")
    storage_state = str(root / state) if state and root is not None else (state or None)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for theme in themes:
            context = browser.new_context(
                viewport={"width": width, "height": HEIGHTS.get(width, 900)},
                color_scheme=theme,
                reduced_motion=manifest.get("reduced_motion", "reduce"),
                storage_state=storage_state,
            )
            if theme_key:
                context.add_init_script(
                    f"try {{ localStorage.setItem({json.dumps(theme_key)}, {json.dumps(theme)}); }} catch {{}}"
                )
            if script := manifest.get("init_script"):
                context.add_init_script(script)
            for route in manifest["routes"]:
                page = context.new_page()
                try:
                    page.goto(manifest["base"].rstrip("/") + route["path"], timeout=20000)
                    if ready := route.get("ready"):
                        page.wait_for_selector(ready, timeout=15000)
                    else:
                        page.wait_for_load_state("networkidle", timeout=15000)
                    page.wait_for_timeout(700)  # let transitions end before reading computed styles
                    data = page.evaluate(RENDERED_JS)
                    for key, values in data.items():
                        if key == "controls":
                            for signature, label in values:
                                totals["controls"][signature] += 1
                                controls[signature].append(label)
                        elif key == "headings":
                            for value in values:
                                tag, size_weight = value.split()
                                headings[tag].add(size_weight)
                        else:
                            totals[key].update(values)
                except PlaywrightError as error:
                    label = f"{route['name']} ({theme})" if len(themes) > 1 else route["name"]
                    failed.append(f"{label}: {str(error).splitlines()[0][:120]}")
                page.close()
            context.close()
        browser.close()
    return totals, controls, headings, failed


def source(root: Path) -> dict:
    """Read the app's source files and its installed packages (including hoisted node_modules)."""
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.endswith(".wt"))
        for fname in sorted(filenames):
            path = Path(dirpath) / fname
            if path.suffix in SOURCE_SUFFIXES and not SKIP_FILE.search(path.as_posix()):
                files.append(path)
    texts = {path: path.read_text(errors="ignore") for path in files}

    packages: set[str] = set()
    for text in texts.values():
        packages.update(PACKAGE_IMPORT.findall(text))
    defined: set[str] = set()
    missing: list[str] = []
    for name in sorted(packages):
        package = _find_package_dir(root, name)
        if package is not None:
            for css in package.resolve().rglob("*.css"):
                defined.update(DECLARED.findall(css.read_text(errors="ignore")))
        else:
            missing.append(name)

    used: Counter = Counter()
    literals: Counter = Counter()
    arbitrary: Counter = Counter()
    raw: Counter = Counter()
    names: dict[str, list[str]] = defaultdict(list)
    large: list[tuple[int, str]] = []
    for path, text in texts.items():
        rel = path.relative_to(root).as_posix()
        defined.update(DECLARED.findall(text))
        defined.update(QUOTED_VARIABLE.findall(text))
        used.update(USED.findall(text))
        if not NOT_THEME.search(rel):
            literals[rel] += len(LITERAL.findall(text))
        arbitrary.update(ARBITRARY.findall(text))
        if path.suffix in UI_SUFFIXES:
            if "components/ui" not in rel:
                raw.update(RAW_TAG.findall(text))
            if path.stem != "index":
                names[path.stem].append(rel)
            lines = text.count("\n")
            if lines > LARGE_LINES:
                large.append((lines, rel))

    return {
        "undefined": [(v, n) for v, n in used.most_common() if v not in defined and not v.startswith(GENERATED)],
        "missing_packages": missing,
        "literals": +literals,
        "arbitrary": arbitrary,
        "raw": raw,
        "duplicates": {k: v for k, v in names.items() if len(v) > 1},
        "large": sorted(large, reverse=True),
        "files": len(files),
    }


def top(counter: Counter, n: int = 12) -> str:
    return ", ".join(f"{k} ({v})" for k, v in counter.most_common(n)) or "none"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--src", type=Path, required=True, help="the app directory")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--width", type=int, default=1440, help="viewport width for the rendered part")
    args = parser.parse_args()

    totals, controls, headings, failed = rendered(
        tomllib.loads(args.manifest.read_text()), args.width, args.manifest.parent
    )
    code = source(args.src)
    lines = ["# Design inventory", "", f"## Rendered ({args.width}px, all routes)", ""]
    for key in ("family", "size", "weight", "color", "background", "radius", "shadow"):
        lines.append(f"- {key}: {len(totals[key])} distinct: {top(totals[key])}")
    lines += ["", "### Heading levels with more than one style", ""]
    lines += [f"- {h}: {', '.join(sorted(v))}" for h, v in sorted(headings.items()) if len(v) > 1] or ["- none"]
    lines += ["", f"### Control variants: {len(totals['controls'])} distinct (top 25)", ""]
    for signature, count in totals["controls"].most_common(25):
        examples = ", ".join(list(dict.fromkeys(controls[signature]))[:3])
        lines.append(f"- {count}x {signature} | {examples}")
    lines += ["", f"## Source ({code['files']} files)", ""]
    undefined = ", ".join(f"{v} ({n})" for v, n in code["undefined"][:15]) or "none"
    lines.append(f"- var() never defined in src or its packages: {undefined}")
    if code["missing_packages"]:
        lines.append(
            f"- imported packages not under node_modules (install them, or their variables show as undefined): "
            f"{', '.join(code['missing_packages'])}"
        )
    lines.append(f"- color literals outside theme files: {sum(code['literals'].values())}: {top(code['literals'], 8)}")
    lines.append(
        f"- arbitrary Tailwind values: {sum(code['arbitrary'].values())} uses, "
        f"{len(code['arbitrary'])} distinct: {top(code['arbitrary'])}"
    )
    lines.append(f"- raw controls outside components/ui: {top(code['raw'])}")
    large = ", ".join(f"{f} ({n})" for n, f in code["large"][:8]) or "none"
    lines.append(f"- components over {LARGE_LINES} lines: {len(code['large'])}: {large}")
    lines.append(f"- same component name in several folders: {json.dumps(dict(list(code['duplicates'].items())[:8]))}")
    if failed:
        lines += ["", "## Routes not measured", "", *[f"- {f}" for f in failed]]
    args.out.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

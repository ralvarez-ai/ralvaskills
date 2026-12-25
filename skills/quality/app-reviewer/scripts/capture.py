#!/usr/bin/env python3
"""Capture a web app from a manifest: text findings first, contact sheets second.

Only navigates (GET). Never clicks, types or submits. Needs `playwright` and `Pillow`.

Manifest (TOML):

    base = "http://localhost:5173"          # or file:///abs/dir
    widths = [320, 390, 768, 1440]          # default
    themes = ["light", "dark"]              # default ["light"]
    theme_key = "ui-theme"                  # optional localStorage key the app reads
    storage_state = "auth.json"             # optional Playwright storage state
    init_script = "sessionStorage.x='1'"    # optional, runs before every page
    ignore = ["/favicon.ico"]               # optional substrings of errors to drop
    reduced_motion = "reduce"               # or "no-preference", to review motion

    [[routes]]
    name = "home"
    path = "/"
    ready = "main h1"                       # selector proving real content is there
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tomllib
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright

HEIGHTS = {320: 568, 390: 844, 768: 1024, 1440: 900, 1920: 1080}
SHEET_MAX_HEIGHT = 1500
GUTTER, LABEL = 8, 18

CHECKS_JS = """() => {
  const out = [];
  const doc = document.documentElement;
  if (doc.scrollWidth > innerWidth) out.push(`overflow: page is ${doc.scrollWidth - innerWidth}px too wide`);
  const name = (e) => e.tagName.toLowerCase() + (e.id ? `#${e.id}` : "") +
    ` "${(e.getAttribute("aria-label") || e.textContent || "").trim().slice(0, 24)}"`;
  // Clipping on body or an ancestor hides scrollWidth, so compare element edges too.
  // Scroll and clip containers below body are intended; body itself does not excuse.
  const past = [...document.body.querySelectorAll("*")].filter((e) => {
    const r = e.getBoundingClientRect();
    if (r.width <= 0 || r.height <= 0 || r.right <= innerWidth + 1) return false;
    for (let p = e.parentElement; p && p !== document.body; p = p.parentElement) {
      if (/^(auto|scroll|hidden|clip)$/.test(getComputedStyle(p).overflowX)) return false;
    }
    return true;
  });
  if (past.length) {
    out.push(`overflow: ${past.length} element(s) past the ${innerWidth}px viewport edge, e.g. ${past.slice(0, 3).map((e) => `${name(e)} by ${Math.round(e.getBoundingClientRect().right - innerWidth)}px`).join("; ")}`);
  }
  const small = [...document.querySelectorAll("button,a[href],input,select,[role=button]")].filter((e) => {
    const r = e.getBoundingClientRect();
    const inline = e.tagName === "A" && getComputedStyle(e).display === "inline";
    return r.width > 1 && r.height > 1 && (r.width < 24 || r.height < 24) && !inline;
  });
  if (small.length) out.push(`target<24px: ${small.length}, e.g. ${small.slice(0, 3).map(name).join("; ")}`);
  const cls = window.__cls || 0;
  if (cls > 0.1) out.push(`layout-shift: CLS ${cls.toFixed(2)} on load`);
  return out;
}"""

CLS_JS = """window.__cls = 0;
new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; })
  .observe({ type: "layout-shift", buffered: true });"""


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "root"


def capture(manifest: dict, root: Path, out: Path, args: argparse.Namespace) -> dict:
    """Visit every route x width x theme; return {finding: [variants]}."""
    findings: dict[tuple[str, str], list[str]] = defaultdict(list)
    shots: dict[int, list[tuple[str, Path]]] = defaultdict(list)
    ignore = manifest.get("ignore", [])
    axe = Path(args.axe).read_text() if args.axe else None
    state = manifest.get("storage_state")
    routes = [r for r in manifest["routes"] if not args.only or r["name"] in args.only]

    with sync_playwright() as p:
        browser = p.chromium.launch()
        for width in manifest.get("widths", [320, 390, 768, 1440]):
            for theme in manifest.get("themes", ["light"]):
                context = browser.new_context(
                    viewport={"width": width, "height": HEIGHTS.get(width, 900)},
                    color_scheme=theme,
                    reduced_motion=manifest.get("reduced_motion", "reduce"),
                    # axe is injected as a script tag, which a page's CSP would block
                    bypass_csp=bool(args.axe),
                    has_touch=width < 768,
                    storage_state=str(root / state) if state else None,
                )
                context.add_init_script(CLS_JS)
                if key := manifest.get("theme_key"):
                    context.add_init_script(
                        f"try {{ localStorage.setItem({json.dumps(key)}, {json.dumps(theme)}); }} catch {{}}"
                    )
                if script := manifest.get("init_script"):
                    context.add_init_script(script)
                for route in routes:
                    variant = f"{width}/{theme}"
                    page = context.new_page()
                    seen: list[str] = []
                    page.on("console", lambda m, seen=seen: m.type == "error" and seen.append(f"console: {m.text[:160]}"))
                    page.on("pageerror", lambda e, seen=seen: seen.append(f"exception: {str(e)[:160]}"))
                    page.on("response", lambda r, seen=seen: r.status >= 400 and seen.append(f"http {r.status}: {r.url[:120]}"))
                    page.on("requestfailed", lambda r, seen=seen: seen.append(f"request failed: {r.url[:120]}"))
                    try:
                        page.goto(manifest["base"].rstrip("/") + route["path"], timeout=args.timeout)
                        if ready := route.get("ready"):
                            try:
                                page.wait_for_selector(ready, timeout=args.timeout)
                            except PlaywrightError as error:
                                raise PlaywrightError(f'ready selector "{ready}" did not appear') from error
                        else:
                            page.wait_for_load_state("networkidle", timeout=args.timeout)
                        # a blocked font request can leave fonts.ready pending forever
                        page.evaluate("Promise.race([document.fonts.ready, new Promise((r) => setTimeout(r, 3000))])")
                        page.wait_for_timeout(args.settle)
                        seen += page.evaluate(CHECKS_JS)
                        if axe:
                            page.add_script_tag(content=axe)
                            for v in page.evaluate("axe.run(document, {preload: false}).then(r => r.violations)"):
                                target = v["nodes"][0]["target"][0]
                                seen.append(f"axe {v['impact']}: {v['id']} x{len(v['nodes'])}, e.g. {target}")
                        shot = out / "shots" / f"{slug(route['name'])}-{width}-{theme}.png"
                        page.screenshot(path=shot, full_page=args.full)
                        shots[width].append((f"{route['name']} {theme}", shot))
                    except PlaywrightError as error:
                        seen.append(f"NOT CAPTURED: {str(error).splitlines()[0][:160]}")
                    for item in dict.fromkeys(seen):
                        if not any(skip in item for skip in ignore):
                            findings[(route["name"], item)].append(variant)
                    page.close()
                context.close()
        browser.close()

    for width, items in shots.items():
        sheets(items, width, out)
    return findings


def sheets(items: list[tuple[str, Path]], width: int, out: Path) -> None:
    """Tile thumbnails into pages small enough to read in one image."""
    columns, thumb_w = (5, 260) if width < 768 else (3, 460)
    thumb_h = round(thumb_w * HEIGHTS.get(width, 900) / width)
    rows = max(1, SHEET_MAX_HEIGHT // (thumb_h + LABEL + GUTTER))
    per_page = columns * rows
    for page in range(0, len(items), per_page):
        chunk = items[page : page + per_page]
        used = -(-len(chunk) // columns)
        size = (columns * (thumb_w + GUTTER) + GUTTER, used * (thumb_h + LABEL + GUTTER) + GUTTER)
        sheet = Image.new("RGB", size, (128, 128, 128))
        draw = ImageDraw.Draw(sheet)
        for index, (label, path) in enumerate(chunk):
            x = GUTTER + (index % columns) * (thumb_w + GUTTER)
            y = GUTTER + (index // columns) * (thumb_h + LABEL + GUTTER)
            draw.rectangle([x, y, x + thumb_w, y + LABEL], fill=(0, 0, 0))
            draw.text((x + 4, y + 3), label, fill=(255, 255, 255))
            with Image.open(path) as image:
                top = image.crop((0, 0, image.width, min(image.height, round(image.width * thumb_h / thumb_w))))
                scaled = top.resize((thumb_w, round(top.height * thumb_w / top.width)), Image.LANCZOS)
                sheet.paste(scaled, (x, y + LABEL))
        sheet.save(out / f"sheet-{width}-{page // per_page + 1}.png", optimize=True)


def report(findings: dict, out: Path) -> str:
    """One line per distinct finding per route; clean routes are silent."""
    lines = [f"- {route}: {item} [{', '.join(v)}]" for (route, item), v in sorted(findings.items())]
    images = sorted(p.name for p in out.glob("sheet-*.png"))
    text = "\n".join(["# Capture report", "", *(lines or ["No findings."]), "", f"Sheets: {', '.join(images)}"])
    (out / "report.md").write_text(text + "\n")
    return text


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--out", type=Path, default=Path("captures"))
    parser.add_argument("--only", action="append", help="route name; repeatable")
    parser.add_argument("--axe", help="path to axe.min.js, e.g. from node_modules/axe-core")
    parser.add_argument("--full", action="store_true", help="full-page screenshots")
    parser.add_argument("--settle", type=int, default=300, help="ms to wait after ready")
    parser.add_argument("--timeout", type=int, default=20000, help="ms per navigation or wait")
    args = parser.parse_args()

    manifest = tomllib.loads(args.manifest.read_text())
    (args.out / "shots").mkdir(parents=True, exist_ok=True)
    findings = capture(manifest, args.manifest.parent, args.out, args)
    print(report(findings, args.out))
    return 1 if any(item.startswith("NOT CAPTURED") for _, item in findings) else 0


if __name__ == "__main__":
    sys.exit(main())

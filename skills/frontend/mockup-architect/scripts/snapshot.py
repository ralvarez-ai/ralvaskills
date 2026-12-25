#!/usr/bin/env python3
"""Freeze a rendered page into baseline.html, so a proposal is a small CSS diff.

Scripts are removed; styles, images and fonts are inlined; the page links proposal.css, where
variants live as `:root[data-v="a"] ...`. Open `baseline.html?v=a` to see variant a.
Only navigates (GET). Capture mock or demo data: whatever is on screen ends up in the file.
"""

from __future__ import annotations

import argparse
import base64
import re
import sys
from pathlib import Path
from urllib.parse import urljoin

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright

SERIALIZE_JS = """() => {
  const sheets = [...document.styleSheets, ...document.adoptedStyleSheets].map((s) => {
    try { return { base: s.href || location.href, css: [...s.cssRules].map((r) => r.cssText).join("\\n") }; }
    catch { return { base: s.href, css: null }; }
  });
  for (const f of document.querySelectorAll("input,textarea")) {
    if (f.type === "password") continue;
    if (f.type === "checkbox" || f.type === "radio") f.toggleAttribute("checked", f.checked);
    else if (f.tagName === "TEXTAREA") f.textContent = f.value;
    else f.setAttribute("value", f.value);
  }
  for (const s of document.querySelectorAll("select")) {
    for (const o of s.options) o.toggleAttribute("selected", o.selected);
  }
  for (const c of document.querySelectorAll("canvas")) {
    const img = document.createElement("img");
    try { img.src = c.toDataURL(); } catch { continue; }
    img.className = c.className;
    img.style.cssText = c.style.cssText + `;width:${c.clientWidth}px;height:${c.clientHeight}px`;
    c.replaceWith(img);
  }
  for (const i of document.images) { i.src = i.currentSrc || i.src; i.removeAttribute("srcset"); }
  document.querySelectorAll("picture source,script,noscript,link[rel=stylesheet],link[rel*=preload],style")
    .forEach((e) => e.remove());
  for (const e of document.querySelectorAll("*"))
    for (const a of [...e.attributes]) if (a.name.startsWith("on")) e.removeAttribute(a.name);
  return { sheets, images: [...new Set([...document.images].map((i) => i.src))], html: document.documentElement.outerHTML };
}"""

SWITCH = "<script>var v=new URLSearchParams(location.search).get('v');if(v)document.documentElement.dataset.v=v</script>"


def data_uri(page, url: str) -> str | None:
    if url.startswith("data:"):
        return url
    try:
        response = page.request.get(url)
    except PlaywrightError:
        return None
    if not response.ok:
        return None
    kind = response.headers.get("content-type", "application/octet-stream").split(";")[0]
    return f"data:{kind};base64,{base64.b64encode(response.body()).decode()}"


def inline_css(page, css: str, base: str, missing: list[str]) -> str:
    def swap(match: re.Match) -> str:
        url = match.group(2)
        if url.startswith(("data:", "#")):
            return match.group(0)
        if not base and not url.startswith(("http://", "https://")):
            missing.append(url)
            return match.group(0)
        full = urljoin(base, url) if base else url
        if uri := data_uri(page, full):
            return f'url("{uri}")'
        missing.append(full)
        return match.group(0)

    return re.sub(r"""url\((['"]?)(.*?)\1\)""", swap, css)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("url")
    parser.add_argument("outdir", type=Path)
    parser.add_argument("--ready", help="selector proving real content is there")
    parser.add_argument("--width", type=int, default=1440)
    parser.add_argument("--theme", choices=["light", "dark"], default="light")
    parser.add_argument("--storage-state")
    parser.add_argument("--timeout", type=int, default=20000)
    args = parser.parse_args()

    missing: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(
            viewport={"width": args.width, "height": 900},
            color_scheme=args.theme,
            reduced_motion="reduce",
            storage_state=args.storage_state,
        )
        page = context.new_page()
        page.goto(args.url, timeout=args.timeout)
        if args.ready:
            page.wait_for_selector(args.ready, timeout=args.timeout)
        else:
            page.wait_for_load_state("networkidle", timeout=args.timeout)
        # A blocked font request can leave document.fonts.ready pending forever.
        page.evaluate("Promise.race([document.fonts.ready, new Promise((r) => setTimeout(r, 3000))])")
        snap = page.evaluate(SERIALIZE_JS)

        styles = []
        for sheet in snap["sheets"]:
            base = sheet["base"] or ""
            css = sheet["css"]
            if css is None:
                if not base:
                    css = ""
                else:
                    try:
                        response = page.request.get(base)
                        css = response.text() if response.ok else ""
                        if not response.ok:
                            missing.append(base)
                    except PlaywrightError:
                        css = ""
                        missing.append(base)
            styles.append(inline_css(page, css, base, missing))

        html = snap["html"]
        src_map: dict[str, str] = {}
        for src in snap["images"]:
            if src and not src.startswith("data:"):
                if uri := data_uri(page, src):
                    src_map[src.replace("&", "&amp;").replace('"', "&quot;")] = uri
                else:
                    missing.append(src)
        if src_map:
            html = re.sub(
                r"""(?<=\s)(src\s*=\s*)(["'])([^"']+)\2""",
                lambda m: m.group(1) + m.group(2) + src_map[m.group(3)] + m.group(2)
                if m.group(3) in src_map
                else m.group(0),
                html,
            )
        browser.close()

    # Keep each stylesheet in its own <style> so @import at the top of later sheets stays valid.
    style_tags = "".join(
        "<style>" + re.sub(r"</style", r"<\\/style", css, flags=re.IGNORECASE) + "</style>"
        for css in styles
        if css
    )
    head = style_tags + '<link rel="stylesheet" href="proposal.css">' + SWITCH
    args.outdir.mkdir(parents=True, exist_ok=True)
    target = args.outdir / "baseline.html"
    target.write_text("<!doctype html>\n" + html.replace("</head>", head + "</head>", 1), encoding="utf-8")
    proposal = args.outdir / "proposal.css"
    if not proposal.exists():
        proposal.write_text('/* :root[data-v="a"] { --accent: ...; } */\n', encoding="utf-8")
    print(f"{target} ({target.stat().st_size // 1024} KB, do not read it whole; grep for selectors)")
    print(f"{proposal} (write variants here)")
    for url in missing:
        print(f"not inlined: {url}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

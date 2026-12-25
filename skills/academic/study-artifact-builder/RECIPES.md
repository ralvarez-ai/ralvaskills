# Recipes

Skeletons for the artifact in [SKILL.md](SKILL.md). Names are generic; adapt the data, keep the shape.

## 1. File layout

One HTML file, no external requests. Sections in this order:

1. Title line with the source versions and the review date
2. Know-by-heart box
3. Toggles, legend, detailed diagram
4. Detail panel under the diagram
5. Component cards (secondary navigation)
6. Results tables with a metric switch
7. Caps table, failure taxonomy
8. Sources and not-verified list

## 2. Data model

Keep every number in data, never inside markup, so the views and the know-by-heart box read from one place.

```js
const BENCHMARKS = ["Bench A", "Bench B", "Bench C"];
const FULL_RESULT = [92.7, 91.1, 92.9];

const ABLATIONS = {
  retrieval: { label: "Retrieval", result: [60.3, 73.3, 85.1] },
  repair: { label: "Repair loop", result: [66.2, 64.4, 84.8] }
};
const ABLATION_ORDER = ["retrieval", "repair"];

const COMPONENTS = {
  retrieval: {
    kind: "stage",
    title: "Case retrieval",
    ablation: "retrieval",
    paper: ["What the paper says, one claim per item"],
    code: ["What the code does, with file and line"],
    flags: [["diff", "A mismatch between the two"], ["unv", "A claim not verified"]]
  }
};
```

Derived values (means, ranks, relative changes) are functions over this data. Compute them; do not retype them (if the paper prints a rounded drop, store it separately as `paperDrop` to audit against `dropOf`).

```js
const mean = (values) => values.reduce((sum, v) => sum + v, 0) / values.length;

function dropOf(key) {
  return ABLATIONS[key].result.map((v, i) => ((FULL_RESULT[i] - v) / FULL_RESULT[i]) * 100);
}

function meanDrop(key) {
  return mean(dropOf(key));
}

function rankOf(key) {
  const sorted = ABLATION_ORDER.slice().sort((a, b) => meanDrop(b) - meanDrop(a));
  return sorted.indexOf(key) + 1;
}
```

## 3. SVG helpers

Generate the diagram from helpers so coordinates stay in one place and a layout change is a data change.

```js
const LINE_HEIGHT = 15;

function escXml(value) {
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function textLines(lines, cx, cy) {
  const first = cy - ((lines.length - 1) * LINE_HEIGHT) / 2 + 4;
  const spans = lines.map((line, i) => {
    const dy = i === 0 ? 0 : LINE_HEIGHT;
    return `<tspan x="${cx}" dy="${dy}">${escXml(line)}</tspan>`;
  });
  return `<text x="${cx}" y="${first}">${spans.join("")}</text>`;
}

function box(id, x, y, w, h, lines, cls) {
  const label = textLines(lines, x + w / 2, y + h / 2);
  return `<g class="dbox ${escXml(cls || "")}" data-id="${escXml(id)}">` +
    `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="7"/>${label}</g>`;
}

function edge(d, color, dashed) {
  const style = dashed ? " dash" : "";
  const c = escXml(color);
  return `<path class="edge e-${c}${style}" d="${escXml(d)}" marker-end="url(#mk-${c})"/>`;
}
```

Layout rules that avoid the usual defects:

- Leave a gap of at least 40 px between lanes and route cross-lane flows through the gaps, one vertical per flow, 10 px apart.
- Put cross-lane buses outside the lanes (above for inputs, below for reuse), then up through a gap to the target.
- Keep text within the box: about 8 px per character at 12 px type, so a 220 px box takes about 26 characters per line.
- Give labels `text-anchor: start` next to vertical arrows, so the arrow does not cross them.
- Set a minimum width on the SVG and let the container scroll; do not shrink type below about 10 px.

## 4. Interaction pattern

State is two values: the selected component and the removed ablation. One `render()` updates every view from them.

```js
let selected = "retrieval";
let removed = null;

function render() {
  renderNodes();
  renderDiagram();
  renderDetail();
  renderAblationTable();
}

function toggleRemoved(key) {
  removed = removed === key ? null : key;
  render();
}
```

Clicking inside a lane selects the lane's component. Stores and code-only boxes are selectable on their own. The detail panel sits directly under the diagram.

Detail panel, three blocks:

```js
function renderDetail() {
  const c = COMPONENTS[selected];
  const blocks = [
    ["paper", "Paper", c.paper],
    ["code", "Code", c.code],
    ["flag", "Discrepancies and gaps", c.flags]
  ];
  // one column per block; chips: diff = does not match, unv = not verified
}
```

## 5. Headless verification

Use a headless browser that is already installed rather than adding a dependency. Two checks: no script errors, and one interaction per control.

Add an in-page error collector early in `<head>` (or inject it into the verification copy) so uncaught exceptions fail loudly - `chrome-headless-shell --dump-dom` otherwise exits `0` silently on JS crashes:

```html
<script>
  window.__jsErrors = [];
  addEventListener("error", (e) => window.__jsErrors.push(e.message || String(e.error)));
  addEventListener("unhandledrejection", (e) => window.__jsErrors.push(String(e.reason)));
  addEventListener("load", () => {
    document.documentElement.dataset.jsErrors = JSON.stringify(window.__jsErrors);
  });
</script>
```

```bash
# 1. render and dump the DOM (add --no-sandbox only in containers lacking user namespaces)
chrome-headless-shell --disable-gpu --enable-logging=stderr --v=0 \
  --virtual-time-budget=3000 --dump-dom file:///path/artifact.html > dom.html 2> chrome.err
grep -q 'data-js-errors="\[\]"' dom.html

# 2. screenshot, then look at it
chrome-headless-shell --disable-gpu --window-size=1400,1500 \
  --virtual-time-budget=3000 --screenshot=shot.png file:///path/artifact.html
```

Interaction test: copy the file, append a script before `</body>` that clicks a toggle and dispatches a click on a store node, dump the DOM, and assert the expected classes and headings are present.

```js
document.querySelector("#toggles button[data-abl=retrieval]").click();
document.querySelector("#diagram .dbox.kbbox").dispatchEvent(
  new MouseEvent("click", { bubbles: true })
);
```

Assertions to grep for: the lane has the `removed` class, the detail heading names the store, the store has the `sel` class.

## 6. Extracting a paper table

Fetch the paper's HTML, find the table by its caption, and print cells with math converted to its alt text. Do not read a table from a search snippet.

```python
import html
import re
from html.parser import HTMLParser


def clean(cell):
    cell = re.sub(
        r"<math.*?</math>",
        lambda m: " " + (re.findall(r'alttext="([^"]*)"', m.group(0)) or [""])[0] + " ",
        cell,
        flags=re.S | re.I,
    )
    text = re.sub(r"<[^>]+>", "", cell)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


class _TableGridParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.grid = []
        self._row_idx = -1
        self._col_idx = 0
        self._in_cell = False
        self._colspan = 1
        self._rowspan = 1
        self._buf = []

    def _ensure_row(self, r):
        while len(self.grid) <= r:
            self.grid.append([])

    def _ensure_col(self, r, c):
        self._ensure_row(r)
        while len(self.grid[r]) <= c:
            self.grid[r].append(None)

    def handle_starttag(self, tag, attrs):
        t = tag.lower()
        if t == "tr":
            self._row_idx += 1
            self._col_idx = 0
            self._ensure_row(self._row_idx)
        elif t in ("td", "th"):
            attr = {k.lower(): v for k, v in attrs}
            self._colspan = max(1, int(attr.get("colspan") or 1))
            self._rowspan = max(1, int(attr.get("rowspan") or 1))
            self._buf = []
            self._in_cell = True

    def handle_data(self, data):
        if self._in_cell:
            self._buf.append(data)

    def handle_endtag(self, tag):
        if tag.lower() in ("td", "th") and self._in_cell:
            self._in_cell = False
            text = re.sub(r"\s+", " ", "".join(self._buf)).strip()
            r = self._row_idx
            self._ensure_row(r)
            while self._col_idx < len(self.grid[r]) and self.grid[r][self._col_idx] is not None:
                self._col_idx += 1
            c = self._col_idx
            for dr in range(self._rowspan):
                for dc in range(self._colspan):
                    self._ensure_col(r + dr, c + dc)
                    self.grid[r + dr][c + dc] = text
            self._col_idx += self._colspan


def _find_table_for_caption(page, caption):
    for pattern, cap_pattern in (
        (r"<figure\b.*?</figure>", r"<figcaption\b.*?</figcaption>"),
        (r"<table\b.*?</table>", r"<caption\b.*?</caption>"),
    ):
        for match in re.finditer(pattern, page, flags=re.S | re.I):
            block = match.group(0)
            caps = re.findall(cap_pattern, block, flags=re.S | re.I)
            if any(caption in clean(c) for c in caps):
                tbl = re.search(r"<table\b.*?</table>", block, flags=re.S | re.I)
                if tbl:
                    return tbl.group(0)
    raise ValueError(f"caption not found in any table or figure: {caption!r}")


def table_rows(page, caption):
    table_html = _find_table_for_caption(page, caption)
    normalized = re.sub(
        r"<math.*?</math>",
        lambda m: " " + (re.findall(r'alttext="([^"]*)"', m.group(0)) or [""])[0] + " ",
        table_html,
        flags=re.S | re.I,
    )
    parser = _TableGridParser()
    parser.feed(normalized)
    width = max((len(row) for row in parser.grid), default=0)
    return [[cell or "" for cell in row] + [""] * (width - len(row)) for row in parser.grid]
```

## 7. Pre-handover checklist

- [ ] Every number traced to a source table or a computation
- [ ] Two derived numbers recomputed by hand
- [ ] Every component has paper, code and discrepancy blocks, even when a block says "nothing to note"
- [ ] Caps listed per variant with the unit stated
- [ ] Code-only components drawn apart and dashed
- [ ] The know-by-heart box matches the final tables
- [ ] Rendered with no script errors, one interaction tested per control
- [ ] Screenshot reviewed for clipped lanes and overlapping labels
- [ ] Not-verified list at the bottom is complete

## 8. Probe skeleton

Run it from a scratch directory, not from the repository under study, with the libraries installed for the run only.

```bash
mkdir -p /tmp/probe && cd /tmp/probe
uv run --with rank_bm25 --with jieba python probe.py
```

```python
import json
import pathlib
import re
import statistics

import jieba
from rank_bm25 import BM25Okapi

DATA = pathlib.Path("/path/to/data")
THRESHOLDS = (50, 20, 5)
TOP_K = 2
SPLIT = re.compile(r"[；;。\n]+")

stopwords = set((DATA / "stopwords.txt").read_text(encoding="utf-8").splitlines())


def tokenize(text):
    tokens = jieba.cut(text.lower())
    return [t for t in tokens if t not in stopwords]


def load_records(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


records = load_records(DATA / "index.jsonl")
names = [r["name"] for r in records]
channels = {
    "keywords": BM25Okapi([tokenize(r["keywords"]) for r in records]),
    "summary": BM25Okapi([tokenize(r["summary"]) for r in records]),
}
items = load_records(DATA / "benchmark.jsonl")

hits = {t: [] for t in THRESHOLDS}
for item in items:
    found = {t: set() for t in THRESHOLDS}
    for sentence in SPLIT.split(item["description"]):
        query = tokenize(sentence)
        if not query:
            continue
        for index in channels.values():
            scores = index.get_scores(query)
            ranked = sorted(zip(names, scores), key=lambda p: -p[1])
            for t in THRESHOLDS:
                found[t].update(n for n, s in ranked[:TOP_K] if s > t)
    for t in THRESHOLDS:
        hits[t].append(len(found[t]))

for t in THRESHOLDS:
    with_hit = sum(1 for n in hits[t] if n)
    mean = statistics.mean(hits[t])
    print(f"threshold {t}: items with a hit {with_hit}/{len(items)}, mean {mean:.2f}")
```

Print the library versions next to the output and keep the script path in the artifact's provenance table.

## 9. Numeric audit

```python
def fits(percent, n, places=2):
    if n <= 0:
        raise ValueError(f"n must be positive, got {n}")
    tol = 0.5 * 10 ** -places + 1e-9
    k = round(percent * n / 100)
    if 0 <= k <= n and abs(100 * k / n - percent) <= tol:
        return k
    return None


def common_denominators(values, limit=3000):
    found = []
    for n in range(2, limit + 1):
        if all(fits(v, n) is not None for v in values):
            found.append(n)
    return found


def relative_change(new, base):
    if base == 0:
        raise ValueError("relative_change is undefined for base == 0")
    return (new / base - 1) * 100
```

Use `fits` per cell against the nominal n, then against a short list of other plausible n. Use `common_denominators` for a column to tell "one odd cell" from "no single denominator".

## 10. Failure modes

| Symptom | Cause | Guard |
|---|---|---|
| A number that matches nothing | Taken from a snippet or from memory | Extract from the source table |
| "The system does X" with no witness | Paper and code conflated | Three-block notes per component |
| A cap that is "3" and "5" in different places | Different defaults per language or config | List every config with its value |
| Rank flips between benchmarks | A mean hides the per-benchmark story | Show mean and per-benchmark max |
| A diagram nobody can defend | Components with no source | Source locator on every component |
| Retrieval looks decisive | The corpus overlaps the benchmark | See [DATASETS.md](DATASETS.md) leakage section |
| A threshold nobody can justify | A score threshold applied to a sum that grows with query length | Sweep it on real data and report the distribution |
| A type or keyword lookup returns everything | Substring match against the whole record, including its own field names | Probe it and count matches per query |
| A derived reference set is mostly noise | The generating script matched substrings | Whole-word check against the source and a look at the most frequent entries |
| An explanation that reads fine and cannot be checked | Mechanics summarized instead of listed | The fixed form of [§6](SKILL.md#6-explain-each-component) |

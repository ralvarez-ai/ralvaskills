# Explainer recipes

## 1. The content file

One JSON file per video. The scene code reads facts from it; narration stays in its own file ([narration-writer](../narration-writer/RECIPES.md)).

```json
{
  "id": "topic-v1",
  "number": 1,
  "sources": {
    "spec": {"label": "Vendor spec, section 4", "kind": "source"},
    "book": {"label": "Author, Book (2008), chapter 2", "kind": "textbook"},
    "run": {"label": "Recorded run of 2026-11-02", "kind": "run"}
  },
  "scenes": [
    {"id": "intro", "chip": "SOURCE", "sources": ["spec"]},
    {"id": "example", "chip": "ILLUSTRATION", "sources": []}
  ],
  "facts": {
    "limit": {"value": 5, "source": "spec"}
  },
  "unchecked": ["Only one input was run.", "The order of steps was read from the spec, not measured."]
}
```

- A lint step can fail the build when a scene's chip is missing, when a chip is `SOURCE` or `REAL RUN` and the scene lists no source, or when a source key does not exist.
- `unchecked` holds what was not checked. A scene that states it is generated from the list only when the owner's rule allows a closing scene; otherwise the list stays in the file and each caveat sits beside its claim.

## 2. The contact sheet

Needs `ffmpeg` and `ffprobe`. `sections.json` is a list of `{id, start, end, seconds}` (the render writes it; see the engine skill). Record `end`/`seconds` before any trailing `FadeOut` so `AT = 0.97` samples the finished drawing even on short scenes, and use a temporary folder plus numbered filenames (`%03d.png`) so reruns never tile stale PNGs, scene IDs with `/` never break paths, and tiling works on Windows without `-pattern_type glob`.

```python
import json, math, subprocess, sys, tempfile
from pathlib import Path

video, sections, sheet = sys.argv[1:4]        # video.mp4 sections.json sheet.png
AT, COLS = 0.97, 3                            # 0.85 catches a late fade half drawn
rows_data = json.loads(Path(sections).read_text(encoding="utf-8"))
total = float(subprocess.check_output(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
    text=True,
).strip())
max_t = max(0.0, total - 0.05)

with tempfile.TemporaryDirectory() as tmp:
    for i, s in enumerate(rows_data):
        t = max(0.0, min(max_t, s["start"] + AT * s["seconds"]))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", video,
                        "-frames:v", "1", f"{tmp}/{i:03d}.png"], check=True)
    rows = math.ceil(len(rows_data) / COLS)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", f"{tmp}/%03d.png",
                    "-vf", f"scale=640:-1,tile={COLS}x{rows}:padding=6:color=0x202020",
                    "-frames:v", "1", sheet], check=True)
```

For labelled tiles, use `manim-architect/scripts/contact_sheet.py`. Read the sheet first, then open single frames of the dense scenes.

## 3. The cue and the length

```python
import re

def spoken_words(text, say):            # say: {"CTL": "C T L", ...}
    if not say:
        return len(text.split())
    pattern = re.compile(
        "|".join(rf"(?<!\w){re.escape(k)}(?!\w)" for k in sorted(say, key=len, reverse=True))
    )
    expanded = pattern.sub(lambda m: say[m.group(0)], text)
    return len(expanded.split())

def _check_phrase(text, phrase):
    if not phrase or text.count(phrase) != 1:
        raise ValueError(f"cue phrase {phrase!r} must appear exactly once")
    return text.index(phrase)

def cue_time(text, phrase, rate, lead, say):   # pre-audio fallback
    at = _check_phrase(text, phrase)
    return lead + spoken_words(text[:at], say) / rate

def scene_seconds(animation, text, rate, lead, tail, say):
    return max(animation, spoken_words(text, say) / rate + lead + tail)
```

Take `rate` from the narration script (measured), not from a constant in the scene code. The single-pass regex replaces longest keys first on whole-word boundaries (`(?<!\w)...(?!\w)`), so short terms like `"AI"` never corrupt `"wait"` and names with punctuation like `"STruC++"` still match.

With audio, skip the estimate: `scene_seconds = audio_seconds + lead + tail + hold` (default `hold` about 0.7 s, matching `manim-architect`), and compute cues proportionally against spoken word count:

```python
def cue_time_audio(text, phrase, audio_seconds, lead, say, early=0.3):
    total_words = spoken_words(text, say)
    if total_words == 0:
        return 0.0
    at = _check_phrase(text, phrase)
    before = spoken_words(text[:at], say)
    return max(0.0, lead + (before / total_words) * audio_seconds - early)
```

Word ratio is a fair stand-in when the engine gives no word timestamps; use the timestamps when it does. Write `durations` in the manifest when the audio is made (`ffprobe -show_entries format=duration`), so the renderer needs no audio library.

## 4. A scene plan table

| Scene | Idea (one line) | Drawing | Formula or code beside it | Chip | Sources | Cue phrases |
|---|---|---|---|---|---|---|
| intro | what we compute | the object, empty | none yet | SOURCE | spec | "starts with" |

Fill the table before any animation code. A row with no drawing is a scene to cut or split.

## 5. A video of recorded runs

For a video whose scenes show the results of a batch of runs (a benchmark, a search, a training sweep). The steps come before any scene plan.

1. **Pick the run by a rule, not by a look.** Write the rule down (best score, widest effect, cleanest story) and name the runner-up. If the owner overrides the pick, record the swap and why in the content file.
2. **Rebuild the numbers from the primary record** (database, logs, result files), not from a review. Compare with each review that covers the same runs. If they disagree, keep the later one, say which, and do not copy a withdrawn claim. Record both totals when they differ (for example cost from the database against the review).
3. **Mark each fact as recorded or inferred.** An inference (such as "probably a timeout" from a gap in a log) keeps its word "probably" on screen and in the content file, with the evidence beside it.
4. **Compare two batches on the items both completed.** Show the all-items total and the matched-subset total side by side. Name the items that explain any gap, for instance a run that failed with no grade. One run per arm means a few items are inside the noise of a rerun: say so in the comparison scene.
5. **Put a caveat where it changes the reading.** A comparison scene carries its own caveats (cost stop rules, what the spend leaves out). If the repository's rule is no closing caveat scene, keep the rest in the content file's `unchecked` list.
6. **Name the version of the thing measured.** A run is a release only when its tag says so; otherwise the footer says "development" and the chip stays `REAL RUN`.
7. **Draft, then final.** Render a low-quality draft, read the contact sheet, then render once at full size and add the voice. Report what was not verified: audio not listened to, a source not re-read, a lint script not run.

## 6. Facts from the source, with a drift check

A list on screen (the kinds of something, the tools of a service, the stores it supports) is read from a facts file, and a script
regenerates that file from the source, so the video never types it.

```python
def read(repo):                      # the source of truth: a schema, a folder, a registry
    tools = sorted(p.name.split(".")[0] for p in (repo / "contracts/tools").glob("*.json"))
    if sorted(ORDER) != tools:       # the ORDER shown is the video's choice; a new name stops the script
        raise SystemExit(f"the tools are {tools}: place the change in ORDER and in the narration")
    return {"tools": " · ".join(ORDER)}

# --check exits 1 when the committed file differs from read(repo): run it before every render
```

- The set comes from the source; the order and the grouping are the video's. A new or removed name stops the script and asks.
- Warn when the source's own documentation lacks a name the code has: a video can catch a stale README.

## 7. The shape of a scene

Pick the drawing from what the narration says, before any animation code.

| The narration says | Draw |
|---|---|
| a list of facts or settings | a table or cards |
| A, then B, then C; a request and its answer; who calls whom | the thing that moves along the path (lifelines and arrows) |
| a check that can fail | a list of checks the item passes, and one that bounces back with its reason |
| how parts sit together | layers or boxes with arrows between them |
| how much, how long | bars on one scale, with the range when it is one |
| what exists and what does not | columns by maturity |

A scene made only of text and a table needs a reason. Draw the movement in a flow; then the table, if any, sits beside it as the summary.

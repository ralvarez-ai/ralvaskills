# Website Concept Reference

Templates moved out of [SKILL.md](SKILL.md).

## Concept doc template (§8)

```markdown
# Concept: <name>

## One-line pitch
<the site in 15 words or fewer>

## Brief
- Purpose: <stage 1 picks>
- Audience: <stage 2 picks, primary first>
- Content inventory: <stage 3 picked sections; mark empty ones [deferred]>
- Tone: <stage 4 adjectives>
- Visual archetype: <stage 5 pick>

## Information architecture
<tree of pages/sections, max 2 levels deep; keep [deferred] sections marked without invented content>

## Sitemap
<one line per page: /path - purpose, nav level (1 or 2), indexable or noindex + reason; slug convention; top-level nav order; redirects/aliases. No invented pages - [deferred] sections get placeholder URLs marked [deferred]>

## Homepage strategy
<what the homepage does in 2-3 sentences - first impression, primary action, what the visitor leaves knowing>

## Sample copy voice
<2-3 sentences in the chosen voice - about section opener, or homepage tagline + subhead>

## What this concept sacrifices
<honest list of what's deprioritized vs. the other concepts - every concept trades something>

## Ascii homepage wireframe
<see §9>
```

## ASCII homepage wireframe example (§9)

Example for a terminal/CLI portfolio:

```
+------------------------------------------------------------------------------+
| ~ example.dev                                            [now] [writing] [/] |
+------------------------------------------------------------------------------+
|                                                                              |
|  jane doe                                                                    |
|  backend developer · tooling · open-source CLIs                              |
|                                                                              |
|  > currently building a small build-cache tool in Go                         |
|                                                                              |
|  --- recent ----------------------------------------------------------       |
|  2026-05-18  shipped: cachetool v0.3                                         |
|  2026-05-02  essay:   why I keep my tools in one repo                        |
|  2026-04-21  project: build-cache internals                                  |
|                                                                              |
|  --- projects --------------------------------------------------------       |
|  cachetool           incremental build cache               [→]               |
|  notes               short write-ups on tooling            [→]               |
|                                                                              |
+------------------------------------------------------------------------------+
| email · github · rss                                                         |
+------------------------------------------------------------------------------+
```

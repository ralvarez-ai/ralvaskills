---
title: Create the NotebookLM source corpus and video overview
priority: p2
section: ralvaskills
topics:
    - docs
    - video
    - notebooklm
---
Build a grounded source corpus for Gemini Notebook (NotebookLM) with `notebook-source-writer`, then generate the video overview.

Planned corpus under `docs/learning/ralvaskills/`:
- `00-overview.md`: what the catalogue and `rsk` CLI do, and the three ideas worth a video.
- `01-the-life-of-a-skill.md`: registry -> cache -> `.rsk/SKILL.md` -> agent adapter.
- `02-the-source-chain.md`: registry, git, path and local sources, and the trust rules.
- `03-the-publish-pipeline.md`: how CI diffs, tarballs, releases and publishes a skill.
- `04-progressive-disclosure.md`: why a description costs tokens every turn and the digest budget.
- `PROMPTS.md`: upload order, video/audio prompts, study questions and verification checks.

Video ideas:
- "The life of a skill: from registry to agent"
- "The source chain and trust model"
- "How the registry publishes a skill"
- "Progressive disclosure: what an agent loads and when"

Acceptance: `scripts/check_corpus.py docs/learning/ralvaskills --repo .` passes, `PROMPTS.md` has video and audio prompts, and the generated video overview is reviewed for citations, grounded numbers and code references.
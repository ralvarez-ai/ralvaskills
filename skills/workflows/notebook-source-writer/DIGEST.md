# Notebook Source Writer (digest)

Grounded Markdown source corpus for Gemini Notebook (NotebookLM) video/audio overviews.

## Always-on rules
- One doc, one idea; standalone subject (no "as shown above"). Ground every claim (`path:line`, doc path, command); label OBSERVED, DESIGNED, INFERRED, or ILLUSTRATION. Report code/doc mismatches.
- Never invent numbers, benchmarks, or test runs. Sections: Why it matters, Glossary, How it works, Non-obvious details, Worked example, Not verified, Recap (code excerpts <= 15 lines; narrator-ready arc).
- Output under `notebook/<slug>/` (`00-overview.md`, numbered docs, `PROMPTS.md`), outside `docs/` to avoid `docs_lint.py` collisions. Interview first (audience, scope, pinned commit, depth, language, output).
- Format: Cinematic (story-led) or Explainer with fixed 2D Visual Style (diagram-led; Visual Style applies to Explainer only). Define one flat 2D visual world; map flows to numbered diagrams, numbers to 2D charts, mechanisms to line schematics; cap generated illustrations.
- Add a Mermaid/ASCII flow + walking paragraph to pipeline/mechanism docs. Review draft producer notes before rendering; inspect rendered video for garbled labels, invented UI/code, style drift, wrong direction, or 3D/photoreal filler.
- Upload only corpus docs (never `PROMPTS.md`, README dumps, or raw code). Strip secrets/internal URLs. Run `scripts/check_corpus.py <dir> --repo .` before handover.

## Hard constraints
- Never describe planned behavior as built (label DESIGNED), put video scripts inside source docs, leave diagrams/tables without prose, fill technical videos with 3D/photoreal filler, or name private projects in a publishable corpus.

Full guide: invoke the notebook-source-writer skill.

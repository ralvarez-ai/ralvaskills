# D2 and Mermaid diagrams (digest)

Diagrams as code with the right GitHub surface: inline Mermaid fences inside doc pages, standalone .mmd for browsable diagrams, D2 rendered to committed SVG for complex ones.

## Always-on rules
- Pick the surface first: a diagram inside a doc page is an inline fenced Mermaid block (GitHub renders fences in place); a diagram browsed on its own is a .mmd (GitHub renders the file view); complex layouts, frames or styling are .d2 sources rendered to .svg and committed.
- Commit source and rendered artifact together; edit the source, never the SVG; never gitignore the .svg, it is what GitHub displays.
- Keep a `README.md` index in `docs/diagrams/` as the folder grows: one line per diagram (source -> artifact, what it shows).
- Pin the layout engine in the .d2 file (d2-config layout-engine: elk or dagre); ELK usually gives narrower columns on flow-like graphs.
- Check the aspect ratio after rendering (viewBox in the SVG); beyond ~4:1, restructure the layout instead of enlarging the canvas.
- One diagram, one surface: never maintain the same diagram in both Mermaid and D2.
- Render with the repo's diagram task or `d2 in.d2 out.svg` directly; run `d2 fmt` before committing.
- Mermaid labels are plain text: no HTML style tags (`<b>`, `<small>`) - the `htmlLabels:false` render standard escapes them into literal label text; use `<br/>` for line breaks.

## Hard constraints
- Never hand-edit a rendered .svg or commit a render whose source is missing.
- Never reference an external .mmd from a Markdown page expecting it to render; .mmd renders only as its own file view.
- Never install the stale oss.terrastruct.com/d2 module; upstream is github.com/d2lang/d2.

Invoke the full skill when: creating, rendering, or reviewing diagrams, .d2/.mmd sources, Mermaid fences, or diagram render tasks.

Full guide: invoke the d2-architect skill.

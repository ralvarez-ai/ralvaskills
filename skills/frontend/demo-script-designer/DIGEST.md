# demo-script-designer digest

Presenter-centric demo scripts: narrative flow, visual cues, progressive reveals, query-to-explanation alignment, redundancy audits.

## Always-on rules
- Scope first: audience, timebox, live vs recorded, mutability. Narrative over feature lists; arc: observe → understand → apply → verify.
- Name elements with purpose, e.g. `YI-100 (pump status indicator)`.
- Map each reference to a visible on-screen element.
- Explanations match the query: name the mechanism (parallelization, routing, lookup).
- Progress basic → complex → combined → edge cases. Stack elements only for a new insight.
- Conversational: contractions, direct address ("Watch", "Notice", "Observe"), short sentences.
- Commentary interprets significance, not mechanics; Bridge narration connects each non-final demo to the next with a *why*.
- Each demo has seven parts: Demo Setup, Visual Cue, Action/Query, Processing (2-3 sentences), Expected Responses (per state + fallback), Commentary, Bridge (non-final).
- Live resilience: fixture state + idempotent reset for write demos, fallback cues for slow/failing APIs or LLMs, per-section timeboxes + cut-line.

## Hard constraints
- Never point to something the audience can't see on screen.
- Don't claim a mechanism the query does not show (e.g. context-learning when tags are explicit).
- No redundancy: don't repeat the same query/capability in consecutive demos.

Invoke the full skill when: creating a live demo, a structured walkthrough, or turning a spec into a narrative; or when you need the progression table, anti-pattern examples or the review checklist.

Full guide: invoke the demo-script-designer skill.

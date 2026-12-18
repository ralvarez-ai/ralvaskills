# Agentic design, build, review and improve

Running UI work as a generator and evaluator loop with evidence. Part of [SKILL.md](SKILL.md); companion to [app-planner](../app-planner/SKILL.md), [mockup-architect](../mockup-architect/SKILL.md) and [app-reviewer](../../quality/app-reviewer/SKILL.md). Sources checked 2026-12-18 (links at the end).

## 1. Separate generation from evaluation

- **One agent builds, another grades.** Generation and grading are separate roles with separate prompts and success criteria; a generator never approves its own screen. Anthropic's long-running harness paired a generator with an evaluator that clicked through the running app and failed a sprint when any hard threshold was missed.
- **Write the criteria before generating.** "Is this beautiful?" gives inconsistent answers; "does this follow our principles for good design?" gives the evaluator something concrete to grade. Criteria cover design quality, originality, craft and functionality; weight design and originality higher when generic AI slop is the failure mode.
- **Use hard thresholds and detailed feedback.** If any criterion falls below its threshold, the iteration fails; send the failing evidence to the generator, not a vague "make it nicer".
- **Calibrate the evaluator.** A few-shot set of scored examples with breakdowns keeps scores aligned with the owner's taste and reduces drift across sprints and models.
- **Evaluate the running product, not the source.** The evaluator opens the app, clicks through real flows, forces loading, empty and error states, captures screenshots and measures the result. A clean code read is not evidence.

## 2. Context is the design system

Nielsen Norman Group's AI-native lifecycle work makes the point directly: UX context is necessary but not sufficient. AI needs the product, users, constraints and design system as context, and UX still has to decide what is worth building and evaluate what came out.

- **Provide up front:** top user tasks and flows, the target platform matrix ([PLATFORMS.md](PLATFORMS.md)), the product's own design system and token map, real content and sample data, accessibility and performance budgets, supported locales, themes and window sizes.
- **Name what is missing.** When a decision is not in the context, list the assumption and ask one question; do not invent a product convention silently.
- **Keep the product's system first.** A generic "good design" default never overrides the product's tokens, components or platform conventions. Distinctive direction lives in type, colour, composition and motion chosen for this product, not in layer-by-layer default widgets.
- **Six AI UX proficiencies to apply:** pick the right task for the agent, choose the right tool, provide the right context, delegate with scope, set the agent up for success, and check its work.

## 3. Design

1. **Research first.** Collect the product's own facts, platform guidelines and two or three real interface references; record sources and what each reference teaches.
2. **Flows before screens.** Write the top flows and unhappy branches ([FLOW.md](FLOW.md)), derive the screen map, and give each route an archetype ([LAYOUT.md](LAYOUT.md#2-page-archetypes)).
3. **State the direction and platform matrix.** Choose the visual direction ([VISUAL.md](VISUAL.md)), the target matrix ([PLATFORMS.md](PLATFORMS.md)) and the tokens; avoid unowned generic defaults such as a default system sans alone, timid evenly distributed colour or scattered micro-motion.
4. **Draw the two or three hardest screens** with real content in a dated mockup round ([mockup-architect](../mockup-architect/SKILL.md)); offer variants through `pv-bar` and recommend one. One question per round.
5. **Define the token mapping** from DTCG or semantic source to CSS, Compose/SwiftUI or platform roles before implementation starts.

## 4. Build

- **Order:** tokens, primitives, one thin vertical slice of the hardest flow, then remaining screens. Every step ends in something rendered and judged, not a batch of unverified components.
- **Verify at each step** across loading, error, empty, success, offline and permission-denied states, the platform size classes, light/dark/high contrast, 200% text scale, RTL, keyboard, touch and pointer.
- **Mockups decide; real components prove.** HTML mockups never import app code; Compose previews, Storybook or a running build verify the implementation. Capture visual regression baselines in one pinned environment and look at every changed baseline.
- **Keep budgets in the loop:** accessibility automation plus a manual keyboard and screen-reader pass, performance budgets on a production build, and no invented numbers for states that were not measured.

## 5. Review and improve

- **Evaluator procedure:** run the product, capture the manifest across widths, themes and states, walk each top flow with mouse, keyboard and touch or platform equivalents, then grade against the criteria with evidence. Findings are ranked by user effect and grouped by root cause; the product's own system is the first standard.
- **The loop:** failed threshold or open high-severity finding produces specific feedback, the generator fixes the shared cause (token, component or layout rule), the evaluator re-captures and re-grades. Stop when criteria pass and findings are resolved; record what remains unchecked.
- **Regression guard:** look-preserving changes get a pixel comparison; approved changes update the baseline only after a human or evaluator reviews the diff. Record structural decisions as ADRs.
- **Do not turn review into editing.** The reviewer proposes; a separate change task applies and re-runs the loop. Never use production data for evaluation.

## Sources

- Anthropic, Harness design for long-running application development: https://www.anthropic.com/engineering/harness-design-long-running-apps
- Anthropic frontend-design skill: https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md
- Microsoft frontend-design-review skill: https://github.com/microsoft/skills/blob/main/.github/skills/frontend-design-review/SKILL.md
- Nielsen Norman Group, The Role of UX in Agentic Software Factories: https://www.nngroup.com/articles/ux-agentic-software-factories/
- Nielsen Norman Group, AI for UX: Getting Started with 6 Core Proficiencies: https://www.nngroup.com/articles/ai-ux-getting-started/
- WCAG 2.2 quick reference: https://www.w3.org/WAI/WCAG22/quickref/

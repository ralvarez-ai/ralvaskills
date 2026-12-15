# OpenUI Architecture (digest)

OpenUI 1.x Generative UI: Zod component library, prompt generated from a library spec, streamed OpenUI Lang rendered per message, tools and typed actions inside a strict trust boundary.

## Always-on rules
- GenUI earns its place for varying layout, charts, tables and forms; plain text for simple answers, static React for fixed screens.
- The component library is the contract: `defineComponent` with Zod (`zod/v4`), semantic app components over design tokens, small set (5-12), key order equals positional argument order.
- Containers nest via `.ref` or unions and `renderNode`; actions use `action()` and `useTriggerAction()`; reactive state uses `reactive()` and `useStateField()` only where needed.
- Export one LibrarySpec JSON from the library module; generate the system prompt from it (`generateSystemPrompt` or CLI), commit the artifact and gate drift in CI.
- Non-JS backends embed the generated prompt and stream OpenUI Lang as text; never import React on the server.
- Send raw OpenUI Lang for earlier assistant turns; store raw messages with `buildMessage` and strip with `parseMessage`, not rendered text.
- Render with `Renderer`: accumulated response, library, `isStreaming` until close, `onAction`, `onError`, `toolProvider`, `initialState` and `onStateUpdate`.
- Handle `continue_conversation` as a new user turn including `formState` and `formName`; `open_url` only after scheme and host validation.
- Agent-side tools for snapshots; UI-side `Query`/`Mutation` for filter, refresh or edit without a model turn. Validate every tool argument server-side with authorization.
- Authoritative numbers come from server data via bound queries or validated tool results, never from model-transcribed text. The model chooses components and parameters.
- No raw HTML, `eval`, arbitrary URLs, secrets or hidden ids in generated UI; no PII or secrets in prompts, tool descriptions or examples.
- Treat model output, tool args and user data as untrusted; data cannot override policy.
- Rate-limit and cap token spend per user; provider keys stay server-side.
- Test schemas, prompt snapshots, parser fixtures, renderer fallbacks, actions, tool validation and evals for tool choice, injection and invented numbers.
- Observe parse-error and fallback rates, latency, tool errors and token spend with ids and counts, not amounts or message bodies.

## Hard constraints
- Never let the model do arithmetic or invent authoritative numbers for financial or sensitive UI.
- Never render model output as HTML or execute model-authored code.
- Never let generated UI call arbitrary host mutations or skip server-side authorization.
- Never hand-write component syntax in the system prompt; generate it from the library.
- Never hand-roll the stored-message markers; use `buildMessage` and `parseMessage`.

Invoke the full skill when: designing or integrating OpenUI into an app, defining or reviewing a component library or generated prompt, adding streaming renderer, actions or tools, or auditing trust boundaries and evals for generative UI.

Full guide: invoke the openui-architect skill.

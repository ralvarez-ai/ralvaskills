# OpenUI Architect - Recipes

Reference skeletons for the patterns described in [SKILL.md](SKILL.md). Adapt names and data
to the app; do not copy app-private details into reusable code.

## 1. Component library over the app design system

```tsx
// src/assistant/library.tsx
import {
  action,
  createLibrary,
  defineComponent,
  useIsStreaming,
  useTriggerAction,
} from "@openuidev/react-lang";
import { z } from "zod/v4";
import { Button, Card, Chart, Money, Table } from "@/design-system";

const MetricCard = defineComponent({
  name: "MetricCard",
  description: "One labelled money metric, formatted by the card.",
  props: z.object({
    label: z.string().describe("Short metric name"),
    amount: z.string().describe("Decimal string from a tool result"),
    currency: z.string().describe("ISO 4217 currency code"),
    tone: z.enum(["neutral", "positive", "negative"]).optional(),
  }),
  component: ({ props }) => (
    <Card tone={props.tone}>
      <span>{props.label}</span>
      <Money amount={props.amount} currency={props.currency} />
    </Card>
  ),
});

const FollowUp = defineComponent({
  name: "FollowUp",
  description: "Button that sends a follow-up user turn.",
  props: z.object({ label: z.string(), action: action().optional() }),
  component: ({ props }) => {
    const isStreaming = useIsStreaming();
    const trigger = useTriggerAction();
    return (
      <Button
        disabled={isStreaming}
        onClick={() => trigger(props.label, undefined, props.action)}
      >
        {props.label}
      </Button>
    );
  },
});

const Answer = defineComponent({
  name: "Answer",
  description: "Root container for one assistant answer.",
  props: z.object({
    title: z.string(),
    blocks: z.array(z.union([MetricCard.ref, FollowUp.ref])),
  }),
  component: ({ props, renderNode }) => (
    <Card>
      <h3>{props.title}</h3>
      {renderNode(props.blocks)}
    </Card>
  ),
});

export const library = createLibrary({
  root: "Answer",
  components: [Answer, MetricCard, FollowUp],
});

export const promptOptions = {
  preamble: "You compose answers for a finance app. Use only these components.",
  additionalRules: [
    "Call a tool for facts; never invent numbers.",
    "Use plain text when a component adds nothing.",
  ],
  examples: [
    `root = Answer("June cashflow", [spend])`,
    `spend = MetricCard("Spend", "1240.50", "USD", "neutral")`,
  ],
};
```

Rules for the schema:

- Zod key order is positional argument order in OpenUI Lang. Treat shipped prop order as
  append-only (append optional fields at the end only; never reorder, insert mid-object, or
  remove positional props in place; use a new component name or version-dispatch for breaking
  changes).
- `.describe()` text is prompt guidance for the model.
- Renderers format money, dates and percentages; the model passes decimal strings and codes.
- Minimal single-stat alternative for `MetricCard`:
  `component: ({ props }) => <Stat label={props.label} value={formatMoney(props.amount, props.currency)} />`
  (when wrapping a dedicated `<Stat>` primitive instead of `<Card>` + `<Money>`).
- Containers use `.ref` or unions so nesting is type-checked.

## 2. Export the spec and generate the prompt

```bash
# Export the library spec for the backend prompt generator.
npx @openuidev/cli@latest generate src/assistant/library.tsx --spec --out src/assistant/library.spec.json

# Optional: Thesys Gateway key when using that provider.
npx @openuidev/cli@latest generate-api-key
```

Generation options:

- In a React app, `library.prompt(promptOptions)` returns the system prompt at runtime/bundled time.
- On a Node backend, `generateSystemPrompt({ library: spec, promptOptions })` from
  `@openuidev/lang-core` takes the exported `LibrarySpec` JSON.
- On a Go or other non-Node backend, run the generator in `task gen`, commit the resulting
  prompt text and embed it (for example with `//go:embed`). Add a CI check that regenerates
  the prompt and fails on diff.
- Keep the spec and prompt in the same commit as library changes.

Server-side prompt generation:

```ts
import { generateSystemPrompt, type LibrarySpec } from "@openuidev/lang-core";
import spec from "./library.spec.json";

export const openuiInstructions = generateSystemPrompt({
  library: spec as LibrarySpec,
  promptOptions: {
    preamble: "You compose answers for a finance app. Use only these components.",
    additionalRules: ["Call a tool for facts; never invent numbers."],
  },
});
```

## 3. Stream the response and render in an existing chat

Server route (any OpenAI-compatible client; stream text deltas as they arrive):

```ts
const upstreamAbort = new AbortController();
const onRequestAbort = () => upstreamAbort.abort();
request.signal.addEventListener("abort", onRequestAbort, { once: true });

// Pass { signal: upstreamAbort.signal } to the provider completion call.
const encoder = new TextEncoder();
const body = new ReadableStream({
  async start(controller) {
    try {
      for await (const chunk of completion) {
        const text = chunk.choices[0]?.delta?.content;
        if (text) controller.enqueue(encoder.encode(text));
      }
      controller.close();
    } catch (err) {
      if (upstreamAbort.signal.aborted) {
        controller.close();
        return;
      }
      controller.error(err);
    } finally {
      request.signal.removeEventListener("abort", onRequestAbort);
    }
  },
  cancel() {
    upstreamAbort.abort();
  },
});
return new Response(body, {
  headers: {
    "Content-Type": "text/plain; charset=utf-8",
    "Cache-Control": "no-cache, no-transform",
    "X-Accel-Buffering": "no",
  },
});
```

Client message component:

```tsx
import { BuiltinActionType, Renderer, type ActionEvent } from "@openuidev/react-lang";
import { library } from "@/assistant/library";

function toModelMessage(event: ActionEvent) {
  const lines = [`User clicked: ${event.humanFriendlyMessage}`];
  if (event.formState) lines.push(`Form values: ${JSON.stringify(event.formState)}`);
  if (event.formName) lines.push(`Form: ${event.formName}`);
  return lines.join("\n");
}

export function AssistantMessage({ content, isStreaming, onSend, onError }) {
  const onAction = (event: ActionEvent) => {
    if (event.type === BuiltinActionType.ContinueConversation) {
      onSend({ display: event.humanFriendlyMessage, content: toModelMessage(event) });
    } else if (event.type === BuiltinActionType.OpenUrl) {
      const url = safeUrl(event.params?.url);
      if (url) window.open(url, "_blank", "noopener,noreferrer");
    }
  };
  return (
    <Renderer
      response={content}
      library={library}
      isStreaming={isStreaming}
      onAction={onAction}
      onError={onError}
    />
  );
}
```

Storage and restore:

```ts
import { buildMessage, parseMessage } from "@openuidev/react-lang";

const stored = buildMessage({
  content: rawLang,
  context: { formState },
  attributes: { library: "assistant@0.1.0" },
  end: true,
});

const { content, context, attributes } = parseMessage(stored);
// Persisted assistant turn: resend `content` (markers stripped) as assistant history, not `stored`.
```

Pass `initialState={context?.formState}` back to `<Renderer>` and update it with
`onStateUpdate`. Use `Renderer.Root` with `Content`, `QueryLoading`, `QueryError` and `Retry`
slots when generated components run UI-side queries.

## 4. UI-side queries with server validation

Prompt/tool declaration the model writes (schema documentation comes from the tool spec you
add to the prompt):

```openui-lang
result = Query("run_scenario", {currency: "USD", horizon_days: 90}, {points: []})
chart = ForecastChart("Projected balance", result.points, result.currency)
root = Answer("Scenario", [chart])
```

Client `toolProvider`:

```ts
const toolProvider = {
  async run_scenario(args: unknown) {
    const parsed = runScenarioArgs.parse(args);
    const res = await api.post(`/v1/profiles/${profileId}/scenarios/evaluate`, parsed);
    if (!res.ok) throw new Error("Scenario failed");
    return res.json();
  },
};
```

Server endpoint:

- Re-validate the body with the API schema, authorize the profile, clamp the horizon and
  amounts, and compute the result with domain use cases.
- Return typed JSON consumed by the renderer's components.
- Never trust the model's args because the browser called the endpoint. The model acts as
  another untrusted client.

UI-side read tools can be POST endpoints when they are computations, as long as they have no
side effects and follow the same auth, validation and rate limiting as reads.

## 5. Parser and streaming fixtures (Vitest)

```ts
import { createParser, createStreamingParser } from "@openuidev/react-lang";
import { describe, expect, it } from "vitest";
import { library } from "./library";

const schema = library.toJSONSchema();

const fixtures = [
  `root = Answer("June", [spend])\nspend = MetricCard("Spend", "1240.50", "USD")`,
];

describe("OpenUI library", () => {
  it.each(fixtures)("parses a valid program", (text) => {
    const result = createParser(schema, library.root).parse(text);
    expect(result.meta.errors).toEqual([]);
  });

  it("streams partial programs without throwing", () => {
    const parser = createStreamingParser(schema, library.root);
    for (const chunk of ['root = Answer("June", [', "spend])\nspend = MetricCard(", '"Spend", "1240.50", "USD")']) {
      expect(() => parser.push(chunk)).not.toThrow();
    }
  });

  it("reports unknown components with a structured code", () => {
    const result = createParser(schema, library.root).parse(`root = Nope("x")`);
    expect(result.meta.errors.map((e) => e.code)).toContain("unknown-component");
  });
});
```

Also test:

- Prompt/spec drift: regenerate in CI and diff against the committed artifact.
- Tool schemas: unknown fields rejected; another user's or profile's id rejected.
- Renderer fallbacks: parse failure shows text, streaming disables forms, form state round
  trips through `buildMessage` and `initialState`.
- Agent loop with a fake model streaming a canned OpenUI Lang response and a fake tool call.

## 6. Security review checklist

- [ ] Components are a closed whitelist; no raw HTML, `eval`, dynamic code or module loading.
- [ ] Every action URL is checked for an allowed scheme and host.
- [ ] System prompt, examples and tool descriptions contain no secrets, PII or tenant data.
- [ ] Tool arguments are validated and authorized server-side on every call.
- [ ] Tools are scoped to the signed-in user/profile; hidden ids stay server-side.
- [ ] Sensitive numbers come from server data via bound queries or validated tool results.
- [ ] User data and tool results are labelled as data in the prompt; injection cases are in the
  eval set.
- [ ] Provider keys live in server secrets; per-user rate and token limits exist.
- [ ] Message retention and logging policy avoids storing or emitting raw financial contents
  in logs.
- [ ] Generated components pass keyboard and axe checks.

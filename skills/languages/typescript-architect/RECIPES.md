# TypeScript Recipes

Reference snippets for the rules in [SKILL.md](SKILL.md). Pinned tool versions live in [STACK.md](STACK.md).

## `tsconfig.base.json`

```jsonc
{
  "compilerOptions": {
    "target": "ES2024",
    "lib": ["ES2024", "DOM", "DOM.Iterable"],
    "module": "preserve",
    "moduleResolution": "bundler",
    "verbatimModuleSyntax": true,
    "isolatedModules": true,
    "erasableSyntaxOnly": true,
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "exactOptionalPropertyTypes": true,
    "noImplicitOverride": true,
    "noFallthroughCasesInSwitch": true,
    "noPropertyAccessFromIndexSignature": true,
    "noEmit": true
  }
}
```

- Leaf apps inherit `noEmit: true` (the bundler emits).
- Referenced `composite: true` packages in a `tsc -b` graph override `noEmit` (remove it - `TS6310`) and set `"composite": true`, `"declaration": true`, `"emitDeclarationOnly": true`.
- Libraries and CLIs targeting Node directly switch to `"module": "nodenext"` and `"moduleResolution": "nodenext"`.

## Package `exports` map (`types` first)

```json
{
  "name": "@acme/core",
  "type": "module",
  "exports": {
    ".": {
      "types": "./dist/index.d.ts",
      "import": "./dist/index.js"
    },
    "./errors": {
      "types": "./dist/errors.d.ts",
      "import": "./dist/errors.js"
    }
  }
}
```

Always list `"types"` first in every conditional export entry; TypeScript stops at the first matching condition. Omit `"./*"` catch-alls so internal modules stay private.

## `#*` subpath imports

```json
{
  "imports": {
    "#*": "./src/*.ts"
  }
}
```

```ts
import type { OrderId } from "#domain/order.js";
import { parseOrder } from "#domain/order.js";
```

Subpath imports are native to Node.js and understood by TypeScript (`nodenext` and `bundler`) without maintaining separate `paths` aliases in both `tsconfig.json` and the bundler config. For emitted builds, point `"#*": "./dist/*.js"` (or use a condition map with `"types"` first).

## Zod boundary parse

```ts
import { z } from "zod";

const UserSchema = z.object({
  id: z.string().uuid(),
  email: z.string().email(),
  role: z.enum(["member", "admin"]),
});

export type User = z.infer<typeof UserSchema>;

export function parseUser(raw: unknown): User {
  return UserSchema.parse(raw);
}

// Or return a Result union when invalid input is expected:
export function safeParseUser(raw: unknown):
  | { ok: true; value: User }
  | { ok: false; error: z.ZodError } {
  const result = UserSchema.safeParse(raw);
  return result.success
    ? { ok: true, value: result.data }
    : { ok: false, error: result.error };
}
```

## Discriminated union + `assertNever`

```ts
export function assertNever(value: never): never {
  throw new Error(`Unhandled discriminated union member: ${String(value)}`);
}

type PaymentState =
  | { kind: "pending"; attempt: number }
  | { kind: "settled"; receiptId: string }
  | { kind: "failed"; reason: string };

export function describePayment(state: PaymentState): string {
  switch (state.kind) {
    case "pending":
      return `attempt ${state.attempt}`;
    case "settled":
      return `receipt ${state.receiptId}`;
    case "failed":
      return state.reason;
    default:
      return assertNever(state);
  }
}
```

## Explicit resource management (`using` / `await using`)

```ts
function openTempLock(path: string): Disposable {
  acquireLock(path);
  return {
    [Symbol.dispose]() {
      releaseLock(path);
    },
  };
}

async function openSession(): Promise<AsyncDisposable & { query: (sql: string) => Promise<void> }> {
  const conn = await connect();
  return {
    query: (sql) => conn.execute(sql),
    async [Symbol.asyncDispose]() {
      await conn.close();
    },
  };
}

export async function runJob(lockPath: string): Promise<void> {
  using _lock = openTempLock(lockPath);
  await using session = await openSession();
  await session.query("SELECT 1");
  // Released in reverse order on return or throw.
}
```

`using` / `await using` requires erasable support in your target runtime/bundler; verify `lib` includes `"ESNext.Disposable"` (or the target ES version exposing `Symbol.dispose` / `Symbol.asyncDispose`).

## `AbortSignal` and `Promise.withResolvers`

```ts
export async function fetchWithTimeout(
  url: string,
  callerSignal: AbortSignal,
  timeoutMs = 5_000,
): Promise<unknown> {
  const signal = AbortSignal.any([callerSignal, AbortSignal.timeout(timeoutMs)]);
  const response = await fetch(url, { signal });
  if (!response.ok) {
    throw new Error(`HTTP ${response.status} for ${url}`);
  }
  return response.json();
}

export function createGate<T = void>() {
  const { promise, resolve, reject } = Promise.withResolvers<T>();
  return { promise, resolve, reject };
}
```

Pass the caller's `AbortSignal` into every outbound call and combine it with `AbortSignal.timeout(...)` via `AbortSignal.any(...)` instead of manual `setTimeout` + `clearTimeout` boilerplate. Use `Promise.withResolvers<T>()` instead of lifting `let resolve` out of `new Promise(...)`.

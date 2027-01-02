---
name: kotlin-architect
version: 1.5.0
description: Kotlin 2.5 language and toolchain standards - K2 compiler, explicit API and null safety, sealed errors, structured concurrency and Flow, kotlinx.serialization, Gradle Kotlin DSL and version catalogs, KSP, ktlint and detekt, KMP-ready day-one library choices and seams. Use when writing, reviewing or scaffolding Kotlin JVM or multiplatform code.
---

# Kotlin Architect

Language and toolchain conventions for Kotlin services, CLIs, libraries and multiplatform modules. Targets **Kotlin 2.5.0** on the K2 compiler with Gradle 9 and JDK 17 or newer to run the compiler. Framework rules belong to their own skills: link [rest-api-architect](../../protocols/rest-api-architect/SKILL.md), [grpc-architect](../../protocols/grpc-architect/SKILL.md), [sql-architect](../../databases/sql-architect/SKILL.md) and [repo-tooling-architect](../../tooling/repo-tooling-architect/SKILL.md). Pinned versions in [STACK.md](STACK.md).

## 1. Language defaults

- **K2 only.** Kotlin 2.4 removed K1; do not keep `-language-version 1.x` or legacy compiler flags. Upgrade the Kotlin plugin instead of pinning old frontend behaviour.
- **`val` first, `var` only for local mutation.** Prefer immutable collections (`listOf`, `mapOf`, `setOf`) and `copy` on data classes over mutating shared state.
- **`sealed interface` for closed hierarchies**, so `when` is exhaustive without `else`. Use `enum class` with `entries` (never `values()`) when every case shares one shape and carries no payload.
- **`data class` for value carriers**, not for entities with behaviour or invariants that a constructor must reject. Use a regular class with a private constructor plus a factory when validation is needed. Avoid `Array`/`ByteArray` properties in `data class` (generated `equals`/`hashCode` uses reference equality `===`) - use `List<T>` / immutable byte wrappers (`ByteString`), or override with `contentEquals`/`contentHashCode`.
- **`@JvmInline value class` for domain ids and units** (for example `UserId`, `DurationMs`), with one factory that validates. Experimental full value classes (`-Xfull-value-classes`) are not production defaults.
- **Context parameters** are stable since 2.4. Use them for cross-cutting receivers; keep required dependencies as explicit parameters on public APIs.
- **Name-based destructuring** uses `(val x, val y)` and is stable in `only-syntax` mode; positional `val (x, y)` keeps position semantics. Prefer component names that match property names.
- **Keep the unused return value checker on** (default in `check` mode since 2.5): a call whose non-`Unit` result is discarded is a warning, not an invitation to add `also {}`. In `when` branches, use an empty block (`null -> {}`), never bare `Unit` (`null -> { Unit }`), which fails under `-Werror` as an unused expression.
- **Type discriminators instead of ints or raw strings:** use `enum class` or named `object` constants for tab indexes, picker sheets, status filters, wire field keys, and deep-link hosts rather than `Int` offsets or repeated string literals.
- **Explicit API mode for libraries** (`explicitApi()`): every public declaration states its visibility and return type. Applications may leave it off.
- **Expression bodies for single expressions**, block bodies for anything with more than one statement. Name arguments when a call has three or more parameters of the same type.
- **Named parameters at call sites**, trailing commas, 4-space indent, one statement per line. Public declarations carry KDoc; private helpers rarely do.

## 2. Null safety and errors

- **No `!!`** unless an invariant was just checked and the check cannot be expressed in the type system; put the reason in a comment. Prefer `?.`, `?:`, `checkNotNull`, `requireNotNull`.
- **No platform types across Java boundaries.** Annotate Java APIs with nullability (JSpecify on new code) so Kotlin sees `String?` or `String`, never `String!`.
- **Expected failures are sealed results**, for example `sealed interface ParseResult { data class Ok(...) ; data class Invalid(val error: DomainError) }`, not exceptions. Exceptions are for programmer errors and unrecoverable invariants.
- **`require`/`check`/`error`** express preconditions (`require` argument, `check` state, `error` unreachable). Do not catch them in production code.
- **`runCatching` swallows `CancellationException`.** Never wrap suspending work without rethrowing cancellation; use `try`/`finally` or `catch (e: CancellationException) { throw e }`.
- **Do not create exceptions for control flow.** A missing optional value is `null` or a sealed result, not a thrown "NotFound".
- **Override `equals`/`hashCode`/`toString`** through `data class` where possible; never rely on identity equality for domain values. Do not store raw `Array`/`ByteArray` inside a `data class` without overriding `equals`/`hashCode` via `contentEquals`/`contentHashCode` (otherwise `==`, `Map`/`Set` lookup, and `StateFlow` conflation silently fail).

## 3. Coroutines and Flow

- **Structured concurrency is mandatory.** Launch inside an owned `CoroutineScope` (injected lifecycle, request or service scope), never `GlobalScope`.
- **`coroutineScope` waits and propagates failures; `supervisorScope` isolates independent children.** Choose the failure model explicitly instead of catching around `launch`.
- **Inject dispatchers** (`CoroutineDispatcher` or `Dispatchers` wrapper) so tests substitute `StandardTestDispatcher`. Use `Dispatchers.IO` for blocking I/O, `Dispatchers.Default` for CPU work, `Dispatchers.Main` only for UI.
- **`runBlocking` only in `main` entry points and tests.** Test coroutines with `runTest`, advance virtual time, and never sleep.
- **Suspending code is cooperative:** long CPU loops call `ensureActive()` or `yield()`; blocking calls run on `Dispatchers.IO` or via `runInterruptible`.
- **`Flow` is cold; `StateFlow` is hot state; `SharedFlow` is hot events.** Expose `Flow`/`StateFlow` from APIs, not `Channel` unless you need a single-consumer queue. Collect in the caller's scope, not a fire-and-forget `launch` inside the producer. Default `MutableSharedFlow()` (`replay = 0`, `extraBufferCapacity = 0`) makes `tryEmit` return `false` and silently drop events when no collector is suspended - set explicit `extraBufferCapacity`/`onBufferOverflow`, or expose a buffered `Channel` via `receiveAsFlow()` for single-consumer events. Remember `Flow.catch {}` is upstream-only (never catches downstream `collect`), and wrapping `emit()` in `try/catch` inside `flow {}` breaks exception transparency.
- **`flowOn` changes only upstream context.** Downstream collection runs in the collector's context; do not add `flowOn(Dispatchers.IO)` expecting to move the consumer.
- **Timeouts and cancellation propagate:** use `withTimeout` around slow operations, let `CancellationException` unwind, and close resources in `finally` or `use`. Two traps: (1) `suspend` cleanup in a cancelled coroutine's `finally` immediately throws `CancellationException` unless wrapped in `withContext(NonCancellable) { ... }` (never `launch(NonCancellable)`); (2) `TimeoutCancellationException` extends `CancellationException`, so an uncaught `withTimeout` inside a child coroutine is treated as normal cancellation (or cancels the enclosing scope when rethrown) - use `withTimeoutOrNull` or catch `TimeoutCancellationException` before `CancellationException`.

## 4. Serialization and boundaries

- **kotlinx.serialization only in new Kotlin code.** `@Serializable` DTOs live at the edge (HTTP, queue, file, config) and map into domain types; do not annotate domain entities with wire concerns.
- **Configure `Json` once**, explicitly: `ignoreUnknownKeys`, `encodeDefaults`, `explicitNulls`, and `coerceInputValues` set on purpose. Defaults change behaviour silently across versions, and `ignoreUnknownKeys = true` ignores unknown JSON keys only - unknown enum values still throw `SerializationException` unless `coerceInputValues = true` pairs with a default fallback (or a custom serializer maps unknowns).
- **Name wire fields with `@SerialName`** when the contract is `snake_case`; keep Kotlin property names idiomatic. `@Transient` is the explicit exclusion.
- **Sealed polymorphism** uses a stable class discriminator (`@JsonClassDiscriminator`) and only sealed/object or registered subclasses. Avoid open polymorphism unless a custom module is required.
- **No Gson, Jackson or Moshi in new Kotlin code** (reflection and null-platform leaks); keep them only for Java-interop modules already using them.
- **Value classes need a serializer** when they appear in DTOs: `@Serializable @JvmInline value class` generates one and needs no `SerializersModule`, whereas unannotated domain value classes registered in a `SerializersModule` still fail compilation unless DTO fields use `@Contextual` (or `@UseContextualSerialization`). Keep one serializer per id type rather than unwrapping it across the boundary.
- **OpenAPI Generator clients, R8 keep rules, and RFC 4180 CSV/TSV escaping:** see [RECIPES §1](RECIPES.md#1-serialization-edge-cases-4).

## 5. Structure and dependencies

- **Package by feature, then by layer inside a feature.** A pure domain package has no framework imports and no annotations from DI, serialization or transport.
- **Ports are interfaces declared where consumed** (see [hexagonal-architecture](../../design/hexagonal-architecture/SKILL.md) and [ddd-architect](../../design/ddd-architect/SKILL.md)); adapters implement them with technology names.
- **Constructor injection over service locators.** Prefer **Koin 4 or manual DI** in any code that may later share a Kotlin Multiplatform module; treat Hilt/Dagger as Android/JVM-only adapters pinned to the platform edge, never in the domain.
- **`internal` for module internals.** A published library exposes only its public API; do not rely on `@PublishedApi`.
- **Singletons are `object` only when stateless and side-effect free on class load.** Stateful singletons are injected instances.
- **No `utils`/`common` dumping ground.** Top-level functions are fine for stateless extensions in the owning package; move shared behaviour to a named type once it has dependencies or meaning.

## 6. Gradle and build

- **Kotlin DSL only** (`.gradle.kts`), Gradle 9.x, Kotlin Gradle plugin 2.5.0 matching the compiler.
- **Version catalogs in `gradle/libs.versions.toml`** for every dependency and plugin; no hardcoded coordinates or dynamic versions (`latest.release`, `+`).
- **`jvmToolchain(21)` or the oldest JDK your deployment supports** (25 LTS is the current LTS). The Kotlin 2.5 compiler itself requires JDK 17+; do not run builds on 8/11.
- **Repositories in `settings.gradle.kts`** under `dependencyResolutionManagement` with `FAIL_ON_PROJECT_REPOS`; plugin repositories in `pluginManagement`.
- **Convention plugins in an included `build-logic` build** instead of `subprojects {}` or copy-pasted blocks. Keep modules small; share configuration, not source.
- **KSP over KAPT.** KAPT is legacy; migrate annotation processors to KSP and version it independently of the Kotlin plugin (see [STACK.md](STACK.md)).
- **Turn on `allWarningsAsErrors = true`** and configuration cache; opt in to experimental compiler features per declaration with `@OptIn`, not with repo-wide `-opt-in`.
- **Gradle 9 codegen ordering, default-param visibility under `-Werror`, R8/AGP compatibility, Compose plugin, and dependency locking:** see [RECIPES §2](RECIPES.md#2-gradle-9-build-recipes-6).

## 7. Testing

- **`kotlin.test` with JUnit 5** (or Kotest 6 when the team already uses it). Put shared test fixtures in a test-only module or `testFixtures`, not in `main`.
- **Coroutine tests use `runTest`** with injected `TestDispatcher`s. `delay` is virtual; never add wall-clock sleeps to wait for a coroutine.
- **Flow assertions with Turbine** (`test { awaitItem() ... awaitComplete() }`) instead of collecting into a list and polling.
- **Fakes over mocks at boundaries.** MockK only for interfaces or final classes you cannot fake; never mock data classes or value objects. For HTTP unit tests inside `runTest`, prefer `ktor-client-mock` `MockEngine` (KMP-compatible and keeps virtual time intact); real OS-thread TCP servers (`com.sun.net.httpserver.HttpServer`, MockWebServer) desync socket latency from `runTest` virtual `delay`/`withTimeout` and tie tests to the JVM, so reserve loopback servers for integration tests.
- **Integration tests own their data** and use Testcontainers or a temporary directory; no shared mutable database. See [test-designer](../../quality/test-designer/SKILL.md) for tiering and parallelism.

## 8. Tooling and gates

- **Format with ktlint**, lint with detekt; both run in the editor and in CI, not in commit hooks. Commit the config files (`.editorconfig`, `detekt.yml`). On Kotlin 2.5 + Gradle 9, Detekt 2.x (`dev.detekt`) replaces 1.x: use `config.validation: true`, `LongMethod.allowedLines` (not `threshold`), drop the legacy `build:` block, and place `@file:Suppress("MatchingDeclarationName")` at file scope (class-level suppression is ignored).
- **Watch ktlint vs Detekt length:** ktlint wrapping long named-argument calls easily pushes functions past Detekt's 80-line `LongMethod` limit; decompose sub-helpers early. On Gradle 9+, run `ktlintFormat` and `ktlintCheck` (or `check`) sequentially - passing both in one invocation can race check before format finishes. For Roborazzi on Gradle 9+, set `separateOutputDirs.set(true)` to avoid task-input collisions.
- **CI runs `./gradlew check`** (compile with warnings as errors, tests, ktlint, detekt) as separate jobs or distinct steps; pass `--no-daemon` in containers and keep the Gradle cache warm.
- **Pin the toolchain with mise or wrapper**: Gradle wrapper checked in, JDK version in `mise.toml` (see [repo-tooling-architect](../../tooling/repo-tooling-architect/SKILL.md)).
- **`explicitApi()` and `-Xexplicit-api=strict`** for published libraries; consumers should never need reflection to discover the public surface.
- **Warnings are not debt:** treat deprecations from the Kotlin/JDK toolchain as failures before upgrading, not after.

## 9. Java interop

- **Use `@JvmStatic`, `@JvmOverloads`, `@JvmField` and `@JvmName` only at the Java boundary**, in a small compat layer. Idiomatic Kotlin callers should not need them.
- **Default arguments do not generate Java overloads**; annotate with `@JvmOverloads` when Java callers must omit parameters.
- **Kotlin read-only collections are not immutable at runtime.** If an API promises immutability, copy on entry or document the guarantee; do not expose a mutable backing collection.
- **Never return platform types or expose Kotlin `Nothing`/unsigned types blindly to Java**; map them at the boundary.

## 10. Kotlin Multiplatform

- **Pick KMP-compatible libraries on day one, even in a single-target app** (Ktor, `kotlinx.serialization`, Koin/manual DI, KMP Room/SQLDelight, `kotlinx-datetime`, `Long`/pure-Kotlin decimal, DataStore, AndroidX `ViewModel`). Full comparison table in [RECIPES §3](RECIPES.md#3-kotlin-multiplatform-migration--packaging-10).
- **Never pass `android.content.Context` into repositories, API clients or ViewModels.** Keep platform-only APIs behind small edge interfaces; `commonMain` uses Kotlin stdlib and `kotlinx` libraries only, never `java.*` or `android.*`.
- **Do not start multiplatform without a second real target.** Share a pure `commonMain` domain module first; prefer interfaces plus injected platform implementations over `expect`/`actual` (reserve `expect`/`actual` for thin `platform/` bindings).
- **Refactor shape (`:shared`), default target hierarchy, KAR format, and Swift export Beta notes:** see [RECIPES §3](RECIPES.md#3-kotlin-multiplatform-migration--packaging-10).

## 11. UI mockups and redesign limits

Out of scope for the language layer - see:
- [ui-ux-architect](../../frontend/ui-ux-architect/SKILL.md) (and [MOBILE.md](../../frontend/ui-ux-architect/MOBILE.md)) for navigation, reach, gestures, surfaces, keyboard, and mobile accessibility.
- [mockup-architect](../../frontend/mockup-architect/SKILL.md) for the dated HTML mockup workflow, tokens, `pv-bar` axes, and device frames (360dp Android / 390 iOS / 1440px desktop).
- [android-architect](../../frameworks/android-architect/SKILL.md) for Jetpack Compose theme role mapping, `@Preview` + Paparazzi/Roborazzi catalogues, and OS redesign boundaries (system bars, splash, notifications, widgets, system chrome).

## 12. Out of scope

- **Android UI, Jetpack Compose, storage, auth and lifecycle** → see [android-architect](../../frameworks/android-architect/SKILL.md); keep domain and data modules free of `android.*`.
- **HTTP frameworks (Ktor, Spring) and persistence (Exposed, JDBC)** → use [rest-api-architect](../../protocols/rest-api-architect/SKILL.md), [grpc-architect](../../protocols/grpc-architect/SKILL.md) and [sql-architect](../../databases/sql-architect/SKILL.md) for the contract; this skill covers the Kotlin layer.
- **Gradle internals and publishing pipelines** → [repo-tooling-architect](../../tooling/repo-tooling-architect/SKILL.md); **container images** → [docker-architect](../../infra/docker-architect/SKILL.md).

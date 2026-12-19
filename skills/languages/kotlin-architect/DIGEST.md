# kotlin-architect (digest)

Kotlin 2.5 language and toolchain standards for JVM and multiplatform code.

## Always-on rules
- K2 compiler only; Kotlin 2.5 on Gradle 9; JDK 17+ to run the compiler, toolchain pinned to the deployment target (21 or 25 LTS).
- `val` first, immutable collections, `data class` for value carriers, `sealed interface` for closed hierarchies with exhaustive `when`, `enum entries` not `values()`, no bare `Unit` in `when` branches, typed enums/constants over `Int` indexes or repeated strings.
- `@JvmInline value class` for domain ids and units with validating factories.
- `require`/`check`/`error` for preconditions; sealed results or typed errors for expected failures; exceptions only for bugs.
- No `!!` without a checked invariant; no platform types across Java boundaries.
- Structured concurrency: own the `CoroutineScope`, never `GlobalScope`, inject dispatchers, `runBlocking` only at entry points and tests.
- `Flow` cold, `StateFlow` state, `SharedFlow` events; `flowOn` affects upstream only; no sleeping in tests.
- kotlinx.serialization DTOs at the edge only; configure `Json` explicitly; no Gson/Jackson in new Kotlin; guard OpenAPI `Serializer` config with `AtomicBoolean`, map `AnyType -> JsonElement`, `enumPropertyNaming = UPPERCASE`, and R8-keep internal `@Serializable` models too.
- Package by feature; pure domain without framework imports; constructor injection, DI only at the composition root; `internal` for module internals.
- Gradle Kotlin DSL with version catalogs and `build-logic` convention plugins; no dynamic versions; KSP over KAPT; `allWarningsAsErrors`; Detekt 2 (`dev.detekt`, `allowedLines`, `@file:Suppress`) on Kotlin 2.5 + Gradle 9.
- `explicitApi()` for libraries; `kotlin.test` + JUnit 5, `runTest`, Turbine; fakes over mocks.
- KMP only with a second real target; pure `commonMain`; interfaces over `expect`/`actual`; keep `expect`/`actual` as thin bindings.
- KMP-ready day one: Ktor, kotlinx.serialization, Koin/manual DI, KMP Room or SQLDelight, kotlinx-datetime, Long minor units or a KMP decimal library, DataStore, AndroidX ViewModel; never pass `Context` into repositories, API clients or ViewModels; isolate Keystore, BiometricPrompt, Glance and WorkManager behind edge interfaces.
- Kotlin UI mockups use the HTML mockup round with tokens mapped to `MaterialTheme` roles; capture existing Android/desktop screens instead of redrawing; Compose `@Preview` plus Paparazzi/Roborazzi for component catalogues.
- Redesign scope is layered: custom app content is fully redrawable, Material 3 is themeable or replaceable, system bars/splash are limited, and notifications, widgets, keyboard and system dialogs follow OS templates.

## Hard constraints
- Never `GlobalScope`, `runCatching` over suspending work without rethrowing cancellation, or `delay` as synchronization.
- Never `!!` to silence a nullable without a checked invariant.
- Never annotate domain entities with serialization or DI annotations.
- Never a framework or Android import in a domain package.
- Never hardcoded or dynamic dependency versions in Gradle build files.
- Never put Hilt/Dagger, `java.math.BigDecimal`, `java.time`, platform storage types or `android.*` in code that may move to `commonMain`; isolate them behind edge interfaces.

Invoke the full skill when: writing, reviewing or scaffolding Kotlin JVM or multiplatform code, or configuring its Gradle, KSP, ktlint or detekt setup.

- Android/Compose/Room/SQLCipher/auth/Play rules live in `android-architect`.

Full guide: invoke the kotlin-architect skill.

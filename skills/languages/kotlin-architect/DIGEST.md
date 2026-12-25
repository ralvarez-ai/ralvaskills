# kotlin-architect (digest)

Kotlin 2.5 language and toolchain standards for JVM and multiplatform code.

## Always-on rules
- K2 compiler, Kotlin 2.5 on Gradle 9, JDK 17+ build / 21 or 25 LTS target. `val` first, immutable collections, `data class`, `sealed interface` + exhaustive `when`, `enum entries`, no bare `Unit`, typed constants over indexes/magic strings, `@JvmInline value class` for ids/units.
- `require`/`check`/`error` for preconditions; sealed/typed errors for expected failures; no `!!` without checked invariant or Java platform types.
- Structured concurrency: own `CoroutineScope`, inject dispatchers, `Flow`/`StateFlow`/`SharedFlow` (explicit buffer, `flowOn`/`catch` upstream only), `withContext(NonCancellable)` cleanup, `withTimeoutOrNull` or catch `TimeoutCancellationException` first; no sleeping in tests.
- Edge-only `kotlinx.serialization` (explicit `Json` incl. `coerceInputValues` for unknown enums, `@Contextual` with `SerializersModule` for unannotated value classes, OpenAPI `AtomicBoolean` guard, `AnyType -> JsonElement`, `UPPERCASE` enums, R8-keep internal models).
- Feature packages, pure domain, constructor DI, `internal` visibility, `explicitApi()` for libs. Gradle Kotlin DSL + catalogs + `build-logic` + KSP + `allWarningsAsErrors` + Detekt 2 (`dev.detekt`); `kotlin.test`/JUnit 5/`runTest`/Turbine/fakes/`MockEngine` (no real `HttpServer` in `runTest`).
- KMP-ready day one: Ktor, `kotlinx.serialization`, Koin/manual DI, KMP Room/SQLDelight, `kotlinx-datetime`, `Long`/KMP decimal, DataStore, AndroidX `ViewModel`; isolate platform capabilities behind edge interfaces.
- UI mockups map tokens to `MaterialTheme` roles; capture existing screens; `@Preview` + Paparazzi/Roborazzi for catalogs.

## Hard constraints
- Never `GlobalScope`, `runCatching` swallowing cancellation, `launch(NonCancellable)`, `delay` sync, raw `Array`/`ByteArray` in `data class` without `contentEquals`/`contentHashCode`, unchecked `!!`, serialization/DI on domain entities, `android.*` in domain, or dynamic Gradle versions.
- Never put Hilt/Dagger, `BigDecimal`, `java.time`, or platform storage in `commonMain`-candidate code.

Full guide: invoke the kotlin-architect skill.

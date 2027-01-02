# Kotlin Recipes & Toolchain Details

Detailed guidance and edge-case recipes extracted from [SKILL.md](SKILL.md). Pinned versions live in [STACK.md](STACK.md).

## 1. Serialization edge cases (§4)

### OpenAPI Generator Kotlin clients

- Guard `Serializer.kotlinxSerializationJsonConfiguration` with an `AtomicBoolean`: setting it twice throws `IllegalStateException`.
- Pass `enumPropertyNaming = UPPERCASE` to prevent `"value"` colliding with `val value: String`.
- Map `AnyType -> JsonElement` to prevent serialization ICEs.
- Isolate generated code in its own module and disable `explicitApi` / `allWarningsAsErrors` strictly there if generator templates emit JDK deprecations (such as `URLAdapter.kt`).

### R8 keep rules for `kotlinx.serialization`

Keep `**$$serializer`, `Companion`, and `serializer(...)` for both generated DTOs and internal `@Serializable` cache/local-persistence models, or release builds silently break serialization.

### Tabular exports (CSV/TSV)

When writing CSV/TSV without a library, quote fields per RFC 4180 (commas, quotes, CR/LF) and share column headers as constants.

## 2. Gradle 9 build recipes (§6)

### Codegen ordering

OpenAPI Generator 7.28+ takes a `DirectoryProperty` for `outputDir`. Wire `mustRunAfter(syncTask)` (or invoke codegen and `check` separately) so Gradle 9 does not fail on implicit input/output dependencies.

### Default-parameter visibility under `-Werror`

When a public constructor parameter defaults to a type from an `implementation` dependency (for example `CookieJar.NO_COOKIES`), caller modules hit `-Werror` warnings unless the dependency is exposed as `api` or declared in callers.

### R8/AGP compatibility & Compose compiler

- Check R8/AGP compatibility before advancing Kotlin ahead of bundled R8 (newer Kotlin triggers R8 metadata warnings).
- Compose compiler is a Kotlin plugin (`org.jetbrains.kotlin.plugin.compose`, 2.0+), not a separate compiler version; Android/Compose UI rules live in [android-architect](../../frameworks/android-architect/SKILL.md).

### Applications vs libraries

- Applications pin and verify dependencies (`dependencyLocking` and/or Gradle verification metadata).
- Libraries publish with explicit API and Dokka-generated docs.

## 3. Kotlin Multiplatform migration & packaging (§10)

### Day-one KMP-compatible library table

| Concern | Pick (KMP-ready) | Avoid in shared candidates |
|---|---|---|
| Networking | Ktor | Retrofit / OkHttp |
| Serialization | `kotlinx.serialization` | Gson / Moshi |
| DI | Koin 4 or manual DI | Hilt / Dagger |
| Persistence | Room (KMP setup) or SQLDelight | Android-only Room patterns |
| Time | `kotlinx-datetime` | `java.time` / `java.util.Date` |
| Money / decimals | `Long` minor units or pure-Kotlin decimal (e.g. `ionspin/bignum`) | `java.math.BigDecimal` |
| Key-value storage | DataStore | `SharedPreferences` |
| Presentation | AndroidX `ViewModel` | `AndroidViewModel` |

### Refactor shape

- Create `:shared` with `commonMain`, `androidMain` and `iosMain`.
- Move models, networking, persistence ports, repositories and ViewModels into `commonMain`.
- Implement platform interfaces (Keystore, BiometricPrompt, Glance, WorkManager) in each platform source set.
- Keep Compose in the Android app for a SwiftUI iOS path, or move Compose screens into `commonMain` for Compose Multiplatform.

### Target hierarchy, KAR & Swift export

- Use the default hierarchy template and declare only deltas per target.
- Kotlin 2.5 publishes libraries in the Kotlin Archive (KAR) format; consumers on older toolchains may need the compatibility publication until they upgrade.
- Swift export is Beta in 2.5, not a default consumer contract; keep Objective-C/Swift interop behind a narrow facade.

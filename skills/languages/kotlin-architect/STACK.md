# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, Gradle version catalog or wrapper owns the exact version - and treat only the major as a compatibility boundary.

| Dependency | Version | Purpose |
|---|---|---|
| kotlin | 2.5.0 | Compiler and standard library (K2) |
| gradle | 9.9.4 | Build tool; wrapper pinned per repo |
| openjdk | 21 LTS (17 minimum) | Runtime and toolchain; Kotlin 2.5 compiler requires JDK 17+ |
| kotlinx-coroutines | 1.11.0 | Structured concurrency and Flow |
| kotlinx-serialization | 1.13.0 | JSON and wire formats |
| kotlinx-datetime | 0.8.0 | Common time types for KMP; `java.time` on JVM |
| ksp | 2.3.16 | Symbol processing (replaces KAPT) |
| ktlint | 1.8.0 | Format and lint gate (Gradle plugin 15.0.1) |
| detekt | 2.0.0-alpha.8 (pre-release/alpha; 1.23.8 on older toolchains) | Static analysis (`dev.detekt` for Kotlin 2.5 + Gradle 9) |
| kotest | 6.3.0 | Optional assertion and test framework |
| mockk | 1.14.13 | Boundary mocks when a fake is impractical |
| turbine | 1.2.1 | Flow test assertions |
| koin | 4.2.2 | Composition-root DI when a framework is required |

## Notes

- **Kotlin 2.5.0 requires JDK 17+ to run the compiler** and supports Java 28 bytecode; the compiler error becomes mandatory in 2.5.20. Pin the Gradle wrapper and the JDK toolchain together.
- **KSP versions move independently** of the Kotlin plugin; use the latest stable line and keep annotation processors out of the domain.
- **ktlint and detekt run in the editor and CI gates**, not in commit hooks (per [repo-tooling-architect](../../tooling/repo-tooling-architect/SKILL.md)). Detekt `2.0.0-alpha.8` is pre-release/alpha: verify stability and latest release before pinning in production builds.

- **KMP-ready defaults from day one:** Ktor 3+ for HTTP, Koin 4 or manual DI, Room KMP-compatible setup or SQLDelight, `kotlinx-datetime`, `Long` minor units or a pure-Kotlin decimal library, DataStore, AndroidX `ViewModel`. Pin the chosen version in the project catalog; keep platform-only libraries behind edge interfaces.
- **Android-only dependencies** (AGP, Compose BOM, Room, SQLCipher, `desugar_jdk_libs`) are pinned in [android-architect](../../frameworks/android-architect/STACK.md).

_Last reviewed: 2026-12-18_
_Skill version at last review: 1.3.0_

# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `gradle/libs.versions.toml` or wrapper owns the exact version - and treat only the major as a compatibility boundary.

| Dependency | Version | Purpose |
|---|---|---|
| agp | 9.0.1 | Android Gradle Plugin (built-in Kotlin enabled) |
| compileSdk / targetSdk | 36 | Android SDK target paired with Compose BOM 2026.04.01 |
| minSdk | 24 | Minimum supported API level (Play Protect floor) |
| compose-bom | 2026.04.01 | Compose UI and Material 3 alignment for compileSdk 36 |
| desugar_jdk_libs | 2.1.5 | Core library desugaring for `java.time` on API 24-25 |
| androidx-room | 2.8.5 | Local SQLite persistence with KSP and `exportSchema = true` |
| androidx-sqlite | 2.7.0 | SQLite support API alongside SQLCipher |
| sqlcipher-android | 4.22.0 | `net.zetetic:sqlcipher-android` (AES-256, 16KB page aligned) |
| androidx-lifecycle-runtime-compose | 2.11.1 | `collectAsStateWithLifecycle()` and `repeatOnLifecycle` |
| androidx-navigation-compose | 2.9.6 | Compose navigation |
| androidx-compose-adaptive | 1.2.0 | Window size classes and list-detail scaffolds |
| androidx-datastore-preferences | 1.1.7 | Async preferences (pair with Tink if storing secrets) |
| androidx-biometric | 1.1.0 | BiometricPrompt and device-credential app lock |
| androidx-credentials | 1.5.0 | Credential Manager API for passkeys and passwords |
| androidx-work-runtime | 2.10.5 | Local scheduled reminders and background work |
| androidx-glance | 1.1.1 | Compose-based home-screen widgets |
| ktor-client | 3.x latest | KMP-ready HTTP client default (`ktor-client-core` + `ktor-client-okhttp` engine on Android) |
| okhttp | 5.3.0 | HTTP engine, interceptors, and 401 `Authenticator` (use `okhttp-bom` + `okhttp-android`/`okhttp-jvm`) |
| roborazzi | 1.81.0 | Compose screenshot testing (set `separateOutputDirs`) |
| robolectric | 4.18.1 | Local JVM Android unit test runner |

## Notes

- **Inherits base Kotlin toolchain versions** (Kotlin 2.5.0, Gradle 9, JDK 21, KSP, ktlint, detekt, Koin, kotlinx.*) from [kotlin-architect](../../languages/kotlin-architect/STACK.md).
- **KMP-ready defaults:** prefer Ktor 3+ (OkHttp engine on Android), `kotlinx.serialization`, Koin or manual DI, Room KMP-compatible setup or SQLDelight, `kotlinx-datetime`, `Long` minor units or a KMP decimal library, DataStore, AndroidX `ViewModel`; pin versions in the project catalog and keep Android-only libraries behind edge interfaces.
- **Never use deprecated libraries:** `androidx.security:security-crypto` (`EncryptedSharedPreferences` / `MasterKeys`) and `net.zetetic:android-database-sqlcipher` are retired; use direct Android Keystore AES-GCM (or DataStore + Tink) and `net.zetetic:sqlcipher-android`.
- **Compose BOM `2026.08.00+`** requires `compileSdk 37` and AGP `9.1.0`; keep BOM, `compileSdk`, and AGP aligned.

_Last reviewed: 2026-12-25_
_Skill version at last review: 1.5.0_

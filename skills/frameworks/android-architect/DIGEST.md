# android-architect (digest)

Native Android + Jetpack Compose (AGP 9, Kotlin 2.5, compileSdk/targetSdk 36, minSdk 24).

## Always-on rules
- AGP 9 built-in Kotlin: omit `kotlin-android`; configure `KotlinAndroidProjectExtension` in `build-logic`. Pair Compose BOM `2026.04.01` with SDK 36/AGP 9.0.1; enable `desugar_jdk_libs` when `minSdk < 26` uses `java.time`.
- Pure JVM `:core:{model,network,data}` (no `android.*`/`Context`); features never import `:core:{network,database}`.
- KMP-ready: Ktor (OkHttp), `kotlinx.serialization`, Koin/manual DI, KMP Room/SQLDelight, `kotlinx-datetime`, `Long`/KMP decimal, DataStore, AndroidX `ViewModel`. Isolate Keystore/Glance/WorkManager/SQLCipher/CameraX behind edge interfaces.
- Adaptive shell: `<600dp` bar, `600-839dp` rail, `840dp+` drawer + list-detail. `targetSdk 36`: predictive back on by default (`BackHandler`/`PredictiveBackHandler`), orientation/resize locks ignored on `sw >= 600dp`, omit deprecated `statusBarColor`/`navigationBarColor`.
- Lifecycle: `collectAsStateWithLifecycle()`, `rememberSaveable`/`SavedStateHandle` (primitives/IDs only), stable `key` + `contentType` on `Lazy*`, one-shot events via state or `Channel` + `repeatOnLifecycle(STARTED)`.
- Secrets & Room: Keystore AES-GCM (fresh IV, fail closed) or DataStore + Tink. `sqlcipher-android` `4.6.1+` via lazy suspending factory on `Dispatchers.IO` (`key.copyOf()`, zero caller `key`). `exportSchema = true`; never overwrite healthy cache on partial fetch; wrap JSON decode in `runCatching`.
- Manifest 5-item audit: `allowBackup="false"`, `dataExtractionRules` (exclude cloud + D2D, API 31+), `fullBackupContent` (API 24-30), `enableOnBackInvokedCallback="true"`, `usesCleartextTraffic="false"`. Suppress recents (`setRecentsScreenshotEnabled(false)` + `FLAG_SECURE`); declare `ACCESS_NETWORK_STATE`; clear session + DB on sign-out.
- Auth & deep links: OIDC + PKCE Custom Tabs, Credential Manager passkeys, verified App Links, `AuthStore` refresh. Validate `scheme`+`host`+`path` allowlist; call `setIntent(intent)` and clear `intent.data`.
- Media/notifications/hardware: Coil 3 (`ktor3`); `POST_NOTIFICATIONS` in `:sync` + runtime check (no `@SuppressLint("MissingPermission")`); mask Glance amounts; close `ImageProxy` on every path and unbind before closing ML Kit.
- Startup/a11y/snapshots: `core-splashscreen` + `profileinstaller`, Demo flavor, TalkBack roles/headings/`clearAndSetSemantics {}`, Roborazzi matrix (320/390 L+D/720/1160/200% scale). Release: minify + shrink + `.aab`; scoped R8 serializer/SQLCipher keeps only.

## Hard constraints
- Never apply `org.jetbrains.kotlin.android` on AGP 9+, use `EncryptedSharedPreferences`/`android-database-sqlcipher`, embedded OAuth WebViews, or raw `Color(0x...)` in features.
- Never ship Room with `exportSchema = false`, omit `POST_NOTIFICATIONS` runtime checks, blanket-keep `com.example.**`/`com.google.mlkit.**`, or leak `Context` into domain code.

Full guide: invoke the android-architect skill.
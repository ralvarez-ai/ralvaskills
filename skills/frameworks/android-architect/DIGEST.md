# android-architect (digest)

Native Android + Jetpack Compose (AGP 9, Kotlin 2.5, compileSdk 36, minSdk 24).

## Always-on rules
- AGP 9 built-in Kotlin: omit `kotlin-android`; configure `KotlinAndroidProjectExtension` in `build-logic`. Pair Compose BOM/SDK/AGP (`2026.04.01` -> SDK 36 / AGP 9.0.1); enable `desugar_jdk_libs` when `minSdk < 26` uses `java.time`.
- Pure JVM `:core:{model,network,data}` (no `android.*`/`Context`); features never import `:core:{network,database}`.
- KMP-ready day one: Ktor (OkHttp), `kotlinx.serialization`, Koin/manual DI, KMP Room/SQLDelight, `kotlinx-datetime`, `Long`/KMP decimal, DataStore, AndroidX `ViewModel`; isolate Keystore/BiometricPrompt/Glance/WorkManager/SQLCipher behind edge interfaces.
- Adaptive shell by window size class (`<600dp` bar, `600-839dp` rail, `840dp+` drawer + list-detail); `HorizontalPager` for inner tabs only; swipe rows one-open + haptics + TalkBack actions; edge-to-edge + `heightIn(min = ...)`; debug `shortcuts.xml` override.
- `targetSdk 36`: predictive back on by default (`BackHandler`/`PredictiveBackHandler`/`OnBackPressedDispatcher`, not `onBackPressed()`); `screenOrientation`/`resizeableActivity="false"` ignored on `sw >= 600dp`.
- Compose lifecycle: `collectAsStateWithLifecycle()` (`lifecycle-runtime-compose`), `rememberSaveable`/`SavedStateHandle` (IDs/primitives only), stable `key` + `contentType` on `Lazy*`, side effects in effect APIs, one-shot events via state or `Channel` + `repeatOnLifecycle(STARTED)`.
- Secrets: Keystore AES-GCM (`RandomizedEncryptionRequired(true)`, fresh IV, catch invalidation/`AEADBadTagException` to fail closed) or DataStore + Tink; Room (`exportSchema = true`) + `sqlcipher-android` via lazy suspending factory on `Dispatchers.IO` (`try { SupportOpenHelperFactory(key.copyOf()) } finally { key.fill(0) }`, never `runBlocking` in DI). `allowBackup="false"` + `dataExtractionRules` (exclude cloud + D2D on API 31+) + `fullBackupContent` (API 24-30), `usesCleartextTraffic="false"`, `setRecentsScreenshotEnabled(false)` + `FLAG_SECURE` (`BuildConfig.BLOCK_SCREENSHOTS`); clear session + DB on sign-out.
- Offline caching: start with JSON snapshot table (`etag`, TTL + byte-cap prune, separate `outbox_ops`) + tested Room migrations; promote to normalized tables / `RemoteMediator` only for large datasets or offline SQL queries. Keep SQLCipher for sensitive/financial apps only.
- Auth & deep links: OIDC + PKCE Custom Tabs + Credential Manager passkeys + `AuthStore` refresh; prefer verified App Links over custom OAuth schemes; validate `scheme`+`host`+`path` against an allowlist, call `setIntent(intent)` in `onNewIntent`, and clear `intent.data` after consume.
- Notifications/widgets: `POST_NOTIFICATIONS` in `:sync` + runtime check (no `@SuppressLint("MissingPermission")`); `VISIBILITY_PRIVATE` + vector icon on sensitive notifications; mask Glance amounts; share `WidgetPalette`. Play Vitals v1; GlitchTip post-v1 (PII scrub + R8 maps).
- CameraX/ML Kit & startup: pair `core-splashscreen` + `profileinstaller` (omit deprecated `statusBarColor`/`navigationBarColor` on SDK 36); catch `providerFuture.get()` errors, close `ImageProxy` on every path (incl. `fromMediaImage` throw), unbind before closing analyzers.
- A11y & snapshots: TalkBack roles/headings/`clearAndSetSemantics {}`; Roborazzi matrix (320/390 L+D/720/1160/200% scale) over catalog + core routes. M3 `Snackbar`: content overload in padded `Box` (avoid `.border` on `snackbarData`). Locale dates; tested money grouping.
- Release: minify + shrinkResources + `.aab`; R8 keeps scoped to generated DTO/cache serializers (never whole app pkg), `net.zetetic.database.sqlcipher.**` in `:core:database/consumer-rules.pro`, no blanket `com.google.mlkit.**` keep.

## Hard constraints
- Never apply `org.jetbrains.kotlin.android` on AGP 9+, use `EncryptedSharedPreferences`/`android-database-sqlcipher`, embedded OAuth WebViews, or raw `Color(0x...)` in features.
- Never ship Room v1 with `exportSchema = false`, omit `POST_NOTIFICATIONS` runtime checks, or leak `Context`/platform types into domain code.

Full guide: invoke the android-architect skill.

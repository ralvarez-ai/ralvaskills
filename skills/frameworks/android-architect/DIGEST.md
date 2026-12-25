# android-architect (digest)

Native Android and Jetpack Compose standards (AGP 9, Kotlin 2.5, compileSdk 36, minSdk 24).

## Always-on rules
- AGP 9 built-in Kotlin: never apply `kotlin-android`; configure `KotlinAndroidProjectExtension` in `build-logic`.
- Align Compose BOM, `compileSdk`, and AGP (`2026.04.01` -> SDK `36` / AGP `9.0.1`); enable `desugar_jdk_libs` whenever `minSdk < 26` uses `java.time`.
- Pure JVM `:core:{model,network,data}` modules never import `android.*` or hold `Context`; features never import `:core:network` or `:core:database`.
- KMP-ready day one: Ktor (OkHttp engine), kotlinx.serialization, Koin/manual DI, KMP Room or SQLDelight, kotlinx-datetime, `Long` minor units or a KMP decimal library, DataStore, AndroidX `ViewModel` (not `AndroidViewModel`); keep Keystore, BiometricPrompt, Glance, WorkManager and SQLCipher behind Android-edge interfaces; never pass `Context` into repositories, API clients or ViewModels.
- Adaptive shell by window size class (`<600dp` bar, `600-839dp` rail, `840dp+` drawer + list-detail); `HorizontalPager` for inner tabs only (not top-level destinations); swipe rows one-open at a time with haptics and TalkBack custom actions; edge-to-edge + `heightIn(min = ...)` for 200% font scale; debug `shortcuts.xml` override for `.debug` suffix.
- Direct Android Keystore AES-GCM (shared helper) or DataStore + Tink for secrets; Room (`exportSchema = true` + committed schemas) + `net.zetetic:sqlcipher-android` (16KB page aligned, Keystore-wrapped 32-byte key).
- OIDC + PKCE in Custom Tabs (RFC 8252) + Credential Manager passkeys + Bearer/rotating refresh tokens via a thread-safe authenticator/interceptor (Ktor Auth/refresh on OkHttp engine for KMP-candidate apps, or OkHttp `Authenticator` at the Android/JVM edge) behind `AuthStore` with injectable engine, configurable `isTerminalError` (no logout on transient 5xx), suspending opt-in restore, `{refresh_token}` logout body, and tri-state offline outbox outcomes (accepted / retryable / rejected); bind origin with `/.well-known/assetlinks.json`.
- `allowBackup="false"`, `usesCleartextTraffic="false"`, `setRecentsScreenshotEnabled(false)` (API 33+) + `FLAG_SECURE` (<33 or locked); clear session + DB cache on sign-out.
- Declare `POST_NOTIFICATIONS` inside the library module calling `notify()` + runtime permission check; mask Glance widget amounts by default; share colors via `WidgetPalette`.
- Play Vitals only for v1; optional self-hosted GlitchTip post-v1 with `beforeSend` PII scrubbing and R8 mapping upload.
- TalkBack roles/headings/chart summaries + decorative `clearAndSetSemantics {}`; Roborazzi matrix (`320x568`, `390x844` light/dark, `720x900`, `1160x960`, 200% font scale) covering both catalog and core full-screen routes, inspected visually.
- Material 3 `Snackbar`: avoid `.border(...)` on the `snackbarData` overload (wraps inner `Surface` in `12.dp` padding); use the content overload inside a padded `Box`. Format user-facing dates by locale (no raw ISO) and test money grouping separators in `:core:model`.
- Release enables minify + shrinkResources + `.aab`; keep `kotlinx.serialization` (generated + internal cache) and `net.zetetic.**` in R8 rules.

## Hard constraints
- Never apply `org.jetbrains.kotlin.android` on AGP 9+.
- Never use deprecated `EncryptedSharedPreferences` / `security-crypto` or abandoned `android-database-sqlcipher`.
- Never use embedded WebViews for OAuth/OIDC sign-in or commit client secrets.
- Never hardcode raw `Color(0x...)` in feature modules or omit `POST_NOTIFICATIONS` runtime checks.
- Never ship Room v1 with `exportSchema = false`.
- Never leak `android.content.Context` or platform-only types (Keystore, BiometricPrompt, Glance, WorkManager, SQLCipher) into domain/shared code; wrap them in Android-edge interfaces.

Invoke the full skill when: scaffolding, writing, reviewing or releasing a native Android Kotlin / Jetpack Compose app.

Full guide: invoke the android-architect skill.

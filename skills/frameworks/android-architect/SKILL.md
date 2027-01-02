---
name: android-architect
version: 1.9.0
description: Native Android and Jetpack Compose standards - AGP 9 built-in Kotlin, Compose BOM and SDK pairing, core library desugaring, KMP-ready day-one library choices and platform boundaries, Room with SQLCipher and schema export, Keystore AES-GCM and Tink (no EncryptedSharedPreferences), OIDC PKCE and Credential Manager passkeys, WorkManager, Glance widgets, Play Vitals and GlitchTip, Roborazzi matrix and TalkBack accessibility. Use when scaffolding, writing, or reviewing native Android Kotlin apps.
---

# Android Architect

Native Android and Jetpack Compose conventions. Targets **AGP 9.0.1**, **Kotlin 2.5.0**, **compileSdk 36**, **targetSdk 36**, and **minSdk 24**. Companion to [kotlin-architect](../../languages/kotlin-architect/SKILL.md) (language, Gradle, KSP, serialization, ktlint/detekt), [ui-ux-architect](../../frontend/ui-ux-architect/SKILL.md) (platform shapes and accessibility), and [security-reviewer](../../quality/security-reviewer/SKILL.md). Pinned versions in [STACK.md](STACK.md); storage/offline details in [STORAGE.md](STORAGE.md); shell, a11y, and snapshot recipes in [RECIPES.md](RECIPES.md).

## 1. Gradle, AGP 9 and SDK pairing

- **AGP 9+ ships built-in Kotlin.** Never apply `org.jetbrains.kotlin.android` in app or library modules; configure `KotlinAndroidProjectExtension` directly inside `build-logic` convention plugins (no `subprojects {}`). In a multi-module build where the root project applies `org.jetbrains.kotlin.multiplatform`, Android sibling subprojects must use `com.android.kotlin.multiplatform.library` (`androidLibrary {}`) instead of `com.android.library`, avoiding the `KotlinAndroidTarget` / `BaseVariant` classloader crash.
- **Pair Compose BOM to `compileSdk` and AGP.** `2026.08.00+` requires `compileSdk 37` and AGP `9.1.0`; keep `2026.04.01` on `compileSdk 36` + AGP `9.0.1`. Check R8 metadata support before advancing Kotlin ahead of AGP's bundled R8.
- **Enable core library desugaring whenever `minSdk < 26`** and `java.time` is used directly or inside OpenAPI-generated models. Wire `isCoreLibraryDesugaringEnabled = true` and `coreLibraryDesugaring(libs.desugar.jdk.libs)` once in the shared Android convention plugin so every library passes lint `[NewApi]`. If a second platform is plausible, keep `java.time` at the Android/UI edge and use `kotlinx-datetime` in domain/shared types.
- **Keep pure Kotlin modules Android-free.** `:core:model`, `:core:network`, `:core:data`, and `:core:testing` never import `android.*` or hold `Context`, and test with JUnit 5; use `kotlin.jvm` while single-target, or the KMP plugin with `commonMain`/`jvmMain` once a real second target exists. Only `:core:database`, `:core:designsystem`, `:sync`, `:feature:*`, and `:app` apply Android plugins.
- **Bundle fonts as `.ttf`/`.otf`**, never `.woff2`. Variable TTFs with `FontVariation.Settings` work on API 26+ and fall back cleanly on API 24-25.

## 2. KMP-ready boundaries from day one

Even if the app ships Android-only today, choose libraries that do not make a later iOS target a rewrite. **Never pass `android.content.Context` into repositories, API clients or ViewModels.**

| Layer | Pick now | Avoid if iOS may come |
|---|---|---|
| Networking | Ktor (OkHttp engine on Android) | Retrofit/OkHttp types in domain or feature code |
| JSON | `kotlinx.serialization` | Gson/Moshi |
| DI | Koin or manual DI | Hilt/Dagger (the biggest KMP trap) |
| Persistence | Room with its KMP-compatible setup, or SQLDelight | Android-only Room/DAO patterns leaking out |
| Dates/time | `kotlinx-datetime` | `java.time`/`java.util.Date` in shared code |
| Money/decimals | `Long` minor units or a KMP decimal library | `java.math.BigDecimal` in shared/domain types |
| Key-value | DataStore | `SharedPreferences` |
| ViewModels | AndroidX `ViewModel` | `AndroidViewModel` (leaks `Application` context) |

- **Keep platform-only capabilities behind small interfaces at the Android edge:** Keystore, BiometricPrompt, Glance, WorkManager, Credential Manager, SQLCipher, CameraX/ML Kit, and notification APIs stay in Android modules; common/domain code depends on the port only.
- **Platform-only exceptions are allowed when an Android requirement wins** (SQLCipher, Glance, Credential Manager, OkHttp `Authenticator`), but never let their types reach `:core:model`, `:core:data` or a feature ViewModel.
- **Refactor shape:** later create `:shared` with `commonMain`/`androidMain`/`iosMain`, move models, Ktor client, persistence ports, repositories and ViewModels into `commonMain`, implement platform ports in each source set; keep Compose in `androidApp` for SwiftUI, or move it to `commonMain` for Compose Multiplatform.

## 3. Module layout, adaptive shell and cold start

- **Feature-first multi-module tree:** `:app`, `build-logic`, `:core/{designsystem,model,network,database,data,testing}`, `:sync`, and `:feature/<name>`. Features never depend on `:core:network` or `:core:database` directly; they receive domain models and callbacks.
- **Adaptive shell by window size class** (`<600dp` bottom bar, `600-839dp` rail, `840dp+` drawer + list-detail; `NavigationSuiteScaffold` + `AdaptivePanes`). Use `HorizontalPager` for inner tabs only, limit swipe rows to one open with haptics and TalkBack actions, and add `.fillMaxHeight()` to scrollable `NavigationRail` + `VerticalDivider`.
- **`targetSdk 36` breaking behaviors:** predictive back is enabled by default (`enableOnBackInvokedCallback="true"` with Compose `BackHandler` / `PredictiveBackHandler` or `OnBackPressedDispatcher`, never legacy `onBackPressed()` / `KEYCODE_BACK`); orientation, resize, and aspect-ratio locks are ignored on `sw >= 600dp`; omit deprecated `android:statusBarColor` and `android:navigationBarColor` from `themes.xml`.
- **Cold start & Demo flavor:** install `androidx.core:core-splashscreen` before `setContent`, pair with `androidx.profileinstaller` (and debug-only `StrictMode`), and ship an offline Demo/Mock flavor (`demoDebug`) for authenticated multi-screen apps.
- **Compose lifecycle & state:** collect Flows with `collectAsStateWithLifecycle()`, keep `rememberSaveable`/`SavedStateHandle` to IDs/primitives, give `Lazy*` stable `key` + `contentType`, keep side effects in effect APIs, and model one-shot events as state or `Channel` in `repeatOnLifecycle(STARTED)`.

Full details (insets, debug `shortcuts.xml`, `applicationId` vs `namespace`, `PullToRefreshBox`, `LocalHapticFeedback`, splash/demo setup) live in [RECIPES.md §1-§2](RECIPES.md#1-adaptive-shell-and-compose-mechanics).

## 4. Secrets and local storage

Full encryption, SQLCipher key-handling, manifest backup rules, recents suppression, offline caching/outbox decision matrix, and cache write safety live in [STORAGE.md](STORAGE.md). Core rules:

- **Never use deprecated `androidx.security:security-crypto` (`EncryptedSharedPreferences`, `MasterKeys`).** Use direct Android Keystore AES-GCM (fresh randomized 12-byte IV, fail closed on invalidation/`AEADBadTagException`) or DataStore + Tink.
- **Encrypt sensitive Room databases with `net.zetetic:sqlcipher-android` `4.6.1+`** (never abandoned `android-database-sqlcipher`) via a lazy suspending factory on `Dispatchers.IO`; zero the caller's original `key`, never the `copyOf()` handed to `SupportOpenHelperFactory`. Set `exportSchema = true` and commit JSON schemas.
- **Backups and recents (five-item manifest audit):** `allowBackup="false"`, `dataExtractionRules` (exclude cloud + D2D on API 31+), `fullBackupContent` (API 24-30), `enableOnBackInvokedCallback="true"`, `usesCleartextTraffic="false"`. Suppress recents via `setRecentsScreenshotEnabled(false)` (API 33+) and `FLAG_SECURE` (gated by `BuildConfig.BLOCK_SCREENSHOTS` in debug only); clear session + DB cache on sign-out.
- **Cache safety & outbox:** start with snapshot table + TTL/byte-cap prune + separate `outbox_ops`; never overwrite a healthy snapshot on partial enrichment failure, wrap cached JSON decoding in `runCatching`, and share one offline/outbox status banner across screens.

## 5. Authentication, networking and media

- **Use OIDC + PKCE in Custom Tabs (RFC 8252)** for external sign-in, never embedded WebViews, and **Android Credential Manager** for native passkeys. Bind the Play `applicationId` and signing SHA-256 fingerprint to the web origin via `/.well-known/assetlinks.json`. Prefer verified HTTPS App Links (`android:autoVerify="true"`) over custom URI schemes for OAuth callbacks.
- **Harden incoming deep links:** validate **scheme, host, and path** against an explicit allowlist before navigating or opening write sheets (never pass arbitrary `data.host` straight to a route). In `onNewIntent(intent)`, call `setIntent(intent)`, and clear `intent.data = null` after consuming so configuration changes or process recreation never replay deep links.
- **Prefer short-lived Bearer access tokens (in memory) + rotating refresh tokens (Keystore/Tink)** over `HttpOnly` cookie jars. Native apps lack a browser same-origin sandbox, and cookie jars complicate rotation, redirects, and process-death persistence.
- **Keep transport behind an `AuthStore` interface** and handle HTTP 401 refresh with a thread-safe authenticator/interceptor (Ktor Auth/refresh plugin with an OkHttp engine for KMP-candidate apps, or OkHttp `Authenticator` at the Android/JVM edge), deduplicating concurrent refreshes and clearing session + cache on terminal refresh failure. Inject `HttpClientEngine` and a configurable `isTerminalError` predicate so transient 5xx/network failures never log the user out; make session restore suspending and opt-in (avoid blocking startup on Keystore/disk I/O); send `{refresh_token}` on logout when cookies are unavailable; and model offline outbox pushes as a tri-state outcome (accepted / retryable transient failure / permanent rejection).
- **Never commit client secrets** into the APK/AAB or `BuildConfig`. Public native clients use PKCE without static secrets.
- **Image loading and offline media:** prefer **Coil 3** (`coil3-compose` + `coil3-network-ktor3`) to reuse the shared Ktor engine without OkHttp bloat. Use two-tier disk caching (pinned catalog thumbnails in `filesDir`, LRU full-res in `cacheDir`), immutable content-addressed URLs, and ThumbHash placeholders; keep decoding failures non-fatal.

## 6. Background work, notifications, widgets and hardware

- **Local WorkManager over FCM** when reminders can be scheduled from synced local data; keep push opt-in until real-time server events justify it.
- **Declare `POST_NOTIFICATIONS` inside the library module that calls `NotificationManagerCompat.notify()`** as well as `:app`, and guard every `notify()` call with `ContextCompat.checkSelfPermission` on API 33+. Never silence the check with `@SuppressLint("MissingPermission")`; fix the manifest declaration so Android Lint verifies it directly.
- **Declare `ACCESS_NETWORK_STATE`** whenever connectivity is observed; audit it alongside `INTERNET`.
- **Mask sensitive amounts by default in Glance widgets** (tap toggles reveal). Share palette color constants through a small helper in `:core:designsystem` (for example `palette.widgetPalette(darkTheme)`) so Glance never duplicates raw hex literals.
- **One notification channel per urgency** (for example default for upcoming, high for overdue) with `PendingIntent.FLAG_IMMUTABLE` and verified deep links. Set `NotificationCompat.VISIBILITY_PRIVATE` (with a generic public version) on financial or PII notifications, and ship a monochrome vector small icon rather than legacy `android.R.drawable.ic_popup_reminder`.
- **Native hardware behind Android-edge seams:** keep CameraX + ML Kit (barcode and throttled OCR) behind an Android-edge composable/interface so shared modules remain KMP-safe and testable with fakes. Catch `ExecutionException`/`InterruptedException` on `providerFuture.get()`, close `ImageProxy` on every path (including if `InputImage.fromMediaImage` throws), unbind specific use cases before closing ML Kit clients/executor, and keep `android.hardware.camera` `required="false"`.

## 7. Crash reporting and observability

- **Start v1 with Google Play Vitals only** (OS-level, anonymous, aggregated, zero third-party SDK bloat; tracks `<0.47%` ANR and `<1.09%` crash thresholds).
- **For private real-time traces post-v1, prefer self-hosted MIT GlitchTip** (wire-compatible with the Sentry Android SDK, ~512 MB-1 GB RAM vs full Sentry's 16+ GB stack). Scrub PII, emails, tokens, and monetary amounts inside `beforeSend` and upload R8 mapping files per release.
- **Use Firebase Crashlytics only** when sending telemetry to Google Cloud is acceptable for the app's privacy policy.

## 8. Accessibility, theming and screenshot matrix

Design rules for a mobile screen live in [ui-ux-architect MOBILE.md](../../frontend/ui-ux-architect/MOBILE.md); TalkBack, `:catalog`, Roborazzi matrix, M3 `Snackbar`, formatting, and PNG inspection checklists live in [RECIPES.md §3-§4](RECIPES.md#3-talkback-catalog-and-roborazzi-matrix). Core rules:

- **Brand palette over dynamic color:** map light and dark brand tokens once in `:core:designsystem` and ban raw `Color(0x...)` in `:feature:*`.
- **TalkBack & `:catalog`:** attach proper `Role`, `selected`/`toggleableState`, `heading()`, chart summary `contentDescription`, and `clearAndSetSemantics {}` on decorative glyphs. Keep a debug-only `:catalog` module + `@Preview` multipreviews rather than KSP-based browsers.
- **Roborazzi matrix (mandatory before UI sign-off):** `320x568`, `390x844` light/dark, `720x900`, `1160x960`, and `390x844` at 200% font scale, covering catalog entries and core full-screen routes (`separateOutputDirs.set(true)` on Gradle 9+). Visually inspect every PNG.

## 9. Release, size and CI

- **Enable `isMinifyEnabled = true` and `isShrinkResources = true` on release** and ship **Android App Bundles (`.aab`)** so users download only their ABI slice (matters especially with SQLCipher's native `.so` libraries). Track release size budgets against the universal APK and AAB.
- **Keep `R8` serializer and JNI rules minimal and scoped:** retain `**$$serializer`, `Companion`, and `serializer(...)` **only** for generated DTO and `@Serializable` cache packages; never wildcard-keep the entire app package (`com.example.**`). Put SQLCipher rules in `:core:database/consumer-rules.pro` (`net.zetetic.database.sqlcipher.**`) without duplicating `net.zetetic.**` in `:app`, and do not blanket-keep third-party SDKs like `com.google.mlkit.**` that ship their own consumer rules.
- **Real-device gate before Play internal/closed track:** verify cold start, scroll frame rate, memory headroom, WorkManager under Doze, live TalkBack/contrast/RTL/reduced motion, biometric prompt + recents suppression, deep links, widget toggle, SAF exports, and baseline profiles.
- **Manual or path-filtered CI** runs `check`, OpenAPI drift check, `:app:assembleDebug`, and `:app:assembleRelease` with pinned SHA actions and JDK 21. See [repo-tooling-architect](../../tooling/repo-tooling-architect/SKILL.md) for CI hygiene.

## 10. Out of scope

- **Kotlin language rules, K2, coroutines, serialization, KSP, ktlint/detekt, OpenAPI codegen** -> [kotlin-architect](../../languages/kotlin-architect/SKILL.md).
- **Wails v3 WebView Android shells** -> [wails-architect](../wails-architect/SKILL.md).
- **Cross-platform shapes, mockups, and visual audits** -> [ui-ux-architect](../../frontend/ui-ux-architect/SKILL.md) and [mockup-architect](../../frontend/mockup-architect/SKILL.md).
- **HTTP API contracts and backend auth endpoints** -> [rest-api-architect](../../protocols/rest-api-architect/SKILL.md).
- **Deep diagnostic, migration, and security playbooks** (`r8-analyzer`, `anr-audit-and-fix`, `bitmap-memory-analyzer`, `edge-to-edge`, `android-intent-security`, `android-jni-security`, `android-permissions-security`, `play-policy-insights`, `testing-setup`, `android-profiler`) -> upstream `@android/skills` (`rsk source add @android/skills`, then `rsk source trust @android/skills`; install unpinned).

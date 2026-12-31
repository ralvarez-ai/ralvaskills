---
name: android-architect
version: 1.8.0
description: Native Android and Jetpack Compose standards - AGP 9 built-in Kotlin, Compose BOM and SDK pairing, core library desugaring, KMP-ready day-one library choices and platform boundaries, Room with SQLCipher and schema export, Keystore AES-GCM and Tink (no EncryptedSharedPreferences), OIDC PKCE and Credential Manager passkeys, WorkManager, Glance widgets, Play Vitals and GlitchTip, Roborazzi matrix and TalkBack accessibility. Use when scaffolding, writing, or reviewing native Android Kotlin apps.
---

# Android Architect

Native Android and Jetpack Compose conventions. Targets **AGP 9.0.1**, **Kotlin 2.5.0**, **compileSdk 36**, **targetSdk 36**, and **minSdk 24**. Companion to [kotlin-architect](../../languages/kotlin-architect/SKILL.md) (language, Gradle, KSP, serialization, ktlint/detekt), [ui-ux-architect](../../frontend/ui-ux-architect/SKILL.md) (platform shapes and accessibility), and [security-reviewer](../../quality/security-reviewer/SKILL.md). Pinned versions live in [STACK.md](STACK.md).

## 1. Gradle, AGP 9 and SDK pairing

- **AGP 9+ ships built-in Kotlin.** Never apply `org.jetbrains.kotlin.android` in app or library modules; configure `KotlinAndroidProjectExtension` directly inside `build-logic` convention plugins (no `subprojects {}`). In a multi-module build where the root project applies `org.jetbrains.kotlin.multiplatform`, Android sibling subprojects must use `com.android.kotlin.multiplatform.library` (`androidLibrary {}`) instead of `com.android.library`, avoiding the `KotlinAndroidTarget` / `BaseVariant` classloader crash.
- **Pair Compose BOM to `compileSdk` and AGP.** `2026.08.00+` requires `compileSdk 37` and AGP `9.1.0`; keep `2026.04.01` on `compileSdk 36` + AGP `9.0.1`. Check R8 metadata support before advancing Kotlin ahead of AGP's bundled R8.
- **Enable core library desugaring whenever `minSdk < 26`** and `java.time` is used directly or inside OpenAPI-generated models. Wire `isCoreLibraryDesugaringEnabled = true` and `coreLibraryDesugaring(libs.desugar.jdk.libs)` once in the shared Android convention plugin so every library passes lint `[NewApi]`. If a second platform is plausible, keep `java.time` at the Android/UI edge and use `kotlinx-datetime` in domain/shared types.
- **Keep pure Kotlin modules Android-free.** `:core:model`, `:core:network`, `:core:data`, and `:core:testing` never import `android.*` or hold `Context`, and test with JUnit 5; use `kotlin.jvm` while single-target, or the KMP plugin with `commonMain`/`jvmMain` once a real second target exists. Only `:core:database`, `:core:designsystem`, `:sync`, `:feature:*`, and `:app` apply Android plugins.
- **Bundle fonts as `.ttf`/`.otf`**, never `.woff2`. Variable TTFs with `FontVariation.Settings` work on API 26+ and fall back cleanly on API 24-25.

## 2. KMP-ready boundaries from day one

Even if the app ships Android-only today, choose libraries that do not make a later iOS target a rewrite. The one timeless habit: **never pass `android.content.Context` into repositories, API clients or ViewModels.**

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

- **Keep platform-only capabilities behind small interfaces at the Android edge:** Keystore, BiometricPrompt, Glance, WorkManager, Credential Manager, SQLCipher and notification APIs stay in Android modules; common/domain code depends on the port only.
- **Platform-only exceptions are allowed when an Android requirement wins** (SQLCipher, Glance, Credential Manager, OkHttp `Authenticator`), but never let their types reach `:core:model`, `:core:data` or a feature ViewModel.
- **Refactor shape:** later create `:shared` with `commonMain`/`androidMain`/`iosMain`, move models, Ktor client, persistence ports, repositories and ViewModels into `commonMain`, implement platform ports in each source set; keep Compose in `androidApp` for SwiftUI, or move it to `commonMain` for Compose Multiplatform.

## 3. Module layout and adaptive shell

- **Feature-first multi-module tree:** `:app`, `build-logic`, `:core/{designsystem,model,network,database,data,testing}`, `:sync`, and `:feature/<name>`. Features never depend on `:core:network` or `:core:database` directly; they receive domain models and callbacks.
- **Follow window size classes, never orientation or device labels:** Compact (`<600dp`: bottom bar + FAB, pushed secondary routes hide the bar and show a back arrow), Medium (`600-839dp`: navigation rail + FAB), Expanded (`840dp+`: permanent drawer + list-detail). Store breakpoints in one shared constant object. When adding `verticalScroll()` inside a `NavigationRail`, apply `.fillMaxHeight()` to both the `NavigationRail` and its adjacent `VerticalDivider` so the rail/divider do not collapse to content height. Reserve `HorizontalPager` for sibling tabs inside a destination; never make top-level bottom-bar destinations horizontally swipeable. Keep swipe rows limited to one open at a time with haptics, TalkBack custom actions, and a tap-through detail path.
- **`targetSdk 36` (Android 16) breaking behaviors:**
  - **Predictive back is enabled by default.** Legacy `onBackPressed()` and `KEYCODE_BACK` stop firing; use Compose `BackHandler` / `PredictiveBackHandler` or `OnBackPressedDispatcher`.
  - **Orientation, resize, and aspect-ratio locks are ignored on large screens (`sw >= 600dp`).** `screenOrientation`, `resizeableActivity="false"`, and aspect-ratio locks do not keep tablets/foldables portrait; adapt layouts with window size classes.
- **Compose runtime lifecycle, state, and lists:**
  - Collect UI state Flows with **`collectAsStateWithLifecycle()`** (`androidx.lifecycle:lifecycle-runtime-compose`), never `collectAsState()`, which keeps Room and network Flows active in the background.
  - Survive rotation and process death with **`rememberSaveable`** / **`SavedStateHandle`** storing IDs and small primitives only (large bundles trigger `TransactionTooLargeException`).
  - Pass stable **`key`** and **`contentType`** to `LazyColumn` / `LazyRow` items so item state does not misbind across inserts or reorders.
  - Keep side effects out of composition (`LaunchedEffect`, `DisposableEffect`, `rememberCoroutineScope`). Model one-shot events as UI state (preferred) or a `Channel` collected inside `repeatOnLifecycle(Lifecycle.State.STARTED)`, not an unbuffered `SharedFlow` (which drops events without an active collector).
- **Edge-to-edge and insets:** call `enableEdgeToEdge()`, apply `safeDrawingPadding()` and IME padding on modal sheets, and use `heightIn(min = ...)` rather than fixed heights so 200% font scale never clips.
- **Static shortcuts with build-type suffixes:** when `debug` sets `applicationIdSuffix = ".debug"`, provide `src/debug/res/xml/shortcuts.xml` with the matching `targetPackage` so debug launchers resolve shortcut intents.
- **App identity:** keep Kotlin package `namespace` separate from Play `applicationId` via one Gradle property (for example `app.applicationId`), so `applicationId` can differ from the namespace without moving source packages.

## 4. Secrets and local storage

- **Never use deprecated `androidx.security:security-crypto` (`EncryptedSharedPreferences`, `MasterKeys`).** Google deprecated it through `1.1.0` due to OEM keyset corruption and main-thread I/O. Use **direct Android Keystore AES-GCM** (via a single shared helper like `KeystoreCipher`, never copy-pasted across stores) or **DataStore + Google Tink** for token persistence. With direct Keystore AES-GCM, let Keystore generate a fresh 12-byte IV (`setRandomizedEncryptionRequired(true)`, never a caller-supplied or static IV), store the IV beside the ciphertext, and catch `KeyPermanentlyInvalidatedException` / `AEADBadTagException` to fail closed (delete the corrupted blob and key, clear session, and force re-authentication).
- **Use DataStore for key-value preferences; keep `SharedPreferences` behind an edge storage interface.** Encrypt sensitive Room databases with `net.zetetic:sqlcipher-android`. Android File-Based Encryption only protects while locked or powered off; once unlocked, rooted devices and ADB pulls read plaintext SQLite. Never use the abandoned `net.zetetic:android-database-sqlcipher` artifact; `sqlcipher-android` `4.6.1+` ships 16KB page-aligned native libraries required by Google Play.
- **Key handling:** generate a random 32-byte key with `SecureRandom`, wrap it with Android Keystore AES-GCM, and initialize Room/SQLCipher through a **lazy suspending factory** on `Dispatchers.IO` (never `runBlocking` inside a DI `single {}`). Pass `key.copyOf()` to `SupportOpenHelperFactory` inside `try { ... } finally { key.fill(0) }`. Zero the **caller's original unwrapped `key`** immediately, **never** the `copyOf()` array handed to `SupportOpenHelperFactory`: Room opens the DB lazily and the factory holds that `byte[]` by reference (clearing it on first open when `clearPassphrase = true`). Construct a new factory if reopening the DB after close. Keep SQLCipher rules in `:core:database/consumer-rules.pro` (`net.zetetic.database.sqlcipher.**`) and call `System.loadLibrary("sqlcipher")` before building Room.
- **Always set `exportSchema = true` on Room** with `ksp { arg("room.schemaLocation", "$projectDir/schemas") }` and commit the exported JSON schemas so future migrations stay testable.
- **Backups and recents:** set `android:allowBackup="false"` and `android:usesCleartextTraffic="false"` in `AndroidManifest.xml`. Because `allowBackup="false"` does **not** block device-to-device (D2D) transfers on API 31+, also set `android:dataExtractionRules="@xml/data_extraction_rules"` excluding both `<cloud-backup>` and `<device-transfer>`, plus `android:fullBackupContent="@xml/backup_rules"` for API 24-30 (otherwise D2D copies Keystore-wrapped blobs without the hardware key and crash-loops on launch). Suppress recents thumbnails when signed in via `setRecentsScreenshotEnabled(false)` on API 33+ and `FLAG_SECURE` below API 33 or while locked. To support debug screenshot/inspector workflows without weakening release builds, gate runtime `FLAG_SECURE` with a `BuildConfig.BLOCK_SCREENSHOTS` flag (`false` in `debug`, `true` in `release`, overridable via a Gradle property or env var) while keeping API 33+ `setRecentsScreenshotEnabled(false)` always enabled and `FLAG_SECURE` always enforced when locked or on `< API 33`. Clear both session credentials and the local DB cache on sign-out.

### Offline caching and outbox decision matrix

| Concern | Default (companion apps, modest rows) | Promote when |
|---|---|---|
| Read storage | Snapshot table `(profileId, bucket, cacheKey, payloadJson, fetchedAtEpochMs, etag)` | Normalized Room entity tables + reactive `Flow` when ledgers exceed ~10k rows or require offline SQL search/joins/aggregates |
| Paging | Cached page blobs + cursor keys | Paging 3 + `RemoteMediator` when lists scroll deeply offline |
| Encryption | **SQLCipher + Keystore** for financial, PII, health, or private data | Plain Room only for non-sensitive data (public catalogs, workouts) |
| Freshness & bounds | Store `etag`/`data_version`, enforce **TTL + byte cap** (prune oldest by `fetchedAtEpochMs`, e.g. 7d / 20 MB) | Event-driven invalidation / delta sync endpoints |
| Writes offline | Relational `outbox_ops` table + `WorkManager` (`NetworkType.CONNECTED`), `Idempotency-Key`, weak-ETag `If-Match`, sign-out guard, and conflict review sheet | Same contract; keep outbox separate from cache so pruning never drops unsent user writes |
| Migrations | `exportSchema = true`, explicit `Migration(from, to)`, and **tested migrations** (`MigrationTestHelper` / host test — never leave `commonTest` unattached) | Auto-migrations only for trivial additive changes with committed schema JSON |

## 5. Authentication and networking

- **Use OIDC + PKCE in Custom Tabs (RFC 8252)** for external sign-in, never embedded WebViews, and **Android Credential Manager** for native passkeys. Bind the Play `applicationId` and signing SHA-256 fingerprint to the web origin via `/.well-known/assetlinks.json`. Prefer verified HTTPS App Links (`android:autoVerify="true"`) over custom URI schemes for OAuth callbacks.
- **Harden incoming deep links:** validate **scheme, host, and path** against an explicit allowlist before navigating or opening write sheets (never pass arbitrary `data.host` straight to a route). In `onNewIntent(intent)`, call `setIntent(intent)`, and clear `intent.data = null` after consuming so configuration changes or process recreation never replay deep links.
- **Prefer short-lived Bearer access tokens (in memory) + rotating refresh tokens (Keystore/Tink)** over `HttpOnly` cookie jars. Native apps lack a browser same-origin sandbox, and cookie jars complicate rotation, redirects, and process-death persistence.
- **Keep transport behind an `AuthStore` interface** and handle HTTP 401 refresh with a thread-safe authenticator/interceptor (Ktor Auth/refresh plugin with an OkHttp engine for KMP-candidate apps, or OkHttp `Authenticator` at the Android/JVM edge), deduplicating concurrent refreshes and clearing session + cache on terminal refresh failure. Inject `HttpClientEngine` and a configurable `isTerminalError` predicate so transient 5xx/network failures never log the user out; make session restore suspending and opt-in (avoid blocking startup on Keystore/disk I/O); send `{refresh_token}` on logout when cookies are unavailable; and model offline outbox pushes as a tri-state outcome (accepted / retryable transient failure / permanent rejection).
- **Never commit client secrets** into the APK/AAB or `BuildConfig`. Public native clients use PKCE without static secrets.

## 6. Background work, notifications and widgets

- **Local WorkManager over FCM** when reminders can be scheduled from synced local data; keep push opt-in until real-time server events justify it.
- **Declare `POST_NOTIFICATIONS` inside the library module that calls `NotificationManagerCompat.notify()`** as well as `:app`, and guard every `notify()` call with `ContextCompat.checkSelfPermission` on API 33+. Never silence the check with `@SuppressLint("MissingPermission")`; fix the manifest declaration so Android Lint verifies it directly.
- **Mask sensitive amounts by default in Glance widgets** (tap toggles reveal). Share palette color constants through a small helper in `:core:designsystem` (for example `palette.widgetPalette(darkTheme)`) so Glance never duplicates raw hex literals.
- **One notification channel per urgency** (for example default for upcoming, high for overdue) with `PendingIntent.FLAG_IMMUTABLE` and verified deep links. Set `NotificationCompat.VISIBILITY_PRIVATE` (with a generic public version) on financial or PII notifications, and ship a monochrome vector small icon rather than legacy `android.R.drawable.ic_popup_reminder`.

## 7. Crash reporting and observability

- **Start v1 with Google Play Vitals only** (OS-level, anonymous, aggregated, zero third-party SDK bloat; tracks `<0.47%` ANR and `<1.09%` crash thresholds).
- **For private real-time traces post-v1, prefer self-hosted MIT GlitchTip** (wire-compatible with the Sentry Android SDK, ~512 MB-1 GB RAM vs full Sentry's 16+ GB stack). Scrub PII, emails, tokens, and monetary amounts inside `beforeSend` and upload R8 mapping files per release.
- **Use Firebase Crashlytics only** when sending telemetry to Google Cloud is acceptable for the app's privacy policy.

## 8. Accessibility, theming and screenshot matrix

Design rules for a mobile screen (navigation model, reach, gestures, surfaces, phone forms, keyboard, offline states) are [ui-ux-architect MOBILE.md](../../frontend/ui-ux-architect/MOBILE.md); this section is the Compose mechanics that implement them.

- **Brand palette over dynamic color:** when the app enforces an intentional brand palette, map light and dark brand tokens once in `:core:designsystem` and ban raw `Color(0x...)` in `:feature:*`.
- **TalkBack parity:** attach `Role.Tab` + `selected` on tabs and nav items, `Role.Button` / `Role.RadioButton` / `Role.Checkbox` + `toggleableState` on custom rows, `heading()` on top-bar/sheet/section titles, summary `contentDescription` on Canvas charts and heatmaps, explicit `contentDescription` on icon buttons and FABs, and `clearAndSetSemantics {}` on decorative glyphs and chevrons.
- **Component catalog (Android equivalent of Storybook):** shared Compose libraries keep a non-published `:catalog` app module, and multi-route apps keep a debug-only `:catalog` module or `src/debug/` screen rendering library primitives and `:feature:*` screens on demo fixtures with live theme, shape, and font-scale switches. Pair with `@Preview` multipreviews (`@PreviewLightDark`, `@PreviewFontScale`, `@PreviewScreenSizes`). Prefer plain Compose `:catalog` + `@Preview` + Roborazzi over KSP-based browsers that lag behind new AGP/Kotlin toolchains; once a Compose screen exists, update its previews/catalog/Roborazzi PNGs instead of drawing new HTML mockups (`mockup-architect`), and delete losing proposal screens after deciding.
- **Roborazzi matrix (mandatory before UI sign-off):** capture `320x568` (small phone), `390x844` light and dark, `720x900` (medium), `1160x960` (expanded), and `390x844` at **200% font scale** (`LocalDensity` override). On Gradle 9+, set `separateOutputDirs.set(true)` in the `roborazzi {}` block. Cover core full-screen routes as well as component catalog entries; catalog-only shots miss header, scroll and padding interactions.
- **Compose polish & gotchas:** Material 3's `Snackbar(snackbarData = ...)` overload wraps its inner `Surface` in `padding(12.dp)`, so `.border(...)` on its modifier draws a stray outer transparent box; use the content overload inside a padded `Box` so shape, fill and border share one `Surface`. Format headers and detail dates by locale (avoid raw ISO strings in user-facing chrome) and centralize money formatting with grouping separators and unit tests in `:core:model`.
- **Visually inspect every PNG:** verify no double horizontal insets inside padded cards (`horizontalPaddingDp = 0` when nested), `maxLines = 1, softWrap = false` on status pills, `heightIn(min = ...)` on chart callouts, `weight(1f)` + ellipsis between ranked-bar labels and values, single-column KPI stacking when `fontScale >= 1.5f`, and no truncated dock labels on `320x568` (avoid unnecessary per-label horizontal padding). Never style active segmented-tab pills with `card` over `elevated` — dark mode luminance flips and makes selected pills look recessed; use `primary`/`accent` fill or verified higher luminance, and verify disabled label contrast instead of applying blind `alpha(0.5f)`.

## 9. Release, size and CI

- **Enable `isMinifyEnabled = true` and `isShrinkResources = true` on release** and ship **Android App Bundles (`.aab`)** so users download only their ABI slice (matters especially with SQLCipher's native `.so` libraries). Track release size budgets against the universal APK and AAB.
- **Keep `R8` serializer and JNI rules minimal and scoped:** retain `**$$serializer`, `Companion`, and `serializer(...)` **only** for generated DTO and `@Serializable` cache packages — never wildcard-keep the entire app package (`com.example.**`). Put SQLCipher rules in `:core:database/consumer-rules.pro` (`net.zetetic.database.sqlcipher.**`) without duplicating `net.zetetic.**` in `:app`, and do not blanket-keep third-party SDKs like `com.google.mlkit.**` that ship their own consumer rules.
- **Real-device gate before Play internal/closed track:** verify cold start, scroll frame rate, memory headroom, WorkManager under Doze, live TalkBack/contrast/RTL/reduced motion, biometric prompt + recents suppression, deep links, widget toggle, SAF exports, and baseline profiles.
- **Manual or path-filtered CI** runs `check`, OpenAPI drift check, `:app:assembleDebug`, and `:app:assembleRelease` with pinned SHA actions and JDK 21. See [repo-tooling-architect](../../tooling/repo-tooling-architect/SKILL.md) for CI hygiene.

## 10. Out of scope

- **Kotlin language rules, K2, coroutines, serialization, KSP, ktlint/detekt, OpenAPI codegen** -> [kotlin-architect](../../languages/kotlin-architect/SKILL.md).
- **Wails v3 WebView Android shells** -> [wails-architect](../wails-architect/SKILL.md).
- **Cross-platform shapes, mockups, and visual audits** -> [ui-ux-architect](../../frontend/ui-ux-architect/SKILL.md) and [mockup-architect](../../frontend/mockup-architect/SKILL.md).
- **HTTP API contracts and backend auth endpoints** -> [rest-api-architect](../../protocols/rest-api-architect/SKILL.md).
- **Deep diagnostic, migration, and security playbooks** (`r8-analyzer`, `anr-audit-and-fix`, `bitmap-memory-analyzer`, `edge-to-edge`, `android-intent-security`, `android-jni-security`, `android-permissions-security`, `play-policy-insights`, `testing-setup`, `android-profiler`) -> upstream `@android/skills` (`rsk source add @android/skills`, then `rsk source trust @android/skills`; install unpinned).

## 11. Cold start, demo flavors, media and cache safety (December 2026)

- **Android 12+ `androidx.core:core-splashscreen` + `androidx.profileinstaller`:** install the splash screen before `setContent`, theme the starting window with the app's vector mark and background, keep the exit animation short, and pair with `profileinstaller` (plus a Baseline Profile generator module for Play apps) and a debug-only `StrictMode` check. Under `targetSdk 36` enforced edge-to-edge, omit deprecated `android:statusBarColor` and `android:navigationBarColor` items from `themes.xml`.
- **Ship an offline Demo/Mock build flavor** (`demoDebug` or an in-memory Demo mode) for every authenticated multi-screen app so emulator QA, TalkBack walks and Roborazzi baselines run without a live backend.
- **Image loading and offline media:** prefer **Coil 3** (`coil3-compose` + `coil3-network-ktor3`) to reuse the shared Ktor engine without OkHttp bloat. Use two-tier disk caching (pinned catalog thumbnails in `filesDir`, LRU full-res in `cacheDir`), immutable content-addressed URLs, and ThumbHash placeholders. Keep decoding failures non-fatal.
- **Native hardware behind Android-edge seams:** CameraX + ML Kit (barcode and throttled OCR) belong behind an Android-edge composable/interface so shared modules remain KMP-safe and testable with fakes. Catch `ExecutionException`/`InterruptedException` on `providerFuture.get()`, close `ImageProxy` on every path (including if `InputImage.fromMediaImage` throws), unbind specific use cases before closing ML Kit clients/executor, and keep `android.hardware.camera` `required="false"`.
- **Tactile motion mechanics:** standardize `PullToRefreshBox` on scrollable feeds, `LocalHapticFeedback` on swipe commit / quick-add submit / destructive confirm / stepper ticks, `enableOnBackInvokedCallback="true"` with `PredictiveBackHandler` on detail overlays, and `NavigationSuiteScaffold` + `AdaptivePanes` for compact/medium/expanded layouts.
- **Room cache write safety:** never overwrite a healthy persisted snapshot when a multi-endpoint enrichment fetch partially fails; merge or skip the write and keep the previous snapshot. Wrap persisted JSON decoding in `runCatching` so schema evolution never crashes startup.
- **Manifest audit checklist (all five):** `android:allowBackup="false"`, `android:dataExtractionRules="@xml/data_extraction_rules"`, `android:fullBackupContent="@xml/backup_rules"`, `android:enableOnBackInvokedCallback="true"`, `android:usesCleartextTraffic="false"`. Missing extraction/backup rules let Android 12+ device-to-device transfer copy Keystore-wrapped blobs without their hardware keys and crash-loop on launch.
- **Declare `ACCESS_NETWORK_STATE`** whenever connectivity is observed; check permissions alongside `INTERNET` in the manifest audit.
- **Unified offline/outbox language:** one status banner (`Offline · synced 4m ago`, `2 pending · Tap to review`) and one outbox review sheet shared across screens.

# Android Adaptive Shell, A11y & Snapshot Recipes

Extracted from [SKILL.md §3](SKILL.md#3-module-layout-adaptive-shell-and-cold-start) and [§8](SKILL.md#8-accessibility-theming-and-screenshot-matrix). Design rules live in [ui-ux-architect MOBILE.md](../../frontend/ui-ux-architect/MOBILE.md).

## 1. Adaptive shell and Compose mechanics

- **Window size classes (never orientation or device labels):**
  - Compact (`<600dp`): bottom bar + FAB; pushed secondary routes hide the bar and show a back arrow.
  - Medium (`600-839dp`): navigation rail + FAB.
  - Expanded (`840dp+`): permanent drawer + list-detail.
  - Store breakpoints in one shared constant object. Standardize `NavigationSuiteScaffold` + `AdaptivePanes` for compact/medium/expanded layouts.
- **`NavigationRail` scrolling gotcha:** when adding `verticalScroll()` inside a `NavigationRail`, apply `.fillMaxHeight()` to both the `NavigationRail` and its adjacent `VerticalDivider` so they do not collapse to content height.
- **Navigation and gestures:** reserve `HorizontalPager` for sibling tabs inside a destination; never make top-level bottom-bar destinations horizontally swipeable. Keep swipe rows limited to one open at a time with haptics, TalkBack custom actions, and a tap-through detail path.
- **Tactile motion mechanics:** standardize `PullToRefreshBox` on scrollable feeds, `LocalHapticFeedback` on swipe commit / quick-add submit / destructive confirm / stepper ticks, and `enableOnBackInvokedCallback="true"` with `PredictiveBackHandler` on detail overlays.
- **Compose runtime lifecycle, state, and lists:**
  - Collect UI state Flows with **`collectAsStateWithLifecycle()`** (`androidx.lifecycle:lifecycle-runtime-compose`), never `collectAsState()`, which keeps Room and network Flows active in the background.
  - Survive rotation and process death with **`rememberSaveable`** / **`SavedStateHandle`** storing IDs and small primitives only (large bundles trigger `TransactionTooLargeException`).
  - Pass stable **`key`** and **`contentType`** to `LazyColumn` / `LazyRow` items so item state does not misbind across inserts or reorders.
  - Keep side effects out of composition (`LaunchedEffect`, `DisposableEffect`, `rememberCoroutineScope`). Model one-shot events as UI state (preferred) or a `Channel` collected inside `repeatOnLifecycle(Lifecycle.State.STARTED)`, not an unbuffered `SharedFlow` (which drops events without an active collector).
- **Edge-to-edge and insets:** call `enableEdgeToEdge()`, apply `safeDrawingPadding()` and IME padding on modal sheets, and use `heightIn(min = ...)` rather than fixed heights so 200% font scale never clips. Under `targetSdk 36` enforced edge-to-edge, omit deprecated `android:statusBarColor` and `android:navigationBarColor` items from `themes.xml`.
- **Static shortcuts with build-type suffixes:** when `debug` sets `applicationIdSuffix = ".debug"`, provide `src/debug/res/xml/shortcuts.xml` with the matching `targetPackage` so debug launchers resolve shortcut intents.
- **App identity:** keep Kotlin package `namespace` separate from Play `applicationId` via one Gradle property (for example `app.applicationId`), so `applicationId` can differ from the namespace without moving source packages.

## 2. Cold start and demo flavors

- **Android 12+ `androidx.core:core-splashscreen` + `androidx.profileinstaller`:** install the splash screen before `setContent`, theme the starting window with the app's vector mark and background, keep the exit animation short, and pair with `profileinstaller` (plus a Baseline Profile generator module for Play apps) and a debug-only `StrictMode` check.
- **Offline Demo/Mock build flavor:** ship `demoDebug` (or an in-memory Demo mode) for every authenticated multi-screen app so emulator QA, TalkBack walks, and Roborazzi baselines run without a live backend.

## 3. TalkBack, catalog, and Roborazzi matrix

- **TalkBack parity:** attach `Role.Tab` + `selected` on tabs and nav items, `Role.Button` / `Role.RadioButton` / `Role.Checkbox` + `toggleableState` on custom rows, `heading()` on top-bar/sheet/section titles, summary `contentDescription` on Canvas charts and heatmaps, explicit `contentDescription` on icon buttons and FABs, and `clearAndSetSemantics {}` on decorative glyphs and chevrons.
- **Component catalog (Android equivalent of Storybook):** shared Compose libraries keep a non-published `:catalog` app module, and multi-route apps keep a debug-only `:catalog` module or `src/debug/` screen rendering library primitives and `:feature:*` screens on demo fixtures with live theme, shape, and font-scale switches. Pair with `@Preview` multipreviews (`@PreviewLightDark`, `@PreviewFontScale`, `@PreviewScreenSizes`). Prefer plain Compose `:catalog` + `@Preview` + Roborazzi over KSP-based browsers that lag behind new AGP/Kotlin toolchains; once a Compose screen exists, update its previews/catalog/Roborazzi PNGs instead of drawing new HTML mockups (`mockup-architect`), and delete losing proposal screens after deciding.
- **Roborazzi matrix (mandatory before UI sign-off):** capture `320x568` (small phone), `390x844` light and dark, `720x900` (medium), `1160x960` (expanded), and `390x844` at **200% font scale** (`LocalDensity` override). On Gradle 9+, set `separateOutputDirs.set(true)` in the `roborazzi {}` block. Cover core full-screen routes as well as component catalog entries; catalog-only shots miss header, scroll and padding interactions.

## 4. Compose polish and visual inspection checklist

- **Material 3 `Snackbar` border gotcha:** `Snackbar(snackbarData = ...)` wraps its inner `Surface` in `padding(12.dp)`, so `.border(...)` on its modifier draws a stray outer transparent box; use the content overload inside a padded `Box` so shape, fill and border share one `Surface`.
- **Locale and money formatting:** format headers and detail dates by locale (avoid raw ISO strings in user-facing chrome) and centralize money formatting with grouping separators and unit tests in `:core:model`.
- **Visually inspect every PNG:** verify no double horizontal insets inside padded cards (`horizontalPaddingDp = 0` when nested), `maxLines = 1, softWrap = false` on status pills, `heightIn(min = ...)` on chart callouts, `weight(1f)` + ellipsis between ranked-bar labels and values, single-column KPI stacking when `fontScale >= 1.5f`, and no truncated dock labels on `320x568` (avoid unnecessary per-label horizontal padding).
- **Dark-mode contrast:** never style active segmented-tab pills with `card` over `elevated` (dark mode luminance flips and makes selected pills look recessed); use `primary`/`accent` fill or verified higher luminance, and verify disabled label contrast instead of applying blind `alpha(0.5f)`.

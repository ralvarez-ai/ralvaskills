# Native Mobile App Audit

End-to-end UI/UX, navigation, ergonomics, layout, and design-system audit for native mobile apps (Android Jetpack Compose first, with platform-agnostic mobile UX and iOS SwiftUI parity). Part of [SKILL.md](SKILL.md); rules come from [ui-ux-architect MOBILE.md](../../frontend/ui-ux-architect/MOBILE.md), [PLATFORMS.md](../../frontend/ui-ux-architect/PLATFORMS.md), and [android-architect](../../frameworks/android-architect/SKILL.md).

## 1. Scope, route inventory, and archetype map

Before judging screens, build a compact inventory:

- **Top tasks (3 to 7):** primary create, read, triage, scan, and pay/receive flows.
- **Navigation graph:** top-level tabs/destinations, pushed detail routes, modal sheets/dialogs, deep links, launcher shortcuts, and home-screen widgets.
- **Target matrix:** compact phone (320 and 390 dp), medium/tablet (600-839 dp), expanded/desktop (840 dp+), landscape, light/dark themes, and 200% font scale / Dynamic Type ([PLATFORMS §1](../../frontend/ui-ux-architect/PLATFORMS.md#1-decide-the-target-matrix-first)).
- **Sampling:** on large apps, review every top-level destination, each screen archetype, and every write sheet; list what was sampled out.

## 2. Screen consolidation and navigation architecture

- **Spot fragmentation:** flag mostly-empty pushed detail screens (>60% blank space or adding only 1-2 fields over the list row), duplicated settings/account hubs with mismatched copy, unreachable dead tabs whose backing ViewModel/controller still issues fetches, and back-stack ping-pong loops (`A -> B -> A`).
- **Keep writes near context:** flag workflows where users must leave a detail screen to re-enter an ID or SKU inside a separate screen/scanner just to perform an action.
- **Navigation chrome budget:** keep compact primary navigation to 3-5 slots; hide bottom bars/floating docks on pushed secondary routes and while the software keyboard (IME) is visible; avoid 3-4 stacked header rows eating more than ~25% of a phone viewport; drop duplicate top-bar actions already present in rail/drawer or pull-to-refresh.
- **Back-stack hygiene:** verify `launchSingleTop` on hub pushes, deep-link back paths, zero empty overflow menus for restricted roles, and platform predictive back (`PredictiveBackHandler` / `BackHandler` on multi-step overlays like 2FA).

Nested mobile pattern decision matrix:

| Entry-Specific Need | Prefer | Instead Of |
| --- | --- | --- |
| Read-only summary adding 1-4 fields over a list row (e.g., listing preview, PO summary) | Modal bottom sheet (`ModalBottomSheet` / `.sheet`) | Full-screen pushed detail route that is >60% blank |
| Quick edit, filter set, adjust/count/transfer, or single-step create | Modal bottom sheet with scrollable body and `imePadding()` | Pushing a new destination or forcing users to navigate to another tab/scanner |
| Inline peek at line items or metadata while comparing multiple rows | Expandable card / accordion row | Pushing and popping back repeatedly |
| Secondary, destructive, or role-gated row/screen actions | Contextual overflow menu (`MoreVert` / `.contextMenu`), hidden when empty | Cluttering the top bar or keeping empty menus visible |
| High-frequency list triage (mark done, archive, quick add) | Swipe action (1 row open at a time, haptics, undo) plus visible tap equivalent | Multi-screen navigation for routine actions |
| Related facets of the same entity/workspace (2-3 views) | Segmented sub-tabs inside one screen | Parallel full-screen routes duplicating headers and search bars |
| Deep multi-step workflow, camera/scanner, or shareable URL target | Full-screen pushed destination (hiding bottom bar/dock) | Deeply scrolling modal sheets or stacked modals |

## 3. Mobile UX, ergonomics, forms, and states

- **Thumb reach and touch targets:** place primary actions in the bottom third (FAB, bottom bar, sticky footer). Require 48x48 dp (Android) / 44x44 pt (iOS) minimum targets, including widgets and inline pills. Check wrapped chip gaps and cramped 3-4 button rows on 320-360 dp phones.
- **Gestures:** confirm swipe/horizontal-scroll rows do not conflict with system edge-back gestures or pagers, and every gesture has a visible tap equivalent.
- **Optimistic writes and data loss:** verify sheets and drafts stay open with user input intact until the server confirms success. Flag clearing carts/forms before async responses, disabling race windows during undo timers, snackbars trapped behind floating docks, and raw platform `Toast`s or silent write completions.
- **Forms and IME:** check `ImeAction.Search`/`Next`/`Done`, focus traversal, `keyboardType`, capitalization on SKU/code fields, OTP paste friendliness, input font size >= 16 sp, scroll-into-view, and non-secret rotation survival (`rememberSaveable`/ViewModel vs `remember`). Never store plaintext passwords in `rememberSaveable` or saved-instance bundles.
- **Required states:** check loading/skeleton (not silent spinners over cached data), first-run vs filtered empty (and filtered-empty pagination traps where "Load more" vanishes while a cursor exists), stale-data refresh/pagination errors (not gated on `data == null`), offline banners with honest cache age (and disabling non-queued writes), permission rationale + Settings fallback + hardware-capability checks (e.g., camera bind failure, torch availability), destructive confirmation dialogs (including sign-out if it wipes local cache), and undo/haptic feedback on commits.

## 4. Layout, edge-to-edge insets, and adaptive size classes

- **Edge-to-edge insets:** verify true edge-to-edge scrolling via list `contentPadding` instead of clipping the `NavHost`/root container with system-bar padding. Ensure `EdgeRail` and permanent drawers exclude `WindowInsets.ime` (do not use `safeDrawingPadding()` on persistent nav chrome) and landscape layouts respect `displayCutoutPadding()`.
- **Adaptive size classes:** verify breakpoints are evaluated on *available pane width* (not raw device width after subtracting a drawer). Check empty-column reflow on expanded dashboards, active-row selection highlights in list-detail panes, max reading-width caps on single-column settings/reference screens, and dedicated landscape layouts for camera/scanner overlays.
- **200% font scale / Dynamic Type:** flag fixed heights, `maxLines = 1` without ellipsis or reflow, non-stacking label/value rows, pill rows using plain `Row` instead of `FlowRow`, and unscrollable modal sheets or empty/error views.
- **TalkBack and VoiceOver:** check headings on screen/section/sheet titles, `Role.*` semantics on custom clickable rows and toggles, `LiveRegionMode.Polite` on async errors/banners/scan results, non-color-only status cues (WCAG 1.4.1), dynamic chart summaries containing actual values, and decorative icon clearing.
- **List recycling and reuse:** check stable `key` and `contentType` on lazy lists, eager `forEach` loops inside single list items, and repeated UI blocks (top bars, filter chips, detail rows, picker fields, ranked metric cards) that belong in shared design-system primitives.

## 5. Styling, theme, and contrast parity

- **Light/dark parity and system bars:** verify status and navigation bar icon contrast updates dynamically when an in-app theme override disagrees with the OS theme.
- **Contrast:** verify >= 4.5:1 text (including `onTertiary` and semantic fills) and >= 3:1 non-text contrast on raised surfaces. Flag washed-out selected chips (e.g., low-contrast container over matching background), unstyled/illegible disabled buttons, bright danger hues on disabled destructive items, and overlays/viewfinders that fail over live camera feeds.
- **Shapes, ripples, and tokens:** check shape-scale consistency across sibling controls (pill vs rounded rect), clickable ripple clipping inside rounded surfaces (`Surface(onClick = ...)` rather than `.clickable` before `Surface(shape = ...)`), and raw hex colors, `Color.*` literals, hardcoded `.dp`/`.sp`, or hardcoded UI strings outside localization files.
- **Design-kit drift:** watch for apps mounting a shared theme wrapper and immediately shadowing it with a duplicate local theme/palette, hand-rolling components that already exist unused in the designsystem or estate kit, or duplicating colors in home-screen widgets.

## 6. Visual capture matrix

Inspect committed snapshot baselines first; capture live screens when baselines are missing or stale:

| Size / Variant | Android (Roborazzi / `adb`) | iOS (`xcrun simctl`) | Catches |
| --- | --- | --- | --- |
| Narrow phone (`320x568`) | Roborazzi small phone or emulator | iPhone SE simulator | Bottom-bar label collisions, cramped button rows, header wrapping |
| Standard phone (`390x844`) light | Roborazzi light / `adb exec-out screencap -p` | Standard iPhone light | Default hierarchy, chip contrast, alignment, chrome budget |
| Standard phone (`390x844`) dark | Roborazzi dark / emulator night mode | Standard iPhone dark | Inverted pills, dark border loss, system-bar icon contrast |
| Large font (`390x844`, 200%) | Roborazzi `fontScale = 2f` | Accessibility XXL Dynamic Type | Clipping, non-stacking label/value rows, fixed heights |
| Medium / tablet (`720x900`) | Roborazzi medium | iPad Split View compact | Rail spacing, duplicate top-bar actions, stretched forms |
| Expanded (`1160x960`) | Roborazzi expanded | iPad regular full width | Broken pane-width breakpoints, empty columns, missing active-row highlight |
| Landscape phone | Emulator rotation capture | Simulator Cmd+Right | Cutout overlap, non-scrollable overlays, camera frame collision |

## 7. Source sweeps (Android Compose and iOS SwiftUI)

Step 3 of the [source-sweep entry order](SKILL.md#audit-guides---read-the-file-that-matches-the-surface) (native mobile equivalent of [RECIPES §6](RECIPES.md#6-source-sweeps) and [WEB_UI §5](WEB_UI.md#5-static-sweep-and-raised-surface-contrast-math)). Treat every hit as a lead to verify in code and PNGs, never as an automatic defect:

```bash
# Android / Jetpack Compose: raw colors, alphas, Toasts, and unlocalized UI strings
rg -n 'Color\(0x|Color\.(Black|White|Red|Green|Blue|Gray)' app feature core/designsystem sync
rg -n '\.alpha\(' app feature core/designsystem
rg -n 'Toast\.makeText' .
rg -n 'Text\("' app feature core/designsystem

# Lifecycle, state survival, and security
rg -n 'collectAsState\(' app feature
rg -n 'rememberSaveable' app feature | rg -i 'pass|secret|token|pin|otp'
rg -n 'PredictiveBackHandler|BackHandler' app feature

# IME, edge-to-edge insets, and haptics
rg -n 'ImeAction|KeyboardOptions|KeyboardActions|imePadding|fitInside' app feature core/designsystem
rg -n 'safeDrawingPadding\(' app feature core/designsystem
rg -n 'displayCutoutPadding\(' app feature core/designsystem
rg -n 'LocalHapticFeedback' app feature

# LazyColumn hygiene, swallowed stale errors, unclipped clickable Cards, and system bars
rg -n 'LazyColumn\(|contentType\s*=' app feature
rg -n 'errorMessage\s*!=\s*null.*(==\s*null|!\s*hasData)' app feature
rg -n 'Surface\(' -A 10 app feature core/designsystem | rg 'clickable\('
rg -n 'enableEdgeToEdge\(' app
```

```bash
# iOS / SwiftUI: hardcoded colors/fonts, deprecated navigation, and safe-area traps
rg -n 'Color\((red:|#|hex:)|UIColor\(' Sources App
rg -n '\.font\(\.system\(size:' Sources App
rg -n 'NavigationView\b' Sources App
rg -n 'ignoresSafeArea\(' Sources App
rg -n 'onTapGesture' Sources App
rg -n 'accessibilityLabel|accessibilityAddTraits' Sources App
```

## 8. Report format and hardware-only checklist

```markdown
# Mobile App Audit: <product> - <YYYY-MM-DD>

**Verdict:** <two sentences: current strength and biggest problems>
**Reviewed:** <modules, shell, snapshot baselines/devices, themes, font scales>
**Not checked:** <hardware-only gaps and sampled-out routes>

## High Impact / Quick Wins
### 1. <Root-cause group> `[UX]`
- **<Finding>** - `path/File.kt:123` (or `shot.png`)
  - *Why it matters:* <user impact>
  - *Change:* <concise proposed fix>

## Larger Refactors
### 1. Screen Consolidation & Nested Mobile Patterns `[Nav]` `[UX]`
| Current Screens / Routes | Fragmentation Evidence | Proposed Consolidated Structure |
| --- | --- | --- |
| `<A> + <B>` | <why fragmented> | <sheet / inline / tabs / expandable card> |

## What Works Well (Preserve)
- <specific strengths so refactors do not regress them>

## Backlog Cross-Reference
- **Already tracked:** <IDs and overlap>
- **Net-new findings:** <concise list>
```

Tags: `[Nav]`, `[UX]`, `[Layout]`, `[Theme]`.

Always list unrun hardware checks under **Not checked**:
- Live one-handed reachability, swipe-vs-back gesture conflicts, and edge-swipe sensitivity.
- TalkBack / VoiceOver live focus order, reading cadence, and dynamic announcements.
- Software keyboard (IME) open/close animations, bar overlap, and predictive-back gesture preview.
- Physical haptics feel, vibration intensity, and reduced-motion behavior.
- Background work under Doze/App Standby, push/local notifications, biometrics, and camera autofocus/torch/barcode readability.
- Split-screen resizing and foldable hinge/posture transitions.

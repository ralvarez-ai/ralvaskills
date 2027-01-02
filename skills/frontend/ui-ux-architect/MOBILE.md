# Mobile and native app craft

How a touch-first app feels right on a phone: navigation, reach, gestures, surfaces, keyboards, states, motion and accessibility. Part of [SKILL.md](SKILL.md); load it with [PLATFORMS.md](PLATFORMS.md) (size classes, insets, input, token mapping) whenever the product ships a native app or a mobile web surface. Compose mechanics live in [android-architect §8](../../frameworks/android-architect/SKILL.md#8-accessibility-theming-and-screenshot-matrix); mockup and redesign limits in [kotlin-architect §11](../../languages/kotlin-architect/SKILL.md#11-ui-mockups-and-redesign-limits).

Platform guidance checked 2026-12-20 against Material 3, Apple HIG and WCAG 2.2 (links at the end).

## 1. Navigation model

- **One primary destination set, three to five items,** in a bottom bar (Material `NavigationBar`) or tab bar (iOS). More items go behind "More", a grouped hub (cards surfacing counts or alerts instead of bare text links), a drawer, or a rail once the width is expanded (`NavigationRail`, `NavigationSuiteScaffold`).
- **Hierarchy gets a back stack, not more tabs.** A detail screen is pushed, reached by Android predictive back and iOS swipe-back.
- **Every primary screen has a route.** Push notifications, share targets and deep links land on a real screen with a working back path, never on a dead end or a tab reset.
- **Modal or push is a decision:** a sheet or dialog for a short task or a confirmation, a pushed screen for anything with its own back stack, multi-step flow or unsaved input.
- **State survives navigation.** Scroll position, filters and draft input come back when the user returns.

## 2. Thumb reach

- **Primary actions in the bottom third.** FAB or bottom bar for create, bottom sheet for quick tasks.
- **Top bars carry context and navigation,** not frequent actions; rare and destructive actions go there or in overflow, away from the accidental-tap zone.
- **Bottom chrome clears the gesture area and the keyboard** with the platform insets (`PLATFORMS.md` §3).

## 3. Touch and gestures

- **Targets:** 48 x 48 dp on Android, 44 x 44 pt on Apple, 44 x 44 px minimum on coarse-pointer web (`PLATFORMS.md` §3). Scale coarse-pointer targets through tokens (`@media (pointer: coarse)`), not per-screen overrides. Decouple hit area from the visible icon box: keep small glyphs optically balanced and expand the tappable region with invisible slop (padding, pseudo-element or platform minimum interactive size) rather than drawing a 44 px bordered square around a 12 to 16 px icon. **Never inflate a visible pill, track or button chrome to 48 dp solely to satisfy target-size lint** - keep the drawn surface tight and extend the clickable bounds transparently.
- **Visual box vs hit-target sizing (and density):** operational/data-dense apps avoid stacking `16dp` screen padding + `16dp` section gaps + `16dp` uniform card padding on compact phones.

| Component | Visual height / padding | Hit target |
| --- | --- | --- |
| Segmented control | `36-40dp` Android / `32-36pt` iOS / `32-36px` web | `48dp` / `44pt` / `44px` coarse (transparent outer slop) |
| Filter chip | `32dp` Android / `32px` web | `48dp` / `44px` coarse |
| Primary / secondary button | `40-44dp` Android (M3 default `40dp`) | `48dp` (`minimumInteractiveComponentSize()`) |
| Top app bar | `56dp` compact operational / `64dp` M3 consumer; `44pt` iOS | `48dp` / `44pt` per icon action |
| Card padding | `12dp` V / `12-16dp` H operational; `16dp` consumer | Whole card if tappable |
| Section gap (compact phone) | `12dp` operational / `16dp` consumer | - |
| List row | `56dp` 1-line (`48-52dp` compact menu), `64-72dp` 2-line | Full row |
| Chart callout / meta strip | `24-28dp` (`2-4dp` V pad) | Non-interactive or `48dp` if tappable |

- **A gesture is an accelerator, never the only path.** Swipe-to-delete, drag and long-press each have a visible tap equivalent (WCAG 2.5.7), and the action is undoable where it destroys data. For swipe rows, keep at most one row open at a time, give haptic confirmation on commit, expose the same actions as screen-reader custom actions, and preserve a tap-through detail path.
- **Use the platform vocabulary:** swipe-back, pull-to-refresh, long-press for selection or context, swipe actions on list rows, fling scroll.
- **Feedback starts at touch-down:** pressed state, ripple or highlight, then the result. Hover-only affordances do not exist here.
- **Haptics confirm, they do not decorate:** success, destructive action, and a threshold reached, through the platform API.

## 4. Surfaces and hierarchy

- **Sheets for tasks, dialogs for decisions, full screen for complex forms.** A bottom sheet is the default container for a short create or filter flow.
- **Platform shapes and elevation** come from the platform scale (`PLATFORMS.md` §4), not a global radius.
- **Transient results get a snackbar with undo;** validation errors stay inline under the field.
- **Loading has a shape:** skeleton for content that will arrive, spinner or progress only for a blocking action, and no flash under 300 ms.

## 5. Forms on a phone

- **One field per row**, label above the input, the right keyboard type, autofill hints, and a full-width submit in reach.
- **The keyboard never covers the focused field or the submit.** Scroll the input into view, resize with the platform's keyboard insets, and keep the action button above them.
- **Prefer picking to typing:** chips, steppers, the platform date and time pickers, and searchable selection sheets.
- **Validate on blur**, keep the error under its field, and preserve everything the user typed when submit fails (`SKILL.md` §6).

## 6. Lists and states

- **A list row is one line plus meta plus a trailing affordance,** and the whole row is the target.
- **Every data surface has loading, error, empty and success** (`SKILL.md` §5), plus **offline and retry**, which a phone hits constantly. Keep offline mode visible in one location (never duplicated in both top bar and banner) without blocking navigation.
- **Distinguish read-only cache from write outbox:** show cache age honestly (`Offline · cached 4m ago`) vs queued writes (`2 pending · Tap to review`), never an ambiguous "Offline" alone. Disable non-queued mutations with an explanation instead of spinning forever; never queue destructive actions silently (confirm first, then queue).
- **Outbox review sheet and reload resilience:** provide a review sheet listing queued writes (entity, action, timestamp, retry/remove). Hard-reloading while offline must still render the cached shell, auth session and last data snapshot; test with network disabled and a hard reload.
- **Paginate on scroll** with a footer indicator, and keep the position on return.
- **Long content respects safe areas and reading width,** and the app never scrolls horizontally.

## 7. Motion on mobile

- **200 to 300 ms for screen transitions,** the platform curve (Material emphasized easing, an iOS spring), shared-element transitions where they explain the change.
- **Never animate while the user scrolls;** jank on a phone is a defect, not a style.
- **Honor Reduce Motion** with a cross-fade or no motion at all (`MOTION.md` §8).

## 8. Accessibility on mobile

- **Font scale to 200% (Android) or Dynamic Type (iOS) reflows the layout.** Do not cap text size; stack side-by-side content when scale is large.
- **TalkBack and VoiceOver:** headings on titles, meaningful order, semantics on custom components (Compose in `android-architect` §8, `accessibilityLabel` in SwiftUI), announcements for async results, and a summary description on charts.
- **Contrast and dark mode hold in both schemes,** and increased contrast, RTL, and reduced transparency are respected (`PLATFORMS.md` §3). When the brand palette is intentional, map it in both schemes instead of adopting dynamic color.
- **Keyboard and Switch Access work on tablets, foldables and desktop modes.**

## 9. Verification on a device

- Walk the top flow with the keyboard open, in landscape, one-handed, at 200% font scale, with TalkBack or VoiceOver on, on airplane mode, and in split-screen or a foldable posture.
- Screenshot baselines: Roborazzi for Compose (`android-architect` §8), the native baseline workflow in [mockup-architect](../mockup-architect/SKILL.md), `toHaveScreenshot` for mobile web.
- **A real device before sign-off** for gestures, back stack, keyboard, haptics and notifications; an emulator is not evidence for those.

## Review checks

- Back walks the top flow on Android and iOS, and every deep link has a back path.
- Every gesture has a tap equivalent, and destructive ones are undoable.
- The keyboard covers neither the focused field nor the submit.
- 200% font scale, landscape, RTL and dark mode reflow without clipping.
- TalkBack or VoiceOver completes the top flow.
- Offline and retry exist on every data surface.
- Bottom bar has three to five destinations, each target is 48 dp or 44 pt.
- One sheet, dialog, snackbar and list row reads as platform-native in shape and elevation.

## Sources

- Material 3 navigation: https://m3.material.io/components/navigation-bar/overview
- Material 3 adaptive navigation: https://developer.android.com/develop/ui/compose/layouts/adaptive
- Material gestures and touch: https://m3.material.io/foundations/interaction/gestures
- Apple HIG, navigation and tab bars: https://developer.apple.com/design/human-interface-guidelines/tab-bars
- Apple HIG, gestures: https://developer.apple.com/design/human-interface-guidelines/gestures
- Apple HIG, sheets: https://developer.apple.com/design/human-interface-guidelines/sheets
- Apple HIG, keyboards and layout: https://developer.apple.com/design/human-interface-guidelines/keyboards
- WCAG 2.2, pointer gestures and target size: https://www.w3.org/WAI/WCAG22/Understanding/pointer-gestures.html
- Android edge-to-edge and insets: https://developer.android.com/develop/ui/compose/system/insets

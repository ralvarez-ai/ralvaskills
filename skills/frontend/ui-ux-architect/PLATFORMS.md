# Platforms and adaptive layouts

How one product stays recognisable and usable across web, mobile and desktop, and across web phone, tablet and desktop. Part of [SKILL.md](SKILL.md); load it with [LAYOUT.md](LAYOUT.md), [VISUAL.md](VISUAL.md), [FLOW.md](FLOW.md) and [MOTION.md](MOTION.md) when the product ships on more than one form factor or platform.

Platform guidance checked 2026-12-18 against Android window size classes, Apple HIG, Windows design guidance, WCAG 2.2 and the CSS modern-web guidance (links at the end).

## 1. Decide the target matrix first

List every surface the product must support, its input methods and its system constraints before drawing screens. A surface not in the matrix is not tested.

| Surface | Layout space | Navigation and chrome | Input and constraints |
|---|---|---|---|
| Web phone | Under 600 px wide; single column | Stacked or bottom navigation; one scroll container | 44 px coarse-pointer targets, 24 px minimum (WCAG 2.5.8); `dvh`/`svh` and `env(safe-area-inset-*)`; URL keeps state; hover is enhancement only |
| Web tablet | 600 to 1023 px; two-pane where content fits | Stacked or split panes; orientation changes | Touch plus keyboard; container queries decide component shape; do not leak tablet layout to wide phone by width alone |
| Web desktop | 1024 px and wider; multi-column | Persistent navigation, toolbars, denser layout | Pointer hover, keyboard shortcuts, focus order; cap reading width; support 200% zoom |
| Android phone, tablet, foldable, desktop | Window size classes: compact under 600 dp, medium 600 to 839 dp, expanded 840 to 1199 dp, large 1200 to 1599 dp, extra-large 1600 dp and wider; heights compact under 480 dp, medium 480 to 900 dp, expanded 900 dp and wider | Compact and medium show one pane; expanded shows list-detail or supporting panes; `NavigationSuiteScaffold` swaps bottom bar and rail | Material 3, edge-to-edge insets, predictive back, 48 dp targets, TalkBack, font scale to 200%, foldable postures; Android 16 ignores orientation and resizability restrictions on large screens (600 dp and wider) |
| iOS and iPadOS | Size classes are compact or regular on each axis; choose layout from the available space, never from device type or orientation | iPhone tab bar or stack; iPad sidebars, split views and toolbars with multitasking, Slide Over and Stage Manager; Mac Catalyst and iPhone Mirroring can resize the window | Touch and iPad pointer/keyboard, Dynamic Type, 44 pt targets, safe areas including the Dynamic Island, VoiceOver, reduce motion and transparency |
| macOS | Resizable windows, not a stretched phone | Menu bar, toolbars, sidebars, standard window controls, multiple windows and documents | Pointer, full keyboard access and shortcuts, standard controls and focus rings, VoiceOver, SF Symbols |
| Windows and Linux desktop | Resizable windows and multi-monitor | Native window chrome, menu or header bars, sidebars and shortcuts; follow Fluent 2 on Windows and the desktop environment's HIG on Linux | Keyboard access including mnemonics, high-contrast themes, display scaling, assistive technologies; never imitate macOS chrome on Windows or the reverse |
| Cross-platform frameworks (Compose Multiplatform, Flutter, React Native) | Shared layout code across targets | Keep brand and navigation model shared, but use platform-native controls at seams (pickers, permissions, back gestures, keyboard) | Test each target host separately; a shared widget that feels foreign on one platform is a defect |

## 2. Adaptive layout rules

- **Size class or container width, not device detection.** Apple HIG says size classes describe the actual available space; device type and orientation are not useful layout inputs. Android window size classes change during the app's life with orientation, multitasking, folding and resizing; pass the class down as state.
- **Replace layout, do not shrink it.** Adaptive apps swap navigation components, panes and content density instead of scaling a phone screen up. Show a bottom bar on compact and a rail on expanded; show one pane on compact/medium and list-detail or supporting-pane on expanded.
- **Use the platform's adaptive layouts.** On Android prefer `ListDetailPaneScaffold`, supporting-pane scaffolds and `NavigationSuiteScaffold` over hand-rolled breakpoints. On Apple use size classes, safe areas and standard split/navigation containers. On the web use container queries for components and project-level breakpoints for the shell.
- **Design the large layout first when space is the constraint.** Android guidance starts from expanded, then decides what medium and compact need; on the web start from the content and the narrowest supported width, then let the shell expand.
- **Breakpoints belong to the product.** Reuse the project's steps; do not invent per-screen thresholds. Content shape changes (a card turns horizontal, a table becomes rows) belong to container queries, not the viewport.
- **Test the matrix, not one happy size.** Web: check at least 320, 375, 768, 1280 and 1920 px plus a short landscape phone. Android: compact, medium, expanded, large and extra-large widths and the height classes. Apple: compact and regular in both axes. Every target: 200% text scale or font scale, dark and light, increased contrast, RTL, long and empty content, keyboard-only, touch and pointer, reduced motion, and split-screen or resized windows where supported.

## 3. Input and interaction contract

- **Target sizes by platform:** 44 x 44 pt on Apple, 48 x 48 dp on Android, 44 x 44 px on coarse-pointer web with 24 x 24 px minimum everywhere (WCAG 2.5.8).
- **Every capability has a non-hover path.** Hover previews, tooltips and drag interactions need touch and keyboard equivalents; dragging must have a single-pointer alternative (WCAG 2.5.7).
- **Keyboard parity on desktop and web:** visible focus (WCAG 2.4.7), focus never fully obscured by sticky chrome (WCAG 2.4.11), sensible tab order, Escape to dismiss, shortcuts discoverable.
- **Respect system navigation and chrome:** Android predictive back and gesture insets, iOS swipe-back and safe areas, macOS menu-bar commands, Windows window controls. Never draw fake OS chrome over native controls.
- **Respect platform settings:** Dynamic Type or font scale, Reduce Motion, Reduce Transparency, Increase Contrast, dark mode, high-contrast desktop themes, RTL and locale formats.
- **System surfaces stay system-owned:** permission dialogs, keyboards, share sheets, pickers, notifications and home-screen widgets follow platform templates; design the surrounding flow and the denied/empty/offline states, not the system dialog.

## 4. Shared tokens, native expression

- **Use the DTCG design-token format** for the source of truth: `$type`, `$value`, aliases such as `{color.surface}`, and composite tokens for typography, shadow and border. Keep three tiers: primitive values, semantic roles, component aliases.
- **Map semantic roles per platform:** CSS custom properties on the web, `MaterialTheme.colorScheme`, `typography`, `shapes` and density in Compose, `Color`/`TextStyle`/`ShapeStyle` in SwiftUI, Fluent tokens on Windows. Name the mapping in one table; never copy raw palette values into screens.
- **Shape and elevation map per platform.** Shape and elevation are tokens like colour and type, not one global radius. On Android use the Material 3 shape scale (none 0, extra-small 4, small 8, medium 12, large 16, extra-large 28 dp) and the platform's component defaults (bottom sheet and dialog 28, FAB 16, card 12, chip 8, field 4, filled button full pill; menus and extended FABs follow the component defaults). Use Material elevation levels with tonal surfaces for overlays, and map cards, fields, chips, buttons, sheets and FABs to platform shapes. Apple and Windows/Fluent map to their own corner and material/shadow systems instead of copying Android numbers. A sharp or editorial brand keeps its marks, charts, hairlines and type direction on the brand layer, but every surface a finger presses, drags or opens takes the platform's shape and elevation unless flattening is a written, scoped decision. Never zero `MaterialTheme.shapes` or a platform's default component shapes by default.
- **Shared brand, native controls.** Brand colour, type direction, motion principles and spacing can be shared; navigation, pickers, dialogs, focus rings and accessibility semantics should still match each platform. An editorial sharp/hairline system is a brand layer: translate it to the platform's surface shapes before porting it to touch.
- **Web phone and native phone parity.** When a product ships both mobile web/PWA and a native app, keep vocabulary, section order and phone information budget aligned (folding empty future periods, dropping duplicate summary panels, surfacing actionable alerts). Let only chrome and platform capabilities differ (navigation shell, push vs local reminders, biometrics, offline cache), and keep screen maps consistent across menus and specs (never list a stub route in navigation while marking it excluded in the spec).
- **Modern CSS layout defaults:** CSS Grid for two dimensions and Flexbox for one, `subgrid` when nested children must align to a parent's tracks, `grid-template-columns: repeat(auto-fit, minmax(min(18rem, 100%), 1fr))` for card grids, `container-type: inline-size` with `@container` for component shapes, `clamp()` with a `rem` term for fluid type, logical properties (`margin-inline-start`) for RTL, and `dvh`/`svh` with safe-area insets for mobile chrome.

## 5. Platform conformance checks

| Check | How |
|---|---|
| Layout changes by size class, not device or orientation | Resize the window or rotate the device; panes and navigation follow available space |
| System back and navigation behave natively | Walk the top flow with Android back gesture, iOS swipe-back and desktop keyboard |
| Safe areas and insets respected | Capture with edge-to-edge display, notch or Dynamic Island, and a short landscape window |
| Touch, pointer and keyboard all complete the top flow | Repeat the flow three ways; no hover-only or drag-only path |
| Platform chrome and system surfaces stay native | Inspect navigation, permissions, pickers, dialogs, keyboard and window controls |
| Font scale and contrast settings hold up | 200% text scale, dark/light, increased contrast, RTL, reduced motion |
| Tokens map to platform roles | Compare one semantic token in CSS, Compose/SwiftUI/Fluent; no raw palette values in screens |
| Shapes and elevation read as platform-native | Compare one sheet, FAB, dialog, chip and field against the platform's shape and elevation defaults; brand overrides are documented |

## Sources

- Android window size classes: https://developer.android.com/develop/ui/compose/layouts/adaptive/window-size-classes
- Android adaptive apps: https://developer.android.com/develop/adaptive-apps/guides/get-started-with-adaptive-apps
- Apple HIG layout: https://developer.apple.com/design/human-interface-guidelines/layout
- Apple HIG designing for iPadOS and macOS: https://developer.apple.com/design/human-interface-guidelines/designing-for-ipados and https://developer.apple.com/design/human-interface-guidelines/designing-for-macos
- Windows app design: https://learn.microsoft.com/en-us/windows/apps/design/
- WCAG 2.2 quick reference: https://www.w3.org/WAI/WCAG22/quickref/
- WAI-ARIA Authoring Practices: https://www.w3.org/WAI/ARIA/apg/
- Chrome modern CSS layout guidance: https://developer.chrome.com/docs/modern-web-guidance/guides/css/css-layout
- DTCG design token format: https://www.designtokens.org/tr/drafts/format/

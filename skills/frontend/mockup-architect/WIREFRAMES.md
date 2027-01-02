# Choosing a method and lo-fi wireframes

Method selection matrix, Storybook/native sunset rule and lo-fi wireframe mode. Part of [SKILL.md §4](SKILL.md#4-choosing-a-method-and-lo-fi-wireframes).

## 1. Which method

| Case | Method |
|---|---|
| New component in a shared library | a story in the library's workbench (Storybook for web kits, debug `:catalog` + `@Preview` + Roborazzi for Compose kits) |
| Changing an existing web screen, shell, or style layer in an app with Storybook | a story in the app's Storybook (real tokens + components + live toolbar switchers for theme, style, palette, density and viewport) |
| Changing an existing web screen in an app without Storybook | snapshot plus `proposal.css` ([SKILL.md §6](SKILL.md#6-proposals-for-a-screen-that-already-exists)) |
| Existing native screen with Compose code | `@Preview` multipreviews + debug `:catalog` + Roborazzi baselines (`android-architect` §8) |
| Pre-code native or desktop exploration (no screen exists yet) | capture simulator/emulator/window baseline if present, then draw only the proposed delta beside it |
| New greenfield screen, brand, or landing pitch (no React/Compose shell yet) | HTML on the app's own tokens, reusing the shared mockup library |
| New screen whose structure is not settled yet | lo-fi wireframe first (below), then high fidelity on the app's tokens |

**Anti-clutter / sunset rule:** once a web app adopts Storybook (or an Android app adopts `:catalog` + Roborazzi), new UI proposals go there rather than into `mockups/`. Keep permanent stories/catalog screens only for shipped components and required states; **delete losing proposal stories/screens and update the tracking index in the same wave as promotion** (Git keeps history). Mark shipped HTML rounds as `shipped`/`superseded` in `mockups/README.md` and prune unreferenced captures. Do not add a mockup framework or a build step for throwaway brand/landing pitches. For native and desktop, map CSS tokens to the platform theme roles and keep device frames at real platform sizes; see [PLATFORMS.md](../ui-ux-architect/PLATFORMS.md). `snapshot.py` needs a URL, so native screens use screenshots (`adb exec-out screencap -p` for Android, `xcrun simctl io booted screenshot` for iOS, OS window capture for desktop) tiled into a contact sheet with an image tool (for example Pillow or ImageMagick `montage`) instead of HTML diffs; `app-reviewer`'s `capture.py` only navigates TOML web URLs via Playwright and does not accept local PNG inputs.

## 2. Lo-fi wireframes (structure before style)

When a screen's structure is not settled yet - what regions exist, what order they read in, how they reflow - draw a lo-fi wireframe before spending a round on tokens. It is the same self-contained `.html` in the same dated round folder, with the visual layer paused:

- **No app tokens, no palette.** Grayscale boxes and labels on a neutral background; a system font stack only. Colour, radii, type scale and the `pv-bar` variant axes come back in the high-fidelity round, not here.
- **Structure is the question.** One question per page as always, but the question is structural: hierarchy, region order, what collapses or moves at each breakpoint. A wireframe that needs colour to be judged is a high-fidelity mockup wearing a disguise.
- **Show the size classes, not devices.** Draw each targeted size class (phone / tablet / desktop) side by side or toggled, never device or orientation names ([LAYOUT §6](../ui-ux-architect/LAYOUT.md#6-responsive)). Mark where columns stack, panels become sheets, toolbars collapse.
- **Show the states that touch data.** Empty, loading, error and success, not just the happy path ([ui-ux-architect §5](../ui-ux-architect/SKILL.md#5-the-four-required-states---loading-error-empty-success)). A first-time empty and a filtered empty are different boxes.
- **Real or marked-sample content.** Placeholder text is fine; real numbers are better. The wireframe decides placement and density, not copy.
- **Promote, do not fork.** When the structure is agreed, the high-fidelity round reuses the same folder and layers tokens on the agreed skeleton; the wireframe stays as the round's `proposal` history. Do not redraw the structure from scratch in the hi-fi pass.

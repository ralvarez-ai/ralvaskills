---
title: Add AGP 9 KMP library, dark-mode tabs, NavigationRail, configurable FLAG_SECURE, and 320dp dock rules to android-architect
priority: p1
section: ralvaskills
topics:
    - android-architect
---
## Resolution (2026-12-31)

Updated `skills/frameworks/android-architect/SKILL.md`:
- §1: AGP 9 + KMP root projects must use `com.android.kotlin.multiplatform.library` for Android sibling subprojects.
- §3: apply `.fillMaxHeight()` to both `NavigationRail` and adjacent `VerticalDivider` when using `verticalScroll()`.
- §4: configurable `BuildConfig.BLOCK_SCREENSHOTS` pattern for `FLAG_SECURE` (`false` debug / `true` release, API 33+ recents hidden always, locked/`< API 33` enforced always).
- §6: generalized Glance palette sharing helper (`palette.widgetPalette(darkTheme)`).
- §8: `320x568` dock label truncation check, dark-mode segmented-tab luminance trap, and disabled label contrast check.

Privacy check clean.

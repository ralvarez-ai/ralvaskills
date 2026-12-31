# Flow

How a person gets from intent to done: information architecture, navigation, tasks, forms, feedback and recovery. Part of [SKILL.md](SKILL.md).

## 1. Write the flows first

- **List the top tasks** (3 to 7), ranked by frequency and consequence.
- **Write each as steps**: entry point, decision, action, feedback, next place. Include the unhappy branches: no permission, no data, validation failure, network loss, session expired.
- **Count steps and context switches** for the top task. Remove, default or defer every step that does not need the user.
- **Design entry from the middle.** People arrive from links, notifications and search, not from your home page.

## 2. Information architecture

- **Group by the user's nouns and tasks**, not by team or database table.
- **Shallow and labeled**: primary navigation of about 5 to 7 items; the current location is always visible (highlight, title, breadcrumb on deep trees).
- **One home for each thing.** Shortcuts may point to it; copies of it may not exist.
- **Keep workspace-wide scope switchers discoverable.** When a workspace holds multiple scope values (e.g. currencies, tenants, regions), keep the switcher accessible outside section-only filter popovers; hide it when only one value exists.
- **Search** when the collection is larger than someone can scan; a command menu for expert tools.

## 3. Navigation and URLs

- **The URL is the state worth keeping**: page, selected record, tab, filters, sort, page or cursor. Reload, share and back all work.
- **Links navigate, buttons act.** A link works with middle click and "open in new tab".
- **Back does what the user expects**: it leaves the page or closes a full-screen layer, and restores scroll and filters on return.
- **Do not trap**: no redirect loops, no history spam from every filter keystroke (replace, do not push).
- **Move focus and announce** on client-side route changes; update `document.title`.

## 4. Choosing the surface

| Need | Use | Not |
|---|---|---|
| Quick, small, contextual choice | popover or menu | modal |
| Focused decision that must block | dialog | a new page |
| Secondary work while keeping context | side panel or sheet | stacked dialogs |
| Long, multi-step or shareable work | a page | a dialog that scrolls forever |
| Rare detail | disclosure in place | a tooltip holding essentials |

Never stack modals. Every layer closes with Escape and returns focus to its trigger.

## 5. Forms and input

- **Ask only what is needed now.** Prefill, infer and default; never ask twice for the same thing (WCAG 3.3.7).
- **One column**, grouped under headings, field width hinting the answer.
- **Native semantics**: `<form>`, `<label>`, the right input `type`, `autocomplete` on every relevant field.
- **Errors below their field**, connected with `aria-describedby`.
- **While submitting**, set `aria-disabled="true"` (not `disabled`, which drops focus) and ignore further submits in the handler.
- **Mark the minority**: if most fields are required, mark the optional ones.
- **Validate on blur and on submit**; once a field is in error, revalidate as the user types so the message clears at once.
- **On failed submit**, keep every value, move focus to the first problem, summarize if the form is long.
- **Wizards only for real dependencies**: show progress, allow going back without losing data, review before commit.
- **Guard unsaved work**, or autosave and say so.
- **Sign-in allows paste and password managers** (WCAG 3.3.8).

## 6. Feedback

| Time since the action | Feedback |
|---|---|
| under 100 ms | the control reacts (pressed, toggled); nothing else needed |
| 100 ms to 1 s | state change in place; no spinner before about 300 ms |
| 1 to 10 s | skeleton or spinner with a label; the rest stays usable |
| over 10 s | progress with a measure or steps, cancel, and leave-and-come-back |

- **Answer where the user is looking**: next to the control or item, not only in a far corner.
- **Toasts for low-stakes confirmations only.** Anything the user must read or act on stays on the page.
- **Show the result**: the new item appears, is highlighted, and is scrolled into view if it landed off screen.

## 7. Safety and recovery

- **Undo beats confirm** for frequent, reversible actions.
- **Confirm only the irreversible**, naming the object and the consequence; require typing the name for large destruction.
- **Every error has a way forward**: retry, edit, contact, or go back. Preserve input.
- **Expired session**: re-authenticate in place and resume the action.
- **Offline or flaky network**: say so, keep what is shown, queue or disable with a reason.
- **A disabled control explains itself**, or stays enabled and explains on use.
- **Filter peer pickers to valid pairs.** When an action links two records that must share a constraint (e.g. active, matching currency or scope), filter source and destination pickers to compatible options, reset the dependent selection when the source changes, and disable the action when no valid pair exists.

## 8. First use and growth

- **First-run empty states teach by offering the first action**, not a tour.
- **Progressive disclosure**: common options visible, advanced behind one clear step.
- **Help sits in the same place on every page** (WCAG 3.2.6).
- **Offer an accelerator** for repeat users (shortcuts, bulk actions, remembered choices) without hiding the plain path.
- **Anything draggable has a non-drag way** (WCAG 2.5.7).

## Review checks

Walk each top task in a browser, keyboard only for one pass and on a phone for another, and record:

| Check | How |
|---|---|
| Steps, clicks and dead ends per task | count while walking |
| Reload, back and shared link keep the place | do all three mid-task |
| Errors preserve input and offer a way forward | submit bad data; go offline; return 500 and 401 |
| Double submit is harmless | click twice, press Enter twice |
| Focus lands somewhere sensible after every action | keyboard pass |
| Empty and first-run states lead to an action | use a fresh account or empty data |

## 9. Offline PWA feedback and focus hygiene (December 2026)

- **Distinguish offline read-only cache from offline write outbox** in banners: say `Offline · cached 4m ago` vs `2 pending · Tap to review`, never an ambiguous "Offline" only.
- **Disable non-queued mutations with an explanation** while offline instead of spinning a pending state forever; queued mutations show pending count and a review path.
- **Do not duplicate the same offline status** in both a top bar and a banner; pick one location.
- **Suppress the programmatic `main h1:focus` outline** on route changes while preserving screen-reader focus, and keep `:focus-visible` for interactive elements.
- **Surface a first-error-per-message scope** (`ErrorScope`/`ErrorBoundary`) so one outage does not announce four identical error cards on a dashboard.

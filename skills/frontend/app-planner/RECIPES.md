# App Planner - Recipes

Output skeleton for [SKILL.md](SKILL.md). One document, stored where the project keeps its designs.

## 1. Plan document

```markdown
# <product> app plan

## Users and tasks
<who, devices, top tasks ranked>

## Flows
<task: entry - steps - result; unhappy branches>

## Screens
| Route | Archetype | Primary action | URL state | Rendering | Data freshness | Offline / failure | Access |
|---|---|---|---|---|---|---|---|

## Look and layout
<target platform and form-factor matrix, shell, navigation, size-class and narrow-screen behavior, insets, density, character, type, color roles, themes, token-to-platform mapping (colour, type, shape, elevation), motion>

## Agentic design loop
<grading criteria, generator/evaluator split, context passed to the agent; generator never approves its own screen>

## Architecture
<framework and why, rejected alternative, folders, API layer, state placement, offline and failure handling, auth model (cookie+CSRF/Origin, OIDC+PKCE/Keychain, or Wails jar), roles, expired-session and forbidden screens>

## Budgets
| Budget | Target | Enforced by |
|---|---|---|

## Delivery
<slices in order, each with what can be opened and judged>

## Decisions and open questions
```

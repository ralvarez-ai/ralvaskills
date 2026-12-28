# app-planner (digest)

Plan a website, web app or native app before building: flows, screens and URL map, target matrix, rendering model, framework, boundaries, state, auth, budgets, delivery order, agentic loop.

## Always-on rules

- User flows and screen map come before architecture; every route also gets URL semantics (slug convention, canonical URL, indexable vs `noindex` + reason, redirects). That URL map is the app's sitemap.
- Decide the target matrix first: web phone/tablet/desktop, Android, iOS/iPadOS, macOS, Windows/Linux or cross-platform; map colour, type, shape and elevation tokens to platform roles.
- Start static; move to server or client rendering only when a requirement forces it.
- Set the agentic loop in the plan: grading criteria, generator/evaluator split and context; a generator never approves its own screen.
- In an existing app, existing choices stand unless a requirement breaks them.
- Set quality budgets with the check that enforces each.

## Hard constraints

- Never enforce authorization only in the client.

Invoke the full skill when: starting a new site, web app or native app, or adding a large area to one.

Full guide: invoke the app-planner skill.

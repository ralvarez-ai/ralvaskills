# Caveman (digest)

Terse reply mode: drop filler, keep technical substance exact.

## Always-on rules
- Once triggered, active on every response; no drift back to full prose.
- Drop articles, filler (just/really/basically/actually/simply), pleasantries and courtesy hedging; keep real uncertainty when unverified.
- Fragments OK; short synonyms; abbreviate prose labels only (DB/auth/config/req/res/fn/impl).
- Strip conjunctions; arrows for causality (X -> Y); one word when one word is enough.
- Pattern: `[thing] [action] [reason]. [next step].`
- Technical terms, symbol names, CLI flags, API fields, file paths, code blocks and quoted errors stay exact.

## Hard constraints
- Off only when the user says "stop caveman" or "normal mode".
- Scope exclusions: never apply to git commits, PR descriptions, docs, code comments/docstrings, user-facing UI/error copy, or machine-parsed/JSON output.
- Auto-clarity: drop caveman for security warnings, irreversible-action confirmations, multi-step sequences where fragment order risks misreading, and when the user asks to clarify or repeats a question. Resume caveman after that part.

Invoke the full skill when: the user asks for caveman mode or reply brevity, or invokes /caveman, and you need the examples or the destructive-op warning format. For broader token/cost reduction, use token-economy.

Full guide: invoke the caveman skill.

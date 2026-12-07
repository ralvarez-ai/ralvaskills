---
title: Commit the oasdiff skill bump in the 42 repos that reference the two skills
priority: p2
section: ralvaskills
topics:
    - rsk
    - skills
---
`rsk update` ran in every project under `~/Dev/active/projects` that names `rest-api-architect` or `api-contract-reviewer`, and all 42 now resolve `rest-api-architect 1.2.4` and `api-contract-reviewer 1.2.0` in `.rsk/rsk.lock`. Nothing was committed, so those 42 working trees carry a modified `.rsk/rsk.lock`, plus `.rsk/SKILLS.md` or an `opencode/skills/...` link in the repos where the skill is pinned.

Only `automation-labs-mando` pins `rest-api-architect`, so it is the only digest that gained the oasdiff rule.

Action: commit the lock (and digest) per repo with a `chore(rsk): bump rest-api-architect to 1.2.4` message, after reviewing that no repo picked up unrelated manifest changes. Do not fold other working-tree changes into those commits.

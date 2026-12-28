---
title: Plan the major dependency upgrades
priority: p3
section: ralvaskills
topics:
    - deps
    - major-upgrades
---
Revisión de majors el 2026-12-16 (informe `/tmp/opencode/sweep/major-review-2026-12-16.tsv` y copia durable `~/Dev/sweep-2026-12-16/major-review-2026-12-16.tsv`; ambos directorios se eliminaron). Formato: **actual → última del mismo major → última major**.

Hallazgos en este repo: **1 pares repo/paquete**, **1 paquetes únicos**.

**TypeScript/JS**
- `typescript`: 5.9.3 → 5.9.3 → **7.0.2**

**Notas de migración y orden sugerido**
- TypeScript 7: revisar tsconfig/opciones eliminadas y plugins (typescript-eslint) antes de subir; probar `tsc --noEmit` aislado.
- Solo TypeScript 7 en fixture/package del repo; actualizar con typecheck/test.

Gate: aplicar majors en PRs pequeños por bloque (tooling/tests, runtime, CLI/API), sin mezclar cambios de runtime con tooling; `build`/`typecheck`/`test`/`lint` verdes en cada paso. No tocar tareas/snapshots generados.

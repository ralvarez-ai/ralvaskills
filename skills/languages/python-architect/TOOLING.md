# Python Tooling Reference

Companion to [SKILL.md §11](SKILL.md#11-tooling). Pinned versions live in [STACK.md](STACK.md).

## Environment + packaging (`uv`)

- `uv` replaces `pip`, `pip-tools`, `virtualenv`, `pyenv`. Single binary, fast.
- Commit `uv.lock`; run `uv sync --frozen` in CI.
- Prefer `uv_build` for pure-Python packages with `py.typed` package directories.
- Keep container-facing `requires-python` floors explicit when they lag the workspace pin (e.g. `>=3.12` containers alongside a newer `3.14` workspace).

## Lint + format (`ruff`)

- `ruff` replaces `black`, `isort`, `flake8`, `pyupgrade`. One config, one tool.
- Drop-in template: [`assets/ruff.toml`](assets/ruff.toml) - copy to your project root as `ruff.toml` (or fold into `pyproject.toml` under `[tool.ruff]`) and set `known-first-party` to your package name.
- Run `ruff check` and `ruff format --check` on every commit; treat warnings as errors.
- **Correctness & bugs:** `F` (pyflakes), `B` (bugbear, incl. `B006`/`B008` mutable defaults - see [SKILL.md §3](SKILL.md#3-data-structures--memory), and `B904` exception chaining - see [SKILL.md §7](SKILL.md#7-errors--testing)), `ASYNC` (asyncio anti-patterns - see [SKILL.md §5](SKILL.md#5-concurrency--resources)), `RUF` (ruff-specific, e.g. `RUF012` mutable class defaults).
- **Security:** `S` (flake8-bandit) - SQL/command injection, hardcoded secrets, weak crypto. Test files relax `S101`/`S105`-`S107` via `per-file-ignores` since asserts and fixture creds are expected there.
- **Typing discipline:** `ANN` (typed signatures - the mypy `--strict` baseline), `TC` (`TYPE_CHECKING` guards, with `runtime-evaluated-base-classes` for Pydantic and `runtime-evaluated-decorators` for FastAPI/Typer/`pydantic.validate_call` - see [SKILL.md §3](SKILL.md#3-data-structures--memory)), `PYI` (stub-file quality).
- **Modernization:** `UP` (pyupgrade - see [SKILL.md §1](SKILL.md#1-typing--domain-safety)), `FURB` (refurb), `PERF` (perflint). `FA` (future annotations) is intentionally omitted on Python 3.14 because PEP 563 `from __future__ import annotations` disables PEP 649 deferred annotations.
- **Style & structure:** `I` (isort), `N` (pep8-naming), `C4` (comprehensions), `SIM` (simplify), `RET`/`RSE` (control-flow and raise style), `PIE`, `PTH` (pathlib over `os.path` - see [SKILL.md §9](SKILL.md#9-stdlib-defaults)), `ISC`, `TID`, `A` (no builtin shadowing).
- **Complexity & size:** `PL` (pylint subset), thresholds tuned in `[lint.pylint]` (`max-args = 7`, `max-branches = 12`, `max-returns = 6`, `max-statements = 50`) - split functions instead of suppressing.
- **Test style:** `PT` (flake8-pytest-style) - fixture/mark parenthesis conventions tuned in `[lint.flake8-pytest-style]` (see [SKILL.md §7](SKILL.md#7-errors--testing)).
- **Docs & dead code:** `D` (pydocstyle, Google convention - see [SKILL.md §8](SKILL.md#8-documentation)), `ERA` (eradicate - no commented-out code).
- **Test-file relaxations:** `per-file-ignores` drops `ANN`, `D`, `S101`, `PLR2004`, `SLF001`, `INP001` under `tests/**` - type hints and docstrings on test functions add noise without value; asserts, magic numbers, and private-member access are the point of a test.
- **Auto-fix guardrails:** `fixable = ["ALL"]`, but `unfixable` excludes `ERA`, `F401`, `F841` - never let `--fix` silently delete commented-out code or unused imports/locals; those need a human decision.

## Type checking (`mypy`)

- `mypy --strict` as the baseline - no `Any`-by-default escape hatches.
- Drop-in template: [`assets/mypy.ini`](assets/mypy.ini) - copy to your project root (or fold `[mypy]` into `pyproject.toml`'s `[tool.mypy]`) and set `packages` to your package name.
- **Beyond `--strict`:** `warn_unreachable` catches dead branches that `--strict` misses. (`warn_redundant_casts`, `warn_unused_ignores`, `strict_equality`, and `extra_checks` are already enabled by `strict = true`, listed explicitly in `assets/mypy.ini` for visibility.)
- **Per-module overrides:** relax `disallow_untyped_defs` under `tests.*` (fixtures and `@pytest.mark.parametrize` routinely defeat full inference); `ignore_errors` under `migrations.*` (Alembic-generated, not hand-typed); scope `ignore_missing_imports` to named untyped dependencies instead of a blanket override, which would silently swallow first-party import typos too.
- **CI parity:** run `ruff check`, `ruff format --check`, and `mypy` as three separate, mandatory CI gates - a formatting fix should never ride along with a type fix in the same commit.
- **Faster native checkers:** `ty` (Astral) and `pyrefly` (Meta) are Rust checkers that run in a fraction of the time. Evaluate them on the same tree, but keep `mypy --strict` as the gate until one reaches parity: a checker that misses an error is worse than a slow one.

## Git hooks, data frames, native extensions & tests

- **Git hooks:** `prek` (Rust rewrite of `pre-commit`) runs the same `.pre-commit-config.yaml` much faster. Keep the hook set to the tools above (`ruff`, `ruff format`, `mypy`, `pytest` on changed files); never let a hook rewrite files silently.
- **Data frames:** `polars` over `pandas` when a frame is genuinely needed (columnar, lazy, Rust core). Keep `numpy` for arrays and maths; do not pull a data-frame library into a service that only sums a few rows.
- **Native extensions:** `maturin` builds Rust-backed Python packages, the pattern behind the fast cores of pydantic and polars. Reach for it only when a hot path is proven slow by a profile, not pre-emptively.
- **Test:** `pytest-cov` coverage gate in CI (pytest 9 + `pytest-asyncio`: see [SKILL.md §7](SKILL.md#7-errors--testing)).

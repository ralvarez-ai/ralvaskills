# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

| Dependency | Version | Purpose |
|---|---|---|
| python | 3.14 | Language (inherits [python-architect](../../languages/python-architect/STACK.md)) |
| uv | 0.14.0 | Environment, editable install of `src/<pkg>`, `uv_build` backend |
| scikit-learn | 1.9 | `Pipeline`, `ColumnTransformer`, CV, searches, metrics |
| pandas | 3.1 | Data frames and results tables |
| numpy | 2.5 | Arrays |
| joblib | 1.6 | `Memory` fit cache, model persistence |
| matplotlib | 3.11 | Plots |
| jupyterlab | 4.6 | Notebook UI |
| ipykernel | 7.4 | Kernel, `%autoreload` |
| nbconvert | 7.17 | Headless execution (`--execute`) |
| pytest | 9.2.0 | Package tests |

## Notes

- **Caching:** `joblib.Memory` is the default fit cache because it invalidates on model parameters, data, and the cached wrapper's own code - not on custom transformers, helper functions, or library upgrades called inside `fit()`. Bump a `cache_version` argument or clear `results/cache` after feature/helper edits. Name-keyed `.joblib` files are reserved for expensive searches, with the variant in the path and atomic temp+replace writes.
- **Execution:** `nbconvert --execute` into a separate file is the default headless runner; `papermill` is the alternative when a notebook needs injected parameters.
- **Gradient boosting libraries** (LightGBM, XGBoost) are project choices, not pinned here; pin them in the project's `pyproject.toml`.

_Last reviewed: 2027-01-01_
_Skill version at last review: 1.1.2_

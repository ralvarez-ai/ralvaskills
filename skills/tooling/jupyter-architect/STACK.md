# Stack Versions

| Dependency | Pinned version | Purpose |
|---|---|---|
| python | 3.14 | Language (inherits [python-architect](../../languages/python-architect/STACK.md)) |
| uv | 0.13.10 | Environment, editable install of `src/<pkg>`, `uv_build` backend |
| scikit-learn | 1.9.1 | `Pipeline`, `ColumnTransformer`, CV, searches, metrics |
| pandas | 3.1.1 | Data frames and results tables |
| numpy | 2.5.5 | Arrays |
| joblib | 1.6.0 | `Memory` fit cache, model persistence |
| matplotlib | 3.11.2 | Plots |
| jupyterlab | 4.6.6 | Notebook UI |
| ipykernel | 7.4.0 | Kernel, `%autoreload` |
| nbconvert | 7.17.2 | Headless execution (`--execute`) |
| pytest | 9.2.0 | Package tests |

## Notes

- **Caching:** `joblib.Memory` is the default fit cache because it invalidates on model parameters, data and function code; name-keyed `.joblib` files are reserved for expensive searches, with the variant in the path.
- **Execution:** `nbconvert --execute` into a separate file is the default headless runner; `papermill` is the alternative when a notebook needs injected parameters.
- **Gradient boosting libraries** (LightGBM, XGBoost) are project choices, not pinned here; pin them in the project's `pyproject.toml`.

_Last reviewed: 2026-11-29_
_Skill version at last review: 1.0.0_

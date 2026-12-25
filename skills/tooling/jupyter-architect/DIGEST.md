# Jupyter notebooks (digest)

ML notebooks as a thin, numbered story over a `src/<pkg>` package, with disk caches so a fresh kernel reruns fast.

## Always-on rules
- One notebook at the repo root; logic in `src/<pkg>/` (domain name, `src/` layout, editable via `uv sync`); `data/` and `results/` gitignored.
- Package holds constants (`config.py`), `StrEnum` experiment axes, frozen dataclasses for specs and results, factories that take every input as an argument.
- Setup cell first with `%autoreload 2`; `## N.` headings in markdown only; an italic caption before every code cell.
- Deliverable sections first; extras as `## N. Experiment (outside the deliverable): ...`; summary of all results last; `_Interpretation: pending._` until written.
- Caches: data guard on the exact path read; `joblib.Memory` `fit_cached` defined in the package (clone before fit, return fit time; bump `cache_version` or clear on transformer/helper edits); searches cached atomically under `results/tuning/<variant>/`.
- Split once with `RANDOM_STATE` using the right splitter (`stratify=y`, `GroupShuffleSplit`/`GroupKFold`, or chronological/`TimeSeriesSplit`); fit only on train inside a `Pipeline`; select with CV, report on test once.
- Acceptance: Restart and Run All passes, second run fast. Headless `nbconvert --execute` via `--output-dir <tmpdir> --output <stem>.executed.ipynb`; replace atomically only if cell sources are unchanged.
- Results long (one row per run, every axis labelled), displayed wide; no duplicate runs; rank, secondary ranks and delta vs baseline.
- English everywhere; short cells with one main output.

## Hard constraints
- Never define cached functions in a notebook cell.
- Never key a cache by name alone when features or targets change underneath it.
- Never resplit or fit on test data.
- Never edit an `.ipynb` on disk while JupyterLab has it open without telling the user to reload.

Invoke the full skill when: creating or refactoring an ML notebook, moving notebook code into a package, adding caches, or setting up headless runs.

Full guide: invoke the jupyter-architect skill.

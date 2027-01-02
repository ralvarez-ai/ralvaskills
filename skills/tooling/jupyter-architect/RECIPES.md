# Jupyter Architect: recipes

Reference skeletons for [SKILL.md](SKILL.md). Names use a housing regression exercise; swap the domain.

## 1. Repo tree and pyproject

```text
<repo>/
├── analysis.ipynb          # the only notebook
├── src/housing/
│   ├── __init__.py
│   ├── config.py           # constants, paths, StrEnum axes, dataclasses
│   ├── data.py             # download guard, load, split
│   ├── features.py         # transformers, make_preprocess
│   ├── models.py           # make_model, search_specs
│   ├── cache.py            # memory, fit_cached, tune
│   ├── evaluation.py       # evaluate, summary_table
│   └── plots.py
├── tests/
├── data/                   # gitignored
├── results/                # gitignored: cache/, tuning/<variant>/
├── pyproject.toml
├── Taskfile.yml
└── mise.toml
```

```toml
[project]
name = "housing"
requires-python = ">=3.14"
dependencies = ["scikit-learn>=1.9", "pandas>=3.1", "joblib>=1.6", "matplotlib>=3.11"]

[dependency-groups]
dev = ["jupyterlab>=4.6", "nbconvert>=7.17", "ipykernel>=7.4", "pytest>=9.2"]

[build-system]
requires = ["uv_build>=0.13,<0.14"]
build-backend = "uv_build"
```

With a `[build-system]`, `uv sync` installs the project in editable mode, so `import housing` works in the kernel and edits apply with `%autoreload 2`.

## 2. Config, enums and dataclasses

```python
# src/housing/config.py
import os
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parents[2]
TARGET = "median_house_value"
RANDOM_STATE = 42
TEST_SIZE = 0.2
DATA_DIR = Path(os.environ.get("DATA_DIR", ROOT_DIR / "data"))
RESULTS_DIR = Path(os.environ.get("RESULTS_DIR", ROOT_DIR / "results"))


class FeatureSet(StrEnum):
    BASE = "base"
    LOG = "log"
    RATIOS = "ratios"
    LOG_RATIOS = "log + ratios"


class Hyperparams(StrEnum):
    CV_ALPHA = "alpha by CV"
    DEFAULT = "default"
    TUNED = "tuned"


@dataclass(frozen=True, slots=True)
class SearchSpec:
    name: str
    estimator: Any
    params: dict[str, Any]
    n_iter: int


@dataclass(frozen=True, slots=True)
class RunResult:
    model: str
    rmse: float
    mae: float
    r2: float
    fit_s: float
    features: FeatureSet = FeatureSet.BASE
    hyperparams: Hyperparams = Hyperparams.DEFAULT
    labels: dict[str, str] = field(default_factory=dict)  # extra axes: target, train
```

Factories take every input as an argument:

```python
# src/housing/models.py
from sklearn.base import clone
from sklearn.pipeline import Pipeline


def make_model(estimator, preprocessor) -> Pipeline:
    return Pipeline([("preprocess", clone(preprocessor)), ("model", clone(estimator))])
```

## 3. Cache helpers

```python
# src/housing/cache.py
import os
import tempfile
import time

import joblib
import pandas as pd
from joblib import Memory
from sklearn.base import clone
from sklearn.model_selection import RandomizedSearchCV

from housing.config import RANDOM_STATE, RESULTS_DIR

memory = Memory(RESULTS_DIR / "cache", verbose=0)


@memory.cache
def fit_cached(model, X, y, cache_version: str = "v1"):
    """Fit a clone and return (fitted model, seconds of the original fit).

    Bump cache_version (or clear results/cache) after editing custom
    transformers, helper functions, or library versions called inside fit().
    """
    fitted = clone(model)
    start = time.perf_counter()
    fitted.fit(X, y)
    return fitted, time.perf_counter() - start


def _atomic_dump(payload, path):
    fd, tmp_name = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    os.close(fd)
    try:
        joblib.dump(payload, tmp_name, compress=3)
        os.replace(tmp_name, path)
    except BaseException:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def tune(spec, pipeline, X, y, cv, results_dir):
    """Randomized search cached atomically by name under results_dir (one folder per variant)."""
    results_dir.mkdir(parents=True, exist_ok=True)
    path = results_dir / f"{spec.name}.joblib"
    if path.exists():
        return joblib.load(path)
    search = RandomizedSearchCV(
        pipeline, spec.params, n_iter=spec.n_iter, cv=cv, n_jobs=-1,
        scoring="neg_root_mean_squared_error", random_state=RANDOM_STATE,
    )
    start = time.perf_counter()
    search.fit(X, y)
    payload = {
        "estimator": search.best_estimator_,
        "cv_rmse": float(-search.best_score_),
        "search_s": round(time.perf_counter() - start, 3),
        "best_params": search.best_params_,
    }
    log = results_dir / "tuning_log.csv"
    pd.DataFrame([{
        "model": spec.name,
        "cv_rmse": payload["cv_rmse"],
        "search_s": payload["search_s"],
        "best_params": payload["best_params"],
    }]).to_csv(log, mode="a", header=not log.exists(), index=False)
    _atomic_dump(payload, path)
    return payload
```

Summary table from long results:

```python
# src/housing/evaluation.py
from dataclasses import asdict

import pandas as pd


def summary_table(results, baseline_rmse):
    if not results:
        return pd.DataFrame(
            columns=[
                "model", "features", "hyperparams", "rmse", "mae", "r2",
                "fit_s", "delta_pct", "rank_mae", "rank_r2",
            ]
        )
    df = pd.DataFrame([r.labels | asdict(r) for r in results]).drop(
        columns=["labels"], errors="ignore"
    )
    df = df.drop_duplicates(subset=[c for c in df.columns if c not in {"rmse", "mae", "r2", "fit_s"}])
    df["delta_pct"] = 100 * (df["rmse"] / baseline_rmse - 1)
    df["rank_mae"] = df["mae"].rank(method="min").astype(int)
    df["rank_r2"] = df["r2"].rank(method="min", ascending=False).astype(int)
    df = df.sort_values("rmse", ignore_index=True)
    df.index = pd.RangeIndex(1, len(df) + 1, name="rank")
    return df
```

## 4. Taskfile tasks

```yaml
tasks:
  jupyter:start:
    desc: Start JupyterLab on the repo root
    cmd: uv run jupyter lab --no-browser --port {{.PORT | default "8888"}}

  nb:run:
    desc: Execute the notebook headless into a temp dir, replace atomically only if sources are unchanged
    cmd: uv run python scripts/run_notebook.py {{.NB | default "analysis.ipynb"}}

  nb:cache:clear:
    desc: Delete fit caches (keeps tuned models unless ALL=1)
    vars:
      ALL: '{{.ALL | default "0"}}'
    cmd: rm -rf results/cache {{if eq .ALL "1"}}results/tuning{{end}}
```

## 5. Headless run and safe replace

```python
# scripts/run_notebook.py
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def sources(path: Path) -> list[str]:
    return ["".join(c["source"]) for c in json.loads(path.read_text(encoding="utf-8"))["cells"]]


def atomic_replace(src: Path, dst: Path) -> None:
    fd, tmp_name = tempfile.mkstemp(dir=dst.parent, prefix=f".{dst.stem}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as out_f, src.open("rb") as in_f:
            shutil.copyfileobj(in_f, out_f)
        os.replace(tmp_name, dst)
    except BaseException:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


nb = Path(sys.argv[1]).resolve()
tmpdir = Path(tempfile.mkdtemp(prefix="nb-run-"))
out_name = f"{nb.stem}.executed.ipynb"
out = tmpdir / out_name
before = sources(nb)
subprocess.run(
    # this interpreter's nbconvert, not whichever `jupyter` is first on PATH
    [
        sys.executable, "-m", "nbconvert", "--to", "notebook", "--execute", str(nb),
        "--output-dir", str(tmpdir), "--output", out_name,
        "--ExecutePreprocessor.timeout=-1",
    ],
    check=True,
)
if sources(nb) != before:
    sys.exit(f"{nb} changed during the run; executed copy left at {out}")
atomic_replace(out, nb)
shutil.rmtree(tmpdir)
print(f"{nb} updated with fresh outputs")
```

## 6. First notebook cells

```python
# setup cell
%load_ext autoreload
%autoreload 2

import pandas as pd

from housing import cache, config, data, evaluation, features, models

pd.set_option("display.float_format", "{:,.3f}".format)
```

```python
# section 2: split once, reuse everywhere
train_df, test_df = data.split(data.load(), random_state=config.RANDOM_STATE)
X_train, y_train = data.xy(train_df)
X_test, y_test = data.xy(test_df)
```

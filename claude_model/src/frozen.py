"""The frozen model: the Stage 3 final model (pipeline_config.FINAL_MODEL_SPEC), trained once
on the cleaned 2010-2022 training split and saved to models/.

    python src/frozen.py            # train and save (refuses to overwrite a different model)

The saved metadata records the training-file hash and library versions. `load()` refuses a
model whose training file no longer matches. Training is deterministic, so retraining
reproduces the same predictions; `check_reproducible()` verifies that.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn

from build_dataset import OUT_DIR
from context_features import build_context
from evaluation import score
from pipeline_config import FINAL_MODEL_SPEC, training_rows
from stage3_modeling import build, prepare

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "models"
MODEL_FILE = MODEL_DIR / "frozen_model.joblib"
META_FILE = MODEL_DIR / "frozen_model.json"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def train(ctx=None):
    ctx = build_context() if ctx is None else ctx
    tr = training_rows(prepare(pd.read_csv(OUT_DIR / "train.csv"), ctx))
    return build(FINAL_MODEL_SPEC).fit(tr), len(tr)


def save() -> dict:
    ctx = build_context()
    model, n = train(ctx)
    tune = prepare(pd.read_csv(OUT_DIR / "tune.csv"), ctx)
    meta = {"spec": FINAL_MODEL_SPEC, "train_file_sha256": _sha256(OUT_DIR / "train.csv"),
            "train_rows": n, "sklearn": sklearn.__version__, "numpy": np.__version__,
            "pandas": pd.__version__, "python": sys.version.split()[0],
            "tune_2023": score(tune, model.predict(tune))}
    if META_FILE.exists():
        old = json.loads(META_FILE.read_text(encoding="utf-8"))
        if old["spec"] != meta["spec"] or old["train_file_sha256"] != meta["train_file_sha256"]:
            raise SystemExit("A different frozen model already exists; refusing to overwrite.")
    MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump(model, MODEL_FILE)
    META_FILE.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return meta


def load():
    meta = json.loads(META_FILE.read_text(encoding="utf-8"))
    if meta["train_file_sha256"] != _sha256(OUT_DIR / "train.csv"):
        raise RuntimeError("train.csv changed since the model was frozen")
    return joblib.load(MODEL_FILE), meta


def predict(rows: pd.DataFrame, ctx) -> np.ndarray:
    model, _ = load()
    return model.predict(prepare(rows, ctx))


def check_reproducible(df: pd.DataFrame, ctx) -> bool:
    """Retrain from scratch and confirm identical predictions to the saved artifact."""
    d = prepare(df, ctx)
    fresh, _ = train(ctx)
    saved, _ = load()
    return bool(np.allclose(fresh.predict(d), saved.predict(d), atol=1e-10))


if __name__ == "__main__":
    print(json.dumps(save(), indent=2))

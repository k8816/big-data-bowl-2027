"""Shared helpers for getoff regression and pressure classification."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.metrics import confusion_matrix, mean_absolute_error, r2_score, roc_auc_score
from sklearn.model_selection import KFold, train_test_split

ID_COLS = ["game_id", "play_id", "player_id"]
TARGET_COLS = ["getoff", "pressure", "time_to_pressure"]
NUMERIC_FEATURES = [
    "down",
    "distance",
    "is_shotgun",
    "score_differential",
    "time_remaining_half",
    "time_remaining_game",
]
FEATURE_INPUT_COLS = NUMERIC_FEATURES + ["lined_up_position"]
FEATURE_COLS = NUMERIC_FEATURES + ["lined_up_EDGE"]


def _repo_root() -> Path:
    here = Path.cwd().resolve()
    for candidate in [here, *here.parents]:
        if (candidate / "Data").is_dir() or (candidate / "DerivedData").is_dir():
            return candidate
    return here


def default_examples_path() -> Path:
    return _repo_root() / "DerivedData" / "Getoff_Modeling" / "getoff_training_examples.csv"


def load_examples(csv_path: str | Path | None = None) -> pd.DataFrame:
    path = Path(csv_path) if csv_path is not None else default_examples_path()
    if not path.is_file():
        raise FileNotFoundError(f"Missing training examples: {path}")
    return pd.read_csv(path)


def null_counts(df: pd.DataFrame, target_col: str) -> dict:
    """Count rows with a null feature, a null target, or both.

    Feature nulls are checked on the raw columns used to build X.
    """
    missing = [c for c in FEATURE_INPUT_COLS + [target_col] if c not in df.columns]
    if missing:
        raise KeyError(f"Missing columns: {missing}")
    feature_null = df[FEATURE_INPUT_COLS].isna().any(axis=1)
    target_null = df[target_col].isna()
    return {
        "n_rows": int(len(df)),
        "any_null_feature": int(feature_null.sum()),
        "any_null_target": int(target_null.sum()),
        "both": int((feature_null & target_null).sum()),
        "drop": int((feature_null | target_null).sum()),
        "keep": int((~(feature_null | target_null)).sum()),
    }


def drop_null_rows(df: pd.DataFrame, target_col: str) -> tuple[pd.DataFrame, dict]:
    counts = null_counts(df, target_col)
    feature_null = df[FEATURE_INPUT_COLS].isna().any(axis=1)
    target_null = df[target_col].isna()
    clean = df.loc[~(feature_null | target_null)].copy()
    return clean, counts


def _zscore(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()
    for col in out.columns:
        values = pd.to_numeric(out[col], errors="coerce")
        mean = values.mean(skipna=True)
        std = values.std(skipna=True, ddof=0)
        if pd.isna(std) or std == 0:
            out[col] = values - mean
        else:
            out[col] = (values - mean) / std
    return out


def load_features_targets(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series, pd.Series]:
    """Return normalized features plus getoff and pressure targets.

    Drops identifiers and targets from X. Encodes only lined_up_EDGE.
    time_to_pressure is not used as a feature or as a modeled target.
    """
    missing = [c for c in FEATURE_INPUT_COLS + ["getoff", "pressure"] if c not in df.columns]
    if missing:
        raise KeyError(f"Missing columns: {missing}")

    features = pd.DataFrame(index=df.index)
    for col in NUMERIC_FEATURES:
        features[col] = pd.to_numeric(df[col], errors="coerce")
    lined = df["lined_up_position"].astype("string").str.strip().str.upper()
    features["lined_up_EDGE"] = lined.eq("EDGE").astype("float64")
    features = features.loc[:, FEATURE_COLS]
    features = _zscore(features)

    y_getoff = pd.to_numeric(df["getoff"], errors="coerce")
    pressure = df["pressure"]
    if pressure.dtype == bool:
        y_pressure = pressure.astype("int64")
    else:
        y_pressure = (
            pressure.astype("string").str.strip().str.upper().isin(["TRUE", "1", "1.0", "T", "YES", "Y"]).astype("int64")
        )
    return features, y_getoff, y_pressure


class GetoffModel:
    """HistGradientBoosting regressor for getoff."""

    def __init__(self, **kwargs):
        params = {"random_state": 0}
        params.update(kwargs)
        self.model = HistGradientBoostingRegressor(**params)

    def fit(self, X, y):
        self.model.fit(X, y)
        return self

    def predict(self, X):
        return self.model.predict(X)


class PressureModel:
    """HistGradientBoosting classifier for pressure."""

    def __init__(self, **kwargs):
        params = {"random_state": 0}
        params.update(kwargs)
        self.model = HistGradientBoostingClassifier(**params)

    def fit(self, X, y):
        self.model.fit(X, y)
        return self

    def predict(self, X):
        return self.model.predict(X)

    def predict_proba(self, X):
        return self.model.predict_proba(X)


def make_getoff_model(**kwargs) -> GetoffModel:
    return GetoffModel(**kwargs)


def make_pressure_model(**kwargs) -> PressureModel:
    return PressureModel(**kwargs)


def rmse(y_true, y_pred) -> float:
    err = np.asarray(y_true, dtype=float) - np.asarray(y_pred, dtype=float)
    return float(np.sqrt(np.mean(err ** 2)))


def regression_metrics(y_true, y_pred) -> dict:
    return {
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "rmse": rmse(y_true, y_pred),
        "r2": float(r2_score(y_true, y_pred)),
    }


def positive_class_proba(model, X) -> np.ndarray:
    """Return predicted probability of pressure (class 1)."""
    proba = np.asarray(model.predict_proba(X), dtype=float)
    classes = list(getattr(model.model, "classes_", [0, 1]))
    if 1 in classes:
        return proba[:, classes.index(1)]
    return proba[:, -1]


def pressure_probability_buckets(y_true, y_proba, step: float = 0.025, cap: float = 0.30) -> list[dict]:
    """Bucket held-out pressure probabilities.

    Intervals are [0, step), [step, 2*step), ... up to but not including cap,
    plus a final bucket for probabilities >= cap.
    """
    y = np.asarray(y_true).astype(int)
    p = np.asarray(y_proba, dtype=float)
    if len(y) != len(p):
        raise ValueError("y_true and y_proba must have the same length")

    rows = []
    edges = np.round(np.arange(0.0, cap, step), 10)
    for lo in edges:
        hi = float(np.round(lo + step, 10))
        mask = (p >= lo) & (p < hi)
        rows.append(_bucket_summary(f"[{lo:.3f}, {hi:.3f})", y[mask]))
    rows.append(_bucket_summary(f">= {cap:.2f}", y[p >= cap]))

    counted = sum(row["row_count"] for row in rows)
    if counted != len(y):
        raise ValueError(f"Bucket counts {counted} do not cover all {len(y)} test rows")
    return rows


def _bucket_summary(label: str, y_bucket: np.ndarray) -> dict:
    n = int(len(y_bucket))
    n_pressure = int(np.sum(y_bucket == 1)) if n else 0
    n_non = n - n_pressure
    pct = float(100.0 * n_pressure / n) if n else None
    return {
        "predicted_range": label,
        "non_pressures": n_non,
        "pressures": n_pressure,
        "actual_pressure_pct": pct,
        "row_count": n,
    }


def rmse_improvement_pct(model_rmse: float, baseline_rmse: float) -> float | None:
    """Percent RMSE reduction versus the baseline: (baseline - model) / baseline * 100."""
    if baseline_rmse == 0:
        return None
    return (baseline_rmse - model_rmse) / baseline_rmse * 100.0


def binary_log_loss(y_true, y_proba, eps: float = 1e-15) -> float:
    """Mean binary log loss: -mean(y*log(p) + (1-y)*log(1-p)), with p clipped to [eps, 1-eps]."""
    y = np.asarray(y_true, dtype=float)
    p = np.clip(np.asarray(y_proba, dtype=float), eps, 1.0 - eps)
    return float(-np.mean(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))


def classification_metrics(y_true, y_score, baseline_rate: float) -> dict:
    metrics = {
        "log_loss": binary_log_loss(y_true, y_score),
        "baseline_log_loss": binary_log_loss(y_true, np.full(len(y_true), baseline_rate, dtype=float)),
        "baseline_pressure_rate": float(baseline_rate),
    }
    if pd.Series(y_true).nunique() == 2:
        metrics["roc_auc"] = float(roc_auc_score(y_true, y_score))
    return metrics


def mean_baseline_rmse(y_train, y_eval) -> float:
    baseline = np.full(len(y_eval), float(pd.Series(y_train).mean()), dtype=float)
    return rmse(y_eval, baseline)


def train_evaluate(model, X: pd.DataFrame, y: pd.Series, task: str, random_state: int = 0) -> dict:
    """Hold out 10% for test. Run 5-fold CV on the remaining 90%.

    Call drop_null_rows before this helper. Remaining rows are assumed complete.
    """
    if task not in {"regression", "classification"}:
        raise ValueError("task must be 'regression' or 'classification'")
    if y.isna().any() or X.isna().any().any():
        raise ValueError("Drop null feature and target rows before train_evaluate.")

    X_use = X.reset_index(drop=True)
    y_use = y.reset_index(drop=True)

    X_train, X_test, y_train, y_test = train_test_split(
        X_use,
        y_use,
        test_size=0.10,
        random_state=random_state,
        stratify=y_use if task == "classification" and y_use.nunique() == 2 else None,
    )

    cv = KFold(n_splits=5, shuffle=True, random_state=random_state)
    fold_rows = []
    for fold, (train_idx, val_idx) in enumerate(cv.split(X_train), start=1):
        fold_model = model.__class__()
        y_fold_train = y_train.iloc[train_idx]
        y_fold_val = y_train.iloc[val_idx]
        fold_model.fit(X_train.iloc[train_idx], y_fold_train)
        pred = fold_model.predict(X_train.iloc[val_idx])
        if task == "regression":
            metrics = regression_metrics(y_fold_val, pred)
            baseline = mean_baseline_rmse(y_fold_train, y_fold_val)
            metrics["baseline_rmse"] = baseline
            metrics["rmse_improvement_pct"] = rmse_improvement_pct(metrics["rmse"], baseline)
        else:
            score = positive_class_proba(fold_model, X_train.iloc[val_idx])
            baseline_rate = float(pd.Series(y_fold_train).mean())
            metrics = classification_metrics(y_fold_val, score, baseline_rate)
        metrics["fold"] = fold
        fold_rows.append(metrics)

    metric_keys = [k for k in fold_rows[0] if k not in {"fold", "rmse_improvement_pct"}]
    validation_mean = {
        key: float(np.mean([row[key] for row in fold_rows if row.get(key) is not None]))
        for key in metric_keys
        if any(row.get(key) is not None for row in fold_rows)
    }
    if task == "regression":
        validation_mean["rmse_improvement_pct"] = rmse_improvement_pct(
            validation_mean["rmse"], validation_mean["baseline_rmse"]
        )

    fitted = model.__class__()
    fitted.fit(X_train, y_train)
    test_pred = fitted.predict(X_test)
    result = {
        "task": task,
        "n_rows": int(len(y_use)),
        "n_train": int(len(y_train)),
        "n_test": int(len(y_test)),
        "cv_folds": 5,
        "validation_folds": fold_rows,
        "validation": validation_mean,
        "model": fitted,
    }
    if task == "regression":
        test_metrics = regression_metrics(y_test, test_pred)
        baseline = mean_baseline_rmse(y_train, y_test)
        test_metrics["baseline_rmse"] = baseline
        test_metrics["rmse_improvement_pct"] = rmse_improvement_pct(test_metrics["rmse"], baseline)
        result["test"] = test_metrics
    else:
        score = positive_class_proba(fitted, X_test)
        result["test"] = classification_metrics(y_test, score, float(pd.Series(y_train).mean()))
        result["test_pressure_proba"] = None if score is None else [float(v) for v in score]
        result["test_probability_buckets"] = (
            None if score is None else pressure_probability_buckets(y_test, score)
        )
        result["test_confusion_matrix"] = confusion_matrix(y_test, test_pred, labels=[0, 1]).tolist()
    return result


def _rule() -> None:
    print("-" * 72)


def _display_frame(frame: pd.DataFrame) -> None:
    try:
        from IPython.display import display
    except ImportError:
        print(frame.to_string())
        return
    display(frame)


def probability_bucket_frame(result: dict) -> pd.DataFrame:
    rows = result.get("test_probability_buckets") or []
    return pd.DataFrame(
        [
            {
                "Predicted range": row["predicted_range"],
                "Non-pressures": row["non_pressures"],
                "Pressures": row["pressures"],
                "Actual pressure %": row["actual_pressure_pct"],
                "Rows": row["row_count"],
            }
            for row in rows
        ]
    )


def confusion_matrix_frame(result: dict) -> pd.DataFrame:
    matrix = result["test_confusion_matrix"]
    return pd.DataFrame(
        matrix,
        index=["Actual no pressure", "Actual pressure"],
        columns=["Predicted no pressure", "Predicted pressure"],
    )


def print_null_counts(counts: dict) -> None:
    print("rows:", counts["n_rows"])
    print("any null feature:", counts["any_null_feature"])
    print("any null target:", counts["any_null_target"])
    print("both:", counts["both"])
    print("rows dropped:", counts["drop"])
    print("rows kept:", counts["keep"])


def _fmt_pct(value) -> str:
    return "n/a" if value is None else f"{value:.2f}%"


def print_regression_results(result: dict) -> None:
    print("Validation folds")
    for row in result["validation_folds"]:
        print(
            f"  fold {row['fold']}: rmse={row['rmse']:.4f} "
            f"baseline_rmse={row['baseline_rmse']:.4f} "
            f"rmse_improvement={_fmt_pct(row['rmse_improvement_pct'])}"
        )
    _rule()
    val = result["validation"]
    test = result["test"]
    print(
        f"Validation mean: rmse={val['rmse']:.4f} "
        f"baseline_rmse={val['baseline_rmse']:.4f} "
        f"rmse_improvement={_fmt_pct(val['rmse_improvement_pct'])}"
    )
    print(
        f"Test: rmse={test['rmse']:.4f} "
        f"baseline_rmse={test['baseline_rmse']:.4f} "
        f"rmse_improvement={_fmt_pct(test['rmse_improvement_pct'])}"
    )
    _rule()


def _classification_line(label: str, metrics: dict) -> None:
    auc = metrics.get("roc_auc")
    auc_txt = f" roc_auc={auc:.4f}" if auc is not None else ""
    print(
        f"{label}: log_loss={metrics['log_loss']:.4f} "
        f"baseline_log_loss={metrics['baseline_log_loss']:.4f}{auc_txt}"
    )


def print_classification_results(result: dict) -> None:
    print("Validation folds")
    for row in result["validation_folds"]:
        _classification_line(f"  fold {row['fold']}", row)
    _rule()
    _classification_line("Validation mean", result["validation"])
    _classification_line("Test", result["test"])
    _rule()
    print("Test predicted pressure probability buckets")
    _display_frame(probability_bucket_frame(result))
    print("Test confusion matrix")
    _display_frame(confusion_matrix_frame(result))

"""
evaluate_models.py — k-fold cross-validation across the model zoo and residual
diagnostics for the chosen model. All scoring is in real Lakhs.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.model_selection import KFold, cross_validate
from sklearn.metrics import make_scorer, mean_absolute_error, mean_squared_error

from src import config
from src.train_models import get_model_zoo, build_full_pipeline


def _rmse(y_true, y_pred):
    return float(np.sqrt(mean_squared_error(y_true, y_pred)))


_SCORERS = {
    "RMSE": make_scorer(_rmse, greater_is_better=False),
    "MAE": make_scorer(mean_absolute_error, greater_is_better=False),
    "R2": "r2",
}


def cross_validate_models(X, y, models: dict | None = None) -> pd.DataFrame:
    """5-fold CV for every model. Returns a DataFrame of mean/std per metric,
    sorted by the primary metric."""
    models = models or get_model_zoo()
    kf = KFold(n_splits=config.CV_FOLDS, shuffle=True, random_state=config.RANDOM_STATE)
    rows = []
    for name, est in models.items():
        pipe = build_full_pipeline(est)
        cv = cross_validate(pipe, X, y, cv=kf, scoring=_SCORERS,
                            n_jobs=None, return_train_score=False)
        row = {"model": name}
        for metric in _SCORERS:
            vals = cv[f"test_{metric}"]
            if metric in ("RMSE", "MAE"):
                vals = -vals                     # undo greater_is_better negation
            row[f"{metric}_mean"] = float(np.mean(vals))
            row[f"{metric}_std"] = float(np.std(vals))
        rows.append(row)
        print(f"  [{name:<20}] CV RMSE={row['RMSE_mean']:7.2f}±{row['RMSE_std']:5.2f}  "
              f"MAE={row['MAE_mean']:6.2f}  R2={row['R2_mean']:.4f}", flush=True)
    ascending = config.PRIMARY_METRIC != "R2"
    return (pd.DataFrame(rows).set_index("model")
            .sort_values(f"{config.PRIMARY_METRIC}_mean", ascending=ascending))


def residual_diagnostics(fitted, X_test, y_test) -> dict:
    """Predictions + residuals on the held-out test set, plus residual quantiles
    used to build prediction intervals (conformal-style)."""
    y_test = np.asarray(y_test, dtype=float)
    y_pred = np.asarray(fitted.predict(X_test), dtype=float)
    resid = y_test - y_pred
    return {
        "y_true": y_test,
        "y_pred": y_pred,
        "residuals": resid,
        "resid_lower_q": float(np.quantile(resid, config.PI_LOWER_Q)),
        "resid_upper_q": float(np.quantile(resid, config.PI_UPPER_Q)),
        "resid_std": float(np.std(resid)),
    }

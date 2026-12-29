"""
train_models.py — the model zoo, the full (features -> model) pipeline builder,
regression metrics, and a holdout comparison routine.

Every model shares the SAME front half (FeatureEngineer -> preprocessor) and,
because price is heavily skewed, is wrapped in a TransformedTargetRegressor that
learns on log1p(price) and inverts to Lakhs at predict time. All metrics are
therefore computed in real Lakhs, never in log space.
"""
from __future__ import annotations
import time
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.compose import TransformedTargetRegressor
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import (RandomForestRegressor, GradientBoostingRegressor,
                              HistGradientBoostingRegressor)
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from src import config
from src.feature_engineering import build_feature_pipeline

try:
    from xgboost import XGBRegressor
    _HAS_XGB = True
except Exception:                                   # pragma: no cover
    _HAS_XGB = False


# --------------------------------------------------------------------------- zoo
def get_model_zoo() -> dict:
    """Name -> bare regressor. XGBoost is included only if installed."""
    rs = config.RANDOM_STATE
    zoo = {
        "LinearRegression": LinearRegression(),
        "Ridge": Ridge(alpha=10.0, random_state=rs),
        "Lasso": Lasso(alpha=0.01, random_state=rs, max_iter=10000),
        "DecisionTree": DecisionTreeRegressor(max_depth=12, min_samples_leaf=5, random_state=rs),
        "RandomForest": RandomForestRegressor(
            n_estimators=300, max_depth=None, min_samples_leaf=2,
            n_jobs=-1, random_state=rs),
        "GradientBoosting": GradientBoostingRegressor(random_state=rs),
        "HistGradientBoosting": HistGradientBoostingRegressor(
            max_iter=400, learning_rate=0.06, random_state=rs),
    }
    if _HAS_XGB:
        zoo["XGBoost"] = XGBRegressor(
            n_estimators=500, learning_rate=0.05, max_depth=5,
            subsample=0.9, colsample_bytree=0.9, random_state=rs,
            n_jobs=-1, tree_method="hist")
    return zoo


def build_full_pipeline(estimator) -> Pipeline | TransformedTargetRegressor:
    """FeatureEngineer -> preprocessor -> estimator, wrapped so training happens
    on log1p(price) and predictions come back in Lakhs."""
    pipe = Pipeline([
        ("features", build_feature_pipeline()),
        ("model", estimator),
    ])
    if config.LOG_TARGET:
        return TransformedTargetRegressor(
            regressor=pipe, func=np.log1p, inverse_func=np.expm1)
    return pipe


# --------------------------------------------------------------------------- metrics
def regression_metrics(y_true, y_pred) -> dict:
    """MAE / MSE / RMSE / R2 / MAPE — all in real Lakhs. (No 'accuracy': this is
    regression, not classification.)"""
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    mae = mean_absolute_error(y_true, y_pred)
    mse = mean_squared_error(y_true, y_pred)
    rmse = float(np.sqrt(mse))
    r2 = r2_score(y_true, y_pred)
    mape = float(np.mean(np.abs((y_true - y_pred) / y_true)) * 100.0)
    return {"MAE": float(mae), "MSE": float(mse), "RMSE": rmse,
            "R2": float(r2), "MAPE": mape}


# --------------------------------------------------------------------------- holdout
def evaluate_holdout(X_train, X_test, y_train, y_test, models: dict | None = None):
    """Fit every model on the train split, score on the held-out test split.
    Returns (comparison_df sorted by primary metric, fitted_pipelines dict)."""
    models = models or get_model_zoo()
    rows, fitted = [], {}
    for name, est in models.items():
        pipe = build_full_pipeline(est)
        t0 = time.time()
        pipe.fit(X_train, y_train)
        fit_s = time.time() - t0
        m = regression_metrics(y_test, pipe.predict(X_test))
        m["model"] = name
        m["fit_seconds"] = round(fit_s, 2)
        rows.append(m)
        fitted[name] = pipe
        print(f"  [{name:<20}] RMSE={m['RMSE']:7.2f}  MAE={m['MAE']:6.2f}  "
              f"R2={m['R2']:.4f}  MAPE={m['MAPE']:5.1f}%  ({fit_s:.1f}s)", flush=True)
    ascending = config.PRIMARY_METRIC != "R2"
    df = (pd.DataFrame(rows)
          .set_index("model")
          .sort_values(config.PRIMARY_METRIC, ascending=ascending))
    cols = ["MAE", "MSE", "RMSE", "R2", "MAPE", "fit_seconds"]
    return df[cols], fitted

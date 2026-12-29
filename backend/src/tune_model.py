"""
tune_model.py — hyperparameter tuning for the winning model via Grid/Randomized
search with 5-fold CV, scored on RMSE (real Lakhs).

Because the full pipeline wraps the estimator as
TransformedTargetRegressor(regressor=Pipeline([... , ('model', est)])), estimator
hyperparameters are addressed as 'regressor__model__<param>'.
"""
from __future__ import annotations
import numpy as np
from sklearn.model_selection import KFold, GridSearchCV, RandomizedSearchCV
from sklearn.metrics import make_scorer, mean_squared_error

from src import config
from src.train_models import get_model_zoo, build_full_pipeline


def _rmse(y_true, y_pred):
    return float(np.sqrt(mean_squared_error(y_true, y_pred)))


_RMSE_SCORER = make_scorer(_rmse, greater_is_better=False)

# Bare parameter grids (prefix added at runtime). Kept modest so tuning is quick.
# Grids are built to CONTAIN the library defaults so tuning can never do worse
# than the default configuration (the pipeline additionally guards against this).
PARAM_GRIDS = {
    "RandomForest": {
        "n_estimators": [200, 300, 500], "max_depth": [None, 20, 30],
        "min_samples_leaf": [1, 2, 4], "max_features": ["sqrt", 1.0],
    },
    "HistGradientBoosting": {
        "learning_rate": [0.03, 0.06, 0.1], "max_iter": [300, 400, 600],
        "max_leaf_nodes": [31, 63], "l2_regularization": [0.0, 1.0],
    },
    "GradientBoosting": {
        "n_estimators": [100, 300, 500], "max_depth": [2, 3, 4],
        "learning_rate": [0.03, 0.05, 0.1], "subsample": [0.8, 1.0],
    },
    "XGBoost": {
        "n_estimators": [400, 700], "max_depth": [4, 5, 6],
        "learning_rate": [0.03, 0.05], "subsample": [0.8, 1.0],
        "colsample_bytree": [0.8, 1.0],
    },
    "DecisionTree": {"max_depth": [8, 12, 16], "min_samples_leaf": [2, 5, 10]},
    "Ridge": {"alpha": [1.0, 10.0, 50.0]},
    "Lasso": {"alpha": [0.001, 0.01, 0.1]},
}

# Models with large grids use randomized search.
_RANDOMIZED = {"RandomForest", "HistGradientBoosting", "XGBoost", "GradientBoosting"}


def tune(best_name: str, X, y):
    """Tune `best_name`. Returns (fitted_best_pipeline, best_params, best_cv_rmse).
    If no grid is defined, the model is simply fitted with its defaults."""
    est = get_model_zoo()[best_name]
    pipe = build_full_pipeline(est)
    prefix = "regressor__model__" if config.LOG_TARGET else "model__"

    if best_name not in PARAM_GRIDS:
        pipe.fit(X, y)
        return pipe, {}, None

    grid = {prefix + k: v for k, v in PARAM_GRIDS[best_name].items()}
    kf = KFold(n_splits=config.CV_FOLDS, shuffle=True, random_state=config.RANDOM_STATE)

    if best_name in _RANDOMIZED:
        search = RandomizedSearchCV(
            pipe, grid, n_iter=15, scoring=_RMSE_SCORER, cv=kf,
            random_state=config.RANDOM_STATE, n_jobs=None, refit=True, verbose=0)
    else:
        search = GridSearchCV(
            pipe, grid, scoring=_RMSE_SCORER, cv=kf, n_jobs=None, refit=True, verbose=0)

    search.fit(X, y)
    best_params = {k.replace(prefix, ""): v for k, v in search.best_params_.items()}
    best_cv_rmse = float(-search.best_score_)
    print(f"  best CV RMSE={best_cv_rmse:.2f}  params={best_params}", flush=True)
    return search.best_estimator_, best_params, best_cv_rmse

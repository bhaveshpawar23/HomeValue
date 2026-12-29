"""
explainability.py — model interpretability.

Two complementary views, both computed from the ACTUAL fitted model:
  * native importances  — tree impurity importance / |coef|, at the encoded-feature level.
  * permutation importances — model-agnostic, computed over the RAW input columns
    the user actually provides (total_sqft, location, bath, ...). This is the
    honest "which inputs move the prediction" view and is used by the app.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance

from src import config


def unwrap(fitted):
    """Return (inner_pipeline, feature_pipeline, model, preprocessor) regardless
    of whether the estimator is wrapped in a TransformedTargetRegressor."""
    inner = fitted.regressor_ if hasattr(fitted, "regressor_") else fitted
    feat = inner.named_steps["features"]
    model = inner.named_steps["model"]
    prep = feat.named_steps["preprocess"]
    return inner, feat, model, prep


def native_importances(fitted) -> pd.DataFrame | None:
    """Impurity importance (trees) or |coefficient| (linear), at encoded-feature
    granularity. Returns None if the model exposes neither."""
    _, _, model, prep = unwrap(fitted)
    try:
        names = list(prep.get_feature_names_out())
    except Exception:
        names = config.MODEL_FEATURES
    if hasattr(model, "feature_importances_"):
        imp = np.asarray(model.feature_importances_, dtype=float)
    elif hasattr(model, "coef_"):
        imp = np.abs(np.ravel(model.coef_)).astype(float)
    else:
        return None
    n = min(len(names), len(imp))
    return (pd.DataFrame({"feature": names[:n], "importance": imp[:n]})
            .sort_values("importance", ascending=False).reset_index(drop=True))


def permutation_importances(fitted, X, y, n_repeats: int = 8) -> pd.DataFrame:
    """Model-agnostic importance of each RAW input column (drop in R2 when the
    column is shuffled). This is the view surfaced to users."""
    r = permutation_importance(
        fitted, X, y, scoring="r2", n_repeats=n_repeats,
        random_state=config.RANDOM_STATE, n_jobs=None)
    return (pd.DataFrame({
                "feature": list(X.columns),
                "importance_mean": r.importances_mean,
                "importance_std": r.importances_std})
            .sort_values("importance_mean", ascending=False).reset_index(drop=True))


# Human-friendly labels for raw input columns (used in the app).
FEATURE_LABELS = {
    "total_sqft": "Total area (sq.ft)",
    "location": "Location",
    "bath": "Bathrooms",
    "bhk": "Bedrooms (BHK)",
    "balcony": "Balconies",
    "area_type": "Area type",
    "availability": "Availability",
}


def top_factors(perm_df: pd.DataFrame, k: int = 5) -> list[dict]:
    """Top-k raw inputs by permutation importance, as tidy dicts for the UI."""
    out = []
    for _, row in perm_df.head(k).iterrows():
        out.append({
            "feature": row["feature"],
            "label": FEATURE_LABELS.get(row["feature"], row["feature"]),
            "importance": float(row["importance_mean"]),
        })
    return out

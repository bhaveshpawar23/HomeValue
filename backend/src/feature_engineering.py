"""
feature_engineering.py — parsing helpers, the FeatureEngineer transformer, and
the preprocessing ColumnTransformer.

`FeatureEngineer` is defined at module level (not a closure/lambda) so the fitted
pipeline pickles cleanly and can be reloaded by the Streamlit app. It is
deliberately robust to two callers:
  * the training pipeline  (rows already cleaned; `bhk` numeric present)
  * the live app form      (raw-ish user input; may pass `size` text instead)
"""
from __future__ import annotations
import re
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder, TargetEncoder

from src import config


# --------------------------------------------------------------------------- parsing
_UNIT_PATTERN = re.compile(
    r"([\d.]+)\s*(Sq\.\s*Meter|Sq\.\s*Yards|Perch|Acres|Cents|Guntha|Grounds)",
    re.IGNORECASE,
)


def parse_sqft(x) -> float:
    """Convert a raw total_sqft value to a float number of square feet.

    Handles: plain numbers, ranges ("2100 - 2850" -> midpoint), and unit-suffixed
    values ("34.46Sq. Meter", "1Grounds"). Returns np.nan if unparseable.
    """
    if pd.isna(x):
        return np.nan
    s = str(x).strip()
    # range -> midpoint
    if "-" in s:
        parts = s.split("-")
        if len(parts) == 2:
            try:
                return (float(parts[0]) + float(parts[1])) / 2.0
            except ValueError:
                pass
    # plain number
    try:
        return float(s)
    except ValueError:
        pass
    # unit-suffixed
    m = _UNIT_PATTERN.match(s)
    if m:
        val = float(m.group(1))
        unit = re.sub(r"\s+", " ", m.group(2).lower()).strip()
        factor = config.SQFT_UNIT_FACTORS.get(unit)
        if factor is None:
            factor = config.SQFT_UNIT_FACTORS.get(unit.replace(" ", ""))
        if factor:
            return val * factor
    return np.nan


def parse_bhk(x) -> float:
    """Extract the leading integer from a size string like '2 BHK' / '4 Bedroom'."""
    if pd.isna(x):
        return np.nan
    m = re.search(r"(\d+)", str(x))
    return float(m.group(1)) if m else np.nan


def _clean_area_type(s: pd.Series) -> pd.Series:
    out = s.astype(str).str.replace(r"\s+", " ", regex=True).str.strip()
    return out.replace({"nan": np.nan})


# --------------------------------------------------------------------------- transformer
class FeatureEngineer(BaseEstimator, TransformerMixin):
    """Stateless row-wise feature construction.

    Input : DataFrame with any of [area_type, availability, location, size,
            total_sqft, bath, balcony, bhk].
    Output: DataFrame with exactly config.MODEL_FEATURES columns.
    """

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        df = pd.DataFrame(X).copy()

        # --- total_sqft -> numeric sqft ---
        if "total_sqft" in df.columns:
            df["total_sqft"] = df["total_sqft"].apply(parse_sqft)
        else:
            df["total_sqft"] = np.nan

        # --- bhk (prefer existing numeric; else parse from size text) ---
        if "bhk" in df.columns:
            df["bhk"] = pd.to_numeric(df["bhk"], errors="coerce")
        else:
            df["bhk"] = np.nan
        if "size" in df.columns:
            need = df["bhk"].isna()
            if need.any():
                df.loc[need, "bhk"] = df.loc[need, "size"].apply(parse_bhk)

        # --- bath / balcony numeric ---
        for c in ("bath", "balcony"):
            df[c] = pd.to_numeric(df[c], errors="coerce") if c in df.columns else np.nan

        # --- area_type (cleaned) ---
        df["area_type"] = (_clean_area_type(df["area_type"])
                           if "area_type" in df.columns else np.nan)
        df["area_type"] = df["area_type"].fillna("Super built-up Area")

        # --- location (stripped) ---
        if "location" in df.columns:
            df["location"] = df["location"].astype(str).str.strip().replace({"nan": np.nan})
        else:
            df["location"] = np.nan
        df["location"] = df["location"].fillna("other")

        # --- availability -> is_ready flag ---
        if "availability" in df.columns:
            df["is_ready"] = (df["availability"].astype(str)
                              .str.contains("Ready To Move", case=False, na=False)
                              .astype(float))
        else:
            df["is_ready"] = 1.0

        # --- engineered numeric (guard against divide-by-zero / inf) ---
        bhk_safe = df["bhk"].replace(0, np.nan)
        df["sqft_per_bhk"] = df["total_sqft"] / bhk_safe
        df["bath_per_bhk"] = df["bath"] / bhk_safe
        df["bath_minus_bhk"] = df["bath"] - df["bhk"]
        df["total_rooms"] = df["bhk"] + df["bath"]
        df["log_sqft"] = np.log1p(df["total_sqft"])

        df = df.replace([np.inf, -np.inf], np.nan)
        # Return exactly the model feature columns, in canonical order.
        for col in config.MODEL_FEATURES:
            if col not in df.columns:
                df[col] = np.nan
        return df[config.MODEL_FEATURES]

    def get_feature_names_out(self, input_features=None):
        return np.asarray(config.MODEL_FEATURES, dtype=object)


# --------------------------------------------------------------------------- preprocessor
def build_preprocessor() -> ColumnTransformer:
    """ColumnTransformer over the engineered columns:
       numeric  -> median impute + standard scale
       lowcard  -> most-frequent impute + one-hot (ignore unknown)
       highcard -> target (mean) encoding with internal CV (leakage-safe)
    """
    numeric_pipe = Pipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("scale", StandardScaler()),
    ])
    lowcard_pipe = Pipeline([
        ("impute", SimpleImputer(strategy="most_frequent")),
        ("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])
    highcard_pipe = Pipeline([
        ("impute", SimpleImputer(strategy="most_frequent")),
        ("target", TargetEncoder(random_state=config.RANDOM_STATE)),
    ])
    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipe, config.NUMERIC_FEATURES),
            ("low", lowcard_pipe, config.LOWCARD_CATEGORICAL),
            ("high", highcard_pipe, config.HIGHCARD_CATEGORICAL),
        ],
        remainder="drop",
        verbose_feature_names_out=False,
    )


def build_feature_pipeline() -> Pipeline:
    """FeatureEngineer -> preprocessor (the shared front half of every model)."""
    return Pipeline([
        ("engineer", FeatureEngineer()),
        ("preprocess", build_preprocessor()),
    ])

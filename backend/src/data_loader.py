"""
data_loader.py — locate, load, and describe the raw dataset.

The dataset ships as Indian_House_Data.csv (Bengaluru house prices). This module
locates it robustly, copies it into the project's data/ folder, and derives the
Streamlit input-form options from the ACTUAL data (never hard-coded).
"""
from __future__ import annotations
import os
import pandas as pd

from src import config


_SEARCH_PATHS = [
    config.CSV_PATH,
    os.path.join(config.ROOT, config.CSV_NAME),
    os.path.join(config.ROOT, "..", config.CSV_NAME),
    os.path.join(os.path.expanduser("~"), "Downloads", config.CSV_NAME),
    os.path.join(os.path.expanduser("~"), "Downloads", "Bengaluru_House_Data.csv"),
]


def find_csv() -> str:
    for p in _SEARCH_PATHS:
        if p and os.path.exists(p):
            return os.path.abspath(p)
    raise FileNotFoundError(
        f"Could not locate {config.CSV_NAME}. Looked in: {_SEARCH_PATHS}")


def load_raw(copy_into_project: bool = True) -> pd.DataFrame:
    """Load the raw dataset; optionally copy it into the project's data/ dir."""
    path = find_csv()
    df = pd.read_csv(path)
    if copy_into_project and os.path.abspath(path) != os.path.abspath(config.CSV_PATH):
        config.ensure_dirs()
        df.to_csv(config.CSV_PATH, index=False)
    return df


def get_ui_options(clean_df: pd.DataFrame) -> dict:
    """Build dropdown options + numeric ranges for the Streamlit input form,
    derived from the CLEANED modelling DataFrame (numeric total_sqft/bhk, etc.).

    Returns a JSON-serialisable dict:
        {
          "categorical": {"area_type": [...], "location": [...]},
          "numeric":     {"total_sqft": {min,max,median,mean}, ...},
        }
    """
    opts: dict = {"categorical": {}, "numeric": {}}

    for col in config.LOWCARD_CATEGORICAL + config.HIGHCARD_CATEGORICAL:
        if col in clean_df.columns:
            vals = sorted(clean_df[col].dropna().astype(str).unique().tolist())
            opts["categorical"][col] = vals

    for col in config.BASE_NUMERIC:
        if col in clean_df.columns:
            s = pd.to_numeric(clean_df[col], errors="coerce").dropna()
            if len(s):
                opts["numeric"][col] = {
                    "min": float(s.min()), "max": float(s.max()),
                    "median": float(s.median()), "mean": float(s.mean()),
                    "p05": float(s.quantile(0.05)), "p95": float(s.quantile(0.95)),
                }
    return opts

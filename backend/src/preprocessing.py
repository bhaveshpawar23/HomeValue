"""
preprocessing.py — dataset cleaning that must happen at the DataFrame level
(row removal, deduplication, outlier filtering) before the sklearn pipeline.

Everything here is documented and counted so the cleaning is auditable (see the
returned report and outputs/data_summary.json). Row removal cannot live inside a
sklearn Pipeline because pipelines cannot drop rows at predict time.
"""
from __future__ import annotations
import numpy as np
import pandas as pd

from src import config
from src import data_loader
from src.feature_engineering import parse_sqft, parse_bhk, _clean_area_type


def _remove_pps_outliers(d: pd.DataFrame) -> pd.DataFrame:
    """Per-location price_per_sqft outlier removal: keep rows within +/-1 std of
    the location mean. This is the standard cleaning step for this dataset and
    removes data-entry errors. NOTE: it uses the target (via price_per_sqft) and
    is applied before the train/test split — documented as a cleaning decision
    that may make test metrics slightly optimistic (see README limitations)."""
    kept = []
    for _, sub in d.groupby("location", sort=False):
        m = sub["price_per_sqft"].mean()
        s = sub["price_per_sqft"].std()
        if len(sub) < 2 or pd.isna(s) or s == 0:
            kept.append(sub)
        else:
            lo, hi = m - config.PPS_STD_CLIP * s, m + config.PPS_STD_CLIP * s
            kept.append(sub[(sub["price_per_sqft"] >= lo) & (sub["price_per_sqft"] <= hi)])
    return pd.concat(kept).reset_index(drop=True)


def clean_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Return (cleaned_df, report). cleaned_df has numeric total_sqft/bath/
    balcony/bhk, a cleaned area_type/location, availability, price, and a
    display-only price_per_sqft column (never used as a model feature)."""
    report: dict = {"raw_rows": int(len(df))}
    d = df.copy()

    # strip whitespace on text columns
    for c in d.select_dtypes(include="object").columns:
        d[c] = d[c].astype(str).str.strip().replace({"nan": np.nan, "": np.nan})

    # drop exact duplicate rows
    before = len(d)
    d = d.drop_duplicates().reset_index(drop=True)
    report["dropped_duplicates"] = int(before - len(d))

    # parse / coerce
    d["area_type"] = _clean_area_type(d["area_type"]) if "area_type" in d else np.nan
    d["total_sqft"] = d["total_sqft"].apply(parse_sqft)
    d["bhk"] = d["size"].apply(parse_bhk) if "size" in d else np.nan
    d["bath"] = pd.to_numeric(d.get("bath"), errors="coerce")
    d["balcony"] = pd.to_numeric(d.get("balcony"), errors="coerce")
    d[config.TARGET] = pd.to_numeric(d[config.TARGET], errors="coerce")

    # essential fields must be present
    before = len(d)
    d = d.dropna(subset=[config.TARGET, "total_sqft", "bhk"]).reset_index(drop=True)
    report["dropped_missing_essential"] = int(before - len(d))

    # positive sanity
    before = len(d)
    d = d[(d["total_sqft"] > 0) & (d["bhk"] > 0) & (d[config.TARGET] > 0)].reset_index(drop=True)
    report["dropped_nonpositive"] = int(before - len(d))

    # implausibly small rooms (sqft per bedroom < 300)
    before = len(d)
    d = d[(d["total_sqft"] / d["bhk"]) >= config.MIN_SQFT_PER_BHK].reset_index(drop=True)
    report["dropped_tiny_rooms"] = int(before - len(d))

    # implausible bathroom count (> bhk + 2), only where bath is known
    before = len(d)
    bad_bath = d["bath"].notna() & (d["bath"] > d["bhk"] + config.MAX_BATH_OVER_BHK)
    d = d[~bad_bath].reset_index(drop=True)
    report["dropped_excess_bath"] = int(before - len(d))

    # display-only price_per_sqft (rupees per sqft); used for cleaning + UI, NOT a feature
    d["price_per_sqft"] = d[config.TARGET] * 1e5 / d["total_sqft"]

    # per-location price_per_sqft outlier removal
    before = len(d)
    d = _remove_pps_outliers(d)
    report["dropped_pps_outliers"] = int(before - len(d))

    report["clean_rows"] = int(len(d))
    return d, report


def prepare_modeling_data(copy_into_project: bool = True):
    """Load raw -> clean -> return (X, y, clean_df, report).

    X contains only the raw-ish source columns the FeatureEngineer consumes; the
    leakage column price_per_sqft is intentionally excluded from X.
    """
    raw = data_loader.load_raw(copy_into_project=copy_into_project)
    clean_df, report = clean_dataframe(raw)

    if config.MODELING_SAMPLE_SIZE and len(clean_df) > config.MODELING_SAMPLE_SIZE:
        clean_df = clean_df.sample(config.MODELING_SAMPLE_SIZE,
                                   random_state=config.RANDOM_STATE).reset_index(drop=True)
        report["sampled_to"] = int(len(clean_df))

    feature_source_cols = ["area_type", "availability", "location",
                           "total_sqft", "bath", "balcony", "bhk"]
    feature_source_cols = [c for c in feature_source_cols if c in clean_df.columns]

    X = clean_df[feature_source_cols].copy()
    y = clean_df[config.TARGET].copy()
    return X, y, clean_df, report

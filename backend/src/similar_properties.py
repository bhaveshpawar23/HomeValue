"""
similar_properties.py — retrieve comparable real listings from the cleaned
dataset for a given query (location / size / BHK), so a prediction can be sanity
-checked against actual nearby sales.
"""
from __future__ import annotations
import numpy as np
import pandas as pd

DISPLAY_COLS = ["location", "area_type", "total_sqft", "bhk", "bath",
                "balcony", "price", "price_per_sqft"]


def find_similar(clean_df: pd.DataFrame, input_dict: dict, k: int = 5) -> pd.DataFrame:
    """Return up to k comparable rows, nearest first.

    Strategy: prefer the same location; widen to the same BHK, then to all rows if
    needed. Rank by a scale-normalised distance over (total_sqft, bhk, bath)."""
    df = clean_df.copy()
    loc = (input_dict.get("location") or "").strip()
    bhk = input_dict.get("bhk")

    pool = df[df["location"].astype(str).str.strip().str.lower() == loc.lower()]
    if len(pool) < k and bhk is not None:
        extra = df[df["bhk"] == bhk]
        pool = pd.concat([pool, extra]).drop_duplicates()
    if len(pool) < k:
        pool = df
    pool = pool.copy()

    # scale-normalised distance over available numeric fields
    dist = np.zeros(len(pool), dtype=float)
    for col, weight in [("total_sqft", 1.0), ("bhk", 1.0), ("bath", 0.5)]:
        if col in pool and input_dict.get(col) is not None:
            s = pool[col].astype(float)
            spread = s.std() or 1.0
            dist += weight * (np.abs(s - float(input_dict[col])) / spread).fillna(1.0)
    pool = pool.assign(_dist=dist).sort_values("_dist")

    cols = [c for c in DISPLAY_COLS if c in pool.columns]
    return pool[cols].head(k).reset_index(drop=True)

"""
eda.py — exploratory data analysis artefacts (saved to outputs/eda/) plus the
data summary and data dictionary consumed by the Streamlit app.

Uses a non-interactive matplotlib backend so it runs head-less inside the runner.
Every figure is wrapped so one failure never aborts the pipeline.
"""
from __future__ import annotations
import os
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src import config

plt.rcParams.update({"figure.autolayout": True, "axes.grid": True,
                     "grid.alpha": 0.3, "figure.dpi": 110})

COLUMN_DESCRIPTIONS = {
    "area_type": "Type of area measurement (Super built-up / Built-up / Plot / Carpet)",
    "availability": "Ready-to-move or a possession date",
    "location": "Locality within Bengaluru (high cardinality)",
    "size": "Configuration text e.g. '2 BHK' / '4 Bedroom' -> parsed to `bhk`",
    "society": "Housing society name (41% missing) -> dropped",
    "total_sqft": "Total area; raw values include ranges & non-sqft units -> parsed to sq.ft",
    "bath": "Number of bathrooms",
    "balcony": "Number of balconies",
    "price": "TARGET: price in Indian Lakhs (1 Lakh = 100,000 INR)",
    "bhk": "Bedrooms (engineered from `size`)",
    "price_per_sqft": "price/area (display & cleaning only) -> EXCLUDED from features (leakage)",
}


def _save(fig, name: str):
    path = os.path.join(config.EDA_DIR, name)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"  saved {os.path.relpath(path, config.ROOT)}", flush=True)


def _try(fn):
    try:
        fn()
    except Exception as e:                                    # pragma: no cover
        print(f"  [eda] skipped a figure: {e}", flush=True)


def generate_eda(raw_df: pd.DataFrame, clean_df: pd.DataFrame, report: dict) -> dict:
    config.ensure_dirs()
    C = "#2563eb"

    # 1. price distribution (raw + log)
    def f1():
        fig, ax = plt.subplots(1, 2, figsize=(11, 4))
        ax[0].hist(clean_df[config.TARGET], bins=60, color=C, alpha=0.85)
        ax[0].set(title="Price (Lakhs)", xlabel="Lakhs", ylabel="count")
        ax[1].hist(np.log1p(clean_df[config.TARGET]), bins=60, color="#16a34a", alpha=0.85)
        ax[1].set(title="log1p(Price) — modelling target", xlabel="log1p(Lakhs)")
        _save(fig, "01_price_distribution.png")
    _try(f1)

    # 2. correlation heatmap
    def f2():
        num = clean_df[["total_sqft", "bath", "balcony", "bhk", config.TARGET]].corr()
        fig, ax = plt.subplots(figsize=(6, 5))
        im = ax.imshow(num, cmap="coolwarm", vmin=-1, vmax=1)
        ax.set_xticks(range(len(num))); ax.set_xticklabels(num.columns, rotation=45, ha="right")
        ax.set_yticks(range(len(num))); ax.set_yticklabels(num.columns)
        for i in range(len(num)):
            for j in range(len(num)):
                ax.text(j, i, f"{num.iloc[i, j]:.2f}", ha="center", va="center", fontsize=8)
        ax.set_title("Numeric correlations")
        fig.colorbar(im, fraction=0.046, pad=0.04)
        _save(fig, "02_correlation_heatmap.png")
    _try(f2)

    # 3. price vs sqft
    def f3():
        fig, ax = plt.subplots(figsize=(7, 5))
        ax.scatter(clean_df["total_sqft"], clean_df[config.TARGET], s=6, alpha=0.3, color=C)
        ax.set(title="Price vs Total sq.ft", xlabel="total_sqft", ylabel="price (Lakhs)")
        ax.set_xlim(0, clean_df["total_sqft"].quantile(0.99))
        ax.set_ylim(0, clean_df[config.TARGET].quantile(0.99))
        _save(fig, "03_price_vs_sqft.png")
    _try(f3)

    # 4. price by area_type
    def f4():
        cats = clean_df["area_type"].dropna().unique()
        data = [clean_df.loc[clean_df["area_type"] == c, config.TARGET].values for c in cats]
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.boxplot(data, labels=cats, showfliers=False)
        ax.set(title="Price by area type", ylabel="price (Lakhs)")
        ax.tick_params(axis="x", rotation=20)
        _save(fig, "04_price_by_area_type.png")
    _try(f4)

    # 5. top locations
    def f5():
        top = clean_df["location"].value_counts().head(15)[::-1]
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.barh(top.index, top.values, color=C)
        ax.set(title="Top 15 locations by listing count", xlabel="count")
        _save(fig, "05_top_locations.png")
    _try(f5)

    # 6. missing values (raw)
    def f6():
        miss = (raw_df.isna().mean() * 100).sort_values(ascending=True)
        miss = miss[miss > 0]
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.barh(miss.index, miss.values, color="#dc2626")
        ax.set(title="Missing values (raw dataset)", xlabel="% missing")
        _save(fig, "06_missing_values.png")
    _try(f6)

    # 7. bhk distribution
    def f7():
        vc = clean_df["bhk"].value_counts().sort_index()
        vc = vc[vc.index <= 8]
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.bar(vc.index.astype(int).astype(str), vc.values, color=C)
        ax.set(title="Bedrooms (BHK) distribution", xlabel="BHK", ylabel="count")
        _save(fig, "07_bhk_distribution.png")
    _try(f7)

    # ---------- data summary + dictionary ----------
    summary = {
        "raw_shape": list(raw_df.shape),
        "clean_shape": list(clean_df.shape),
        "target": config.TARGET,
        "target_units": "Lakhs (INR)",
        "log_target": config.LOG_TARGET,
        "cleaning_report": report,
        "missing_raw_pct": {c: round(float(raw_df[c].isna().mean() * 100), 2)
                            for c in raw_df.columns},
        "target_stats": {
            "min": float(clean_df[config.TARGET].min()),
            "median": float(clean_df[config.TARGET].median()),
            "mean": float(clean_df[config.TARGET].mean()),
            "max": float(clean_df[config.TARGET].max()),
            "skew_raw": float(raw_df[config.TARGET].skew()),
            "skew_log1p": float(np.log1p(clean_df[config.TARGET]).skew()),
        },
        "numeric_describe": json.loads(
            clean_df[["total_sqft", "bath", "balcony", "bhk", config.TARGET]]
            .describe().to_json()),
        "n_locations": int(clean_df["location"].nunique()),
    }
    with open(config.DATA_SUMMARY_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"  saved {os.path.relpath(config.DATA_SUMMARY_JSON, config.ROOT)}", flush=True)

    # data dictionary
    rows = []
    feature_cols = set(config.MODEL_FEATURES)
    for col in list(raw_df.columns) + ["bhk", "price_per_sqft"]:
        if col == config.TARGET:
            role = "target"
        elif col in config.DROP_COLS_DOC or col == "price_per_sqft":
            role = "dropped/leakage" if col in ("price_per_sqft",) else "dropped"
        elif col in feature_cols or col in ("total_sqft", "bath", "balcony", "bhk",
                                            "area_type", "location", "availability"):
            role = "feature-source"
        else:
            role = "other"
        dtype = str(raw_df[col].dtype) if col in raw_df.columns else "float64(engineered)"
        rows.append({"column": col, "dtype": dtype, "role": role,
                     "description": COLUMN_DESCRIPTIONS.get(col, "")})
    pd.DataFrame(rows).to_csv(config.DATA_DICTIONARY_CSV, index=False)
    print(f"  saved {os.path.relpath(config.DATA_DICTIONARY_CSV, config.ROOT)}", flush=True)

    return summary

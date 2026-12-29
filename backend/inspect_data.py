"""
inspect_data.py — standalone dataset inspection for Indian_House_Data.csv.

Prints schema, missingness, duplicates, cardinality, target skew, and the effect
of cleaning, then writes outputs/inspection_report.txt. Safe to run any time:
    python _runner.py inspect_data.py 8770
"""
from __future__ import annotations
import os
import sys
import warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from src import config, data_loader, preprocessing

LINES: list[str] = []


def log(*p):
    msg = " ".join(str(x) for x in p)
    print(msg, flush=True)
    LINES.append(msg)


def hr(title=""):
    log("\n" + "=" * 74)
    if title:
        log(title)
        log("=" * 74)


def main():
    config.ensure_dirs()
    raw = data_loader.load_raw(copy_into_project=True)

    hr("SHAPE & COLUMNS")
    log("shape:", raw.shape)
    for c in raw.columns:
        log(f"  {c:<14} {str(raw[c].dtype):<8} nunique={raw[c].nunique():>5}")

    hr("MISSING VALUES")
    for c in raw.columns:
        n = int(raw[c].isna().sum())
        log(f"  {c:<14} {n:>6} ({100 * n / len(raw):5.2f}%)")

    hr("DUPLICATES")
    log("full duplicate rows:", int(raw.duplicated().sum()))

    hr("TARGET: price (Lakhs)")
    p = raw[config.TARGET].dropna()
    log(f"min={p.min()}  median={p.median()}  mean={p.mean():.2f}  max={p.max()}")
    log(f"skew raw={p.skew():.3f}  skew log1p={np.log1p(p).skew():.3f}")

    hr("CATEGORICAL SNAPSHOT")
    for c in ["area_type", "availability", "size"]:
        log(f"\n-- {c} (nunique={raw[c].nunique()}) --")
        log(raw[c].value_counts(dropna=False).head(8).to_string())
    log(f"\nlocation nunique = {raw['location'].nunique()} (high cardinality)")

    hr("EFFECT OF CLEANING")
    clean_df, report = preprocessing.clean_dataframe(raw)
    for k, v in report.items():
        log(f"  {k:<26} {v}")
    log(f"\ncorrelation with price (cleaned):")
    log(clean_df[["total_sqft", "bath", "balcony", "bhk", config.TARGET]]
        .corr()[config.TARGET].sort_values(key=abs, ascending=False).to_string())

    out = os.path.join(config.OUTPUTS_DIR, "inspection_report.txt")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(LINES))
    log(f"\nSaved {out}")
    log("DONE.")


if __name__ == "__main__":
    main()

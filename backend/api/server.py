from __future__ import annotations
import json
import math
import os
import sys
from functools import lru_cache
from typing import Any, Optional

# --- make the project root importable so `src` / `utils` resolve -------------
# File is at backend/api/server.py
_BACKEND_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_ROOT = os.path.dirname(_BACKEND_ROOT)
# Add backend/ so `from src import ...` and `from utils import ...` work.
if _BACKEND_ROOT not in sys.path:
    sys.path.insert(0, _BACKEND_ROOT)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src import config, investment_analyzer as ia, similar_properties as sp
# Importing FeatureEngineer registers the class so joblib can unpickle the model.
from src.feature_engineering import FeatureEngineer  # noqa: F401
from utils.formatting import (format_inr, format_int, format_lakhs, format_pct,
                              lakhs_to_rupees)

# ----------------------------------------------------------------------------- app
app = FastAPI(title="SmartHouse AI API", version="1.0.0",
              description="REST API over the trained Bengaluru house-price model.")

# CORS: prefer ALLOWED_ORIGINS from the environment so Render can safely
# allow the deployed Vercel frontend as well as local development.
#
# Production:
#   ALLOWED_ORIGINS=https://smart-house-ai-property-intelligenc.vercel.app
#
# Local development:
#   ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
PRODUCTION_FRONTEND_ORIGIN = "https://smart-house-ai-property-intelligenc.vercel.app"

def _get_origins() -> list[str]:
    raw = os.environ.get("ALLOWED_ORIGINS", "").strip()

    configured = [
        origin.strip().rstrip("/")
        for origin in raw.split(",")
        if origin.strip()
    ]

    defaults = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
        PRODUCTION_FRONTEND_ORIGIN,
    ]

    origins: list[str] = []
    for origin in configured + defaults:
        if origin and origin not in origins:
            origins.append(origin)

    return origins


ALLOWED_CORS_ORIGINS = _get_origins()

# Render startup logs will show the resolved origins so production CORS
# configuration can be verified quickly.
print(f"[CORS] allowed origins: {ALLOWED_CORS_ORIGINS}", flush=True)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)
# ----------------------------------------------------------------------------- CORS preflight diagnostic
# CORSMiddleware normally handles OPTIONS automatically. This lightweight route
# makes API preflight handling explicit for production troubleshooting.
@app.options("/api/{path:path}")
async def api_preflight(path: str):
    return {"status": "ok", "cors": True, "path": f"/api/{path}"}


# ----------------------------------------------------------------------------- json-safe
def _safe(obj: Any) -> Any:
    """Recursively replace NaN/inf with None so responses are valid JSON."""
    if isinstance(obj, dict):
        return {k: _safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_safe(v) for v in obj]
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        obj = float(obj)
    if isinstance(obj, float):
        return None if (math.isnan(obj) or math.isinf(obj)) else obj
    if isinstance(obj, (np.bool_,)):
        return bool(obj)
    return obj


def _load_json(path: str) -> Optional[dict]:
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _load_csv(path: str, **kw) -> Optional[pd.DataFrame]:
    return pd.read_csv(path, **kw) if os.path.exists(path) else None


# ----------------------------------------------------------------------------- artifact cache
class Store:
    """Loads the model + artifacts once and holds derived EDA data in memory."""

    def __init__(self) -> None:
        self.model = None
        self.meta: Optional[dict] = None
        self.summary: Optional[dict] = None
        self.ui: Optional[dict] = None
        self.clean: Optional[pd.DataFrame] = None
        self.cmp: Optional[pd.DataFrame] = None
        self.cv: Optional[pd.DataFrame] = None
        self.dict_df: Optional[pd.DataFrame] = None
        self.perm: Optional[pd.DataFrame] = None
        self.best_params: Optional[dict] = None
        self.eda: Optional[dict] = None
        self.load()

    # -- loading -------------------------------------------------------------
    def load(self) -> None:
        self.meta = _load_json(config.METADATA_PATH)
        self.summary = _load_json(config.DATA_SUMMARY_JSON)
        self.ui = _load_json(os.path.join(config.OUTPUTS_DIR, "ui_options.json"))
        self.best_params = _load_json(config.BEST_PARAMS_JSON)
        self.clean = _load_csv(os.path.join(config.DATA_DIR, "clean_data.csv"))
        self.cmp = _load_csv(config.MODEL_COMPARISON_CSV)
        self.cv = _load_csv(config.CV_RESULTS_CSV)
        self.dict_df = _load_csv(config.DATA_DICTIONARY_CSV)
        self.perm = _load_csv(config.FEATURE_IMPORTANCE_CSV)
        self.model = self._load_model()
        self.eda = self._compute_eda()

    @staticmethod
    def _load_model():
        import joblib
        if not os.path.exists(config.MODEL_PATH):
            return None
        return joblib.load(config.MODEL_PATH)

    @property
    def ready(self) -> bool:
        return self.model is not None and self.meta is not None

    # -- derived EDA (computed from the REAL cleaned dataset) ----------------
    def _compute_eda(self) -> Optional[dict]:
        if self.clean is None:
            return None
        df = self.clean
        out: dict[str, Any] = {}

        price = pd.to_numeric(df["price"], errors="coerce").dropna()
        sqft = pd.to_numeric(df["total_sqft"], errors="coerce")

        # Price distribution (1st–99th pct for readability; overflow reported).
        p01, p99 = float(price.quantile(0.01)), float(price.quantile(0.99))
        bulk = price[(price >= p01) & (price <= p99)]
        counts, edges = np.histogram(bulk, bins=36)
        out["price_hist"] = {
            "bins": [{"x0": round(float(edges[i]), 1),
                      "x1": round(float(edges[i + 1]), 1),
                      "mid": round(float((edges[i] + edges[i + 1]) / 2), 1),
                      "count": int(counts[i])} for i in range(len(counts))],
            "p01": round(p01, 1), "p99": round(p99, 1),
            "above_p99": int((price > p99).sum()),
            "median": round(float(price.median()), 1),
            "mean": round(float(price.mean()), 1),
        }

        # Log price distribution (what the model actually learns on).
        logp = np.log1p(price)
        lc, le = np.histogram(logp, bins=36)
        out["logprice_hist"] = {
            "bins": [{"mid": round(float((le[i] + le[i + 1]) / 2), 3),
                      "count": int(lc[i])} for i in range(len(lc))],
        }

        # Correlation over numeric fields (as-is on the cleaned frame).
        corr_cols = [c for c in ["total_sqft", "bath", "balcony", "bhk", "price"]
                     if c in df.columns]
        labels = {"total_sqft": "Area", "bath": "Bath", "balcony": "Balcony",
                  "bhk": "BHK", "price": "Price"}
        cmat = df[corr_cols].apply(pd.to_numeric, errors="coerce").corr()
        out["correlation"] = {
            "labels": [labels.get(c, c) for c in corr_cols],
            "keys": corr_cols,
            "matrix": [[round(float(cmat.iloc[i, j]), 2) for j in range(len(corr_cols))]
                       for i in range(len(corr_cols))],
        }

        # Top locations by listing count.
        top = df["location"].astype(str).str.strip().value_counts().head(12)
        out["top_locations"] = [{"location": k, "count": int(v)} for k, v in top.items()]

        # Median price per top location (context for "location insights").
        loc_price = (df.assign(_loc=df["location"].astype(str).str.strip())
                     .groupby("_loc")["price"].median().loc[top.index])
        out["location_price"] = [{"location": k, "median_price": round(float(v), 1)}
                                 for k, v in loc_price.items()]

        # BHK distribution (7+ lumped).
        bhk = pd.to_numeric(df["bhk"], errors="coerce").dropna().astype(int)
        bhk_grp = bhk.where(bhk <= 6, 7)
        vc = bhk_grp.value_counts().sort_index()
        out["bhk_dist"] = [{"bhk": ("7+" if int(k) == 7 else str(int(k))),
                            "count": int(v)} for k, v in vc.items()]

        # Area-type distribution + median price by area type.
        if "area_type" in df.columns:
            at = df.groupby("area_type").agg(
                count=("price", "size"), median_price=("price", "median")).reset_index()
            out["area_type_dist"] = [
                {"area_type": r["area_type"], "count": int(r["count"]),
                 "median_price": round(float(r["median_price"]), 1)}
                for _, r in at.iterrows()]

        # Area vs price scatter — sample within the bulk so outliers don't flatten it.
        sc = df.assign(_sqft=sqft, _price=pd.to_numeric(df["price"], errors="coerce"))
        sc = sc[(sc["_sqft"] > 0) & (sc["_sqft"] <= sqft.quantile(0.99)) &
                (sc["_price"] <= p99)].dropna(subset=["_sqft", "_price"])
        n = min(500, len(sc))
        sc = sc.sample(n=n, random_state=config.RANDOM_STATE) if n else sc
        out["area_vs_price"] = [{"sqft": round(float(r["_sqft"]), 0),
                                 "price": round(float(r["_price"]), 1),
                                 "bhk": int(r["bhk"]) if pd.notna(r["bhk"]) else None}
                                for _, r in sc.iterrows()]
        out["area_vs_price_note"] = {"n": int(n), "sqft_cap": round(float(sqft.quantile(0.99)), 0),
                                     "price_cap": round(p99, 1)}
        return _safe(out)


@lru_cache(maxsize=1)
def store() -> Store:
    return Store()


def _print_startup_diagnostic() -> None:
    """Print the artifact state used by deployment logs and health checks."""
    s = store()
    print(
        "[startup] model_ready="
        f"{s.ready} best_model={(s.meta or {}).get('best_model')} "
        f"clean_rows={None if s.clean is None else len(s.clean)} "
        f"metadata_loaded={s.meta is not None} ui_options_loaded={s.ui is not None}",
        flush=True,
    )


@app.on_event("startup")
async def startup_diagnostic() -> None:
    _print_startup_diagnostic()


# ----------------------------------------------------------------------------- request models
class PropertyIn(BaseModel):
    area_type: str = Field(..., examples=["Super built-up Area"])
    location: str = Field(..., examples=["Whitefield"])
    total_sqft: float = Field(..., gt=0, examples=[1200])
    bath: int = Field(..., ge=0, examples=[2])
    balcony: int = Field(..., ge=0, examples=[1])
    bhk: int = Field(..., gt=0, examples=[2])
    ready: bool = Field(True, description="Ready to move in (else under construction)")

    def to_input(self) -> dict:
        return {
            "area_type": self.area_type,
            "availability": "Ready To Move" if self.ready else "Under Construction",
            "location": self.location,
            "total_sqft": float(self.total_sqft),
            "bath": int(self.bath),
            "balcony": int(self.balcony),
            "bhk": int(self.bhk),
        }


class InvestmentIn(PropertyIn):
    listing_price: float = Field(..., gt=0, description="Asking price in Lakhs")


class SimilarIn(PropertyIn):
    k: int = Field(8, ge=1, le=24)


# ----------------------------------------------------------------------------- helpers
def _require_model():
    if not store().ready:
        raise HTTPException(
            status_code=503,
            detail="The model has not been trained yet. Run the training pipeline "
                   "to generate models/final_model.joblib before using this endpoint.")


def _fmt_bundle(lakhs: float) -> dict:
    """Attach display strings so the frontend never re-implements INR formatting."""
    return {"lakhs": round(float(lakhs), 2),
            "display": format_lakhs(lakhs),
            "rupees_display": format_inr(lakhs_to_rupees(lakhs))}


def _drivers(inp: dict) -> list[dict]:
    """Global permutation importance (model-derived) + this property's position
    vs the dataset median. Honest context, NOT fabricated per-row attribution."""
    meta = store().meta or {}
    num = (store().ui or {}).get("numeric", {})
    med = {k: (num.get(k, {}) or {}).get("median") for k in
           ["total_sqft", "bath", "balcony", "bhk"]}
    factors = meta.get("top_factors", [])
    imax = max((f["importance"] for f in factors), default=1.0) or 1.0
    rows = []
    for f in factors:
        feat = f["feature"]
        val = inp.get(feat)
        m = med.get(feat)
        direction = None
        if m is not None and isinstance(val, (int, float)):
            direction = "above" if val > m else ("below" if val < m else "at")
        rows.append({
            "feature": feat, "label": f["label"],
            "importance": round(float(f["importance"]), 4),
            "share": round(float(f["importance"]) / imax, 4),
            "value": val, "median": m, "direction": direction,
        })
    return rows


# ----------------------------------------------------------------------------- health + readiness
@app.get("/health")
def health() -> dict:
    """Lightweight liveness probe — no ML work, no DB queries. Always fast."""
    return {"status": "ok", "service": "SmartHouse AI API"}


@app.get("/ready")
def ready() -> dict:
    """Readiness probe — checks model file exists and can be loaded."""
    import joblib as _joblib
    s = store()
    if not os.path.exists(config.MODEL_PATH):
        from fastapi.responses import JSONResponse
        return JSONResponse({"status": "not_ready", "reason": "model file missing"},
                            status_code=503)
    if not s.ready:
        from fastapi.responses import JSONResponse
        return JSONResponse({"status": "not_ready", "reason": "model failed to load"},
                            status_code=503)
    return {"status": "ok", "service": "SmartHouse AI API",
            "model": (s.meta or {}).get("best_model"),
            "model_ready": True}


# ----------------------------------------------------------------------------- API endpoints
@app.get("/api/health")
def api_health() -> dict:
    """Legacy health endpoint (kept for backward compat)."""
    s = store()
    return {"status": "ok", "model_ready": s.ready,
            "model": (s.meta or {}).get("best_model") if s.ready else None}


@app.get("/api/summary")
def summary() -> dict:
    """Overview KPIs + headline dataset facts. All from artifacts/model."""
    _require_model()
    s = store()
    meta, m = s.meta, s.meta["test_metrics"]
    return _safe({
        "model_ready": True,
        "best_model": meta["best_model"],
        "best_model_full": f'{meta["best_model"]}Regressor',
        "metrics": {
            "R2": m["R2"], "MAE": m["MAE"], "RMSE": m["RMSE"], "MAPE": m["MAPE"],
            "MAE_display": format_lakhs(m["MAE"]),
            "RMSE_display": format_lakhs(m["RMSE"]),
        },
        "n_rows_clean": meta["n_rows_clean"],
        "n_rows_raw": meta["n_rows_raw"],
        "n_train": meta["n_train"],
        "n_test": meta["n_test"],
        "n_features": len(meta.get("model_features", [])),
        "n_locations": (s.summary or {}).get("n_locations"),
        "target_units": meta.get("target_units", "Lakhs (INR)"),
        "cv_r2": (meta.get("cv_best") or {}).get("R2_mean"),
        "created_at": meta.get("created_at"),
    })


@app.get("/api/options")
def options() -> dict:
    """Form dropdown/range options (locations, area types, numeric ranges)."""
    s = store()
    if s.ui is None:
        raise HTTPException(503, "UI options not available; run the pipeline first.")
    cat = s.ui.get("categorical", {})
    num = s.ui.get("numeric", {})
    default_listing = None
    if s.summary:
        default_listing = round(float(s.summary["target_stats"]["median"]), 1)
    return _safe({
        "area_types": cat.get("area_type", []),
        "locations": cat.get("location", []),
        "numeric": num,
        "defaults": {
            "location": "Whitefield" if "Whitefield" in cat.get("location", []) else
                        (cat.get("location", [None]) or [None])[0],
            "area_type": (cat.get("area_type", [None]) or [None])[0],
            "total_sqft": (num.get("total_sqft", {}) or {}).get("median", 1200),
            "bath": int((num.get("bath", {}) or {}).get("median", 2) or 2),
            "balcony": int((num.get("balcony", {}) or {}).get("median", 1) or 1),
            "bhk": int((num.get("bhk", {}) or {}).get("median", 2) or 2),
            "listing_price": default_listing,
        },
    })


@app.get("/api/eda")
def eda() -> dict:
    """Dataset overview + REAL chart data computed from clean_data.csv."""
    s = store()
    if s.summary is None or s.eda is None:
        raise HTTPException(503, "EDA artifacts not available; run the pipeline first.")
    summ = s.summary
    ts = summ["target_stats"]
    rep = summ["cleaning_report"]

    # Overview cards (real).
    total_missing = None
    try:
        raw = _load_csv(config.CSV_PATH)
        if raw is not None:
            total_missing = int(raw.isna().sum().sum())
    except Exception:
        total_missing = None

    dictionary = []
    if s.dict_df is not None:
        dictionary = _safe(s.dict_df.to_dict(orient="records"))

    images = []
    if os.path.isdir(config.EDA_DIR):
        images = sorted(f for f in os.listdir(config.EDA_DIR) if f.endswith(".png"))

    return _safe({
        "overview": {
            "rows_clean": summ["clean_shape"][0],
            "rows_raw": summ["raw_shape"][0],
            "n_columns_raw": summ["raw_shape"][1],
            "n_features_model": len((s.meta or {}).get("model_features", [])),
            "n_locations": summ.get("n_locations"),
            "total_missing_raw": total_missing,
            "duplicates_dropped": rep.get("dropped_duplicates"),
        },
        "target_stats": {
            "min": ts["min"], "median": ts["median"], "mean": ts["mean"], "max": ts["max"],
            "skew_raw": ts["skew_raw"], "skew_log1p": ts["skew_log1p"],
            "min_display": format_lakhs(ts["min"]), "median_display": format_lakhs(ts["median"]),
            "mean_display": format_lakhs(ts["mean"]), "max_display": format_lakhs(ts["max"]),
        },
        "cleaning": [
            {"step": "Raw rows", "key": "raw_rows", "value": rep["raw_rows"], "kind": "start"},
            {"step": "Exact duplicates", "key": "dropped_duplicates",
             "value": rep["dropped_duplicates"], "kind": "drop"},
            {"step": "Missing essentials", "key": "dropped_missing_essential",
             "value": rep["dropped_missing_essential"], "kind": "drop"},
            {"step": "Impossible room sizes", "key": "dropped_tiny_rooms",
             "value": rep["dropped_tiny_rooms"], "kind": "drop"},
            {"step": "Excess bathrooms", "key": "dropped_excess_bath",
             "value": rep["dropped_excess_bath"], "kind": "drop"},
            {"step": "Price/sqft outliers", "key": "dropped_pps_outliers",
             "value": rep["dropped_pps_outliers"], "kind": "drop"},
            {"step": "Clean rows", "key": "clean_rows", "value": rep["clean_rows"], "kind": "end"},
        ],
        "charts": s.eda,
        "dictionary": dictionary,
        "images": images,
    })


@app.get("/api/eda/image/{name}")
def eda_image(name: str):
    safe_name = os.path.basename(name)
    path = os.path.join(config.EDA_DIR, safe_name)
    if not os.path.exists(path):
        raise HTTPException(404, "Image not found.")
    return FileResponse(path, media_type="image/png")


@app.get("/api/models")
def models() -> dict:
    """Model comparison, CV, tuning, and permutation importance — all real."""
    _require_model()
    s = store()
    meta = s.meta

    comparison = []
    if s.cmp is not None:
        df = s.cmp.rename(columns={s.cmp.columns[0]: "model"}) \
            if s.cmp.columns[0].lower() not in ("model",) else s.cmp
        for _, r in df.iterrows():
            comparison.append({
                "model": r["model"],
                "MAE": round(float(r["MAE"]), 2), "RMSE": round(float(r["RMSE"]), 2),
                "R2": round(float(r["R2"]), 4), "MAPE": round(float(r["MAPE"]), 2),
                "is_best": r["model"] == meta["best_model"],
            })

    cv = []
    if s.cv is not None:
        df = s.cv.rename(columns={s.cv.columns[0]: "model"}) \
            if s.cv.columns[0].lower() not in ("model",) else s.cv
        for _, r in df.iterrows():
            cv.append({
                "model": r["model"],
                "RMSE_mean": round(float(r["RMSE_mean"]), 2),
                "RMSE_std": round(float(r["RMSE_std"]), 2),
                "R2_mean": round(float(r["R2_mean"]), 4),
                "R2_std": round(float(r["R2_std"]), 4),
                "is_best": r["model"] == meta["best_model"],
            })

    importance = [{"feature": f["feature"], "label": f["label"],
                   "importance": round(float(f["importance"]), 4)}
                  for f in meta.get("top_factors", [])]

    return _safe({
        "best_model": meta["best_model"],
        "best_model_full": f'{meta["best_model"]}Regressor',
        "selection": meta.get("selection"),
        "test_metrics": meta["test_metrics"],
        "cv_best": meta.get("cv_best"),
        "comparison": comparison,
        "cross_validation": cv,
        "importance": importance,
        "tuning": {
            "used_tuned": meta.get("used_tuned"),
            "best_params": meta.get("best_params", {}),
            "default_holdout": meta.get("default_holdout"),
            "tuned_holdout": meta.get("tuned_holdout"),
        },
        "primary_metric": config.PRIMARY_METRIC,
    })


@app.post("/api/predict")
def predict(body: PropertyIn) -> dict:
    _require_model()
    s = store()
    inp = body.to_input()
    try:
        res = ia.analyze(s.model, s.meta, inp, listing_price=None)
    except Exception as exc:  # surface a clean message, never a raw stack trace
        raise HTTPException(422, f"Could not evaluate this property: {exc}")
    return _safe({
        "predicted": _fmt_bundle(res["predicted_price"]),
        "range": {"low": _fmt_bundle(res["pi_low"]),
                  "high": _fmt_bundle(res["pi_high"]),
                  "coverage": res["pi_coverage"]},
        "model": s.meta["best_model"],
        "model_full": f'{s.meta["best_model"]}Regressor',
        "drivers": _drivers(inp),
        "property": inp,
    })


@app.post("/api/investment-analysis")
def investment(body: InvestmentIn) -> dict:
    _require_model()
    s = store()
    inp = body.to_input()
    try:
        res = ia.analyze(s.model, s.meta, inp, listing_price=float(body.listing_price))
    except Exception as exc:
        raise HTTPException(422, f"Could not analyze this listing: {exc}")

    predicted = res["predicted_price"]
    listing = res["listing_price"]
    gap = predicted - listing
    verdict = res["verdict"]
    tone = "good" if "GOOD" in verdict else ("over" if "OVER" in verdict else "fair")
    if listing < res["pi_low"]:
        band_note = "The asking price is below the model's estimated fair-value range."
    elif listing > res["pi_high"]:
        band_note = "The asking price is above the model's estimated fair-value range."
    else:
        band_note = "The asking price sits within the model's estimated fair-value range."

    return _safe({
        "predicted": _fmt_bundle(predicted),
        "listing": _fmt_bundle(listing),
        "gap": {**_fmt_bundle(gap), "pct": round(float(res["discount_pct"]), 1),
                "pct_display": format_pct(res["discount_pct"])},
        "range": {"low": _fmt_bundle(res["pi_low"]),
                  "high": _fmt_bundle(res["pi_high"]),
                  "coverage": res["pi_coverage"]},
        "score": res["score"],
        "band": res["band"],
        "verdict": verdict,
        "tone": tone,
        "band_note": band_note,
        "score_formula": f"score = 50 + {config.SCORE_SLOPE} × (valuation gap %), clipped to 0–100",
        "model": s.meta["best_model"],
        "drivers": _drivers(inp),
        "property": inp,
    })


@app.post("/api/similar-properties")
def similar(body: SimilarIn) -> dict:
    s = store()
    if s.clean is None:
        raise HTTPException(503, "Comparable listings unavailable; run the pipeline first.")
    inp = body.to_input()
    try:
        comps = sp.find_similar(s.clean, inp, k=int(body.k))
    except Exception as exc:
        raise HTTPException(422, f"Could not find comparable listings: {exc}")

    items = []
    for _, r in comps.iterrows():
        price = float(r["price"]) if "price" in r and pd.notna(r["price"]) else None
        pps = float(r["price_per_sqft"]) if "price_per_sqft" in r and pd.notna(r["price_per_sqft"]) else None
        items.append({
            "location": r.get("location"),
            "area_type": r.get("area_type"),
            "total_sqft": round(float(r["total_sqft"]), 0) if pd.notna(r.get("total_sqft")) else None,
            "bhk": int(r["bhk"]) if pd.notna(r.get("bhk")) else None,
            "bath": int(r["bath"]) if pd.notna(r.get("bath")) else None,
            "balcony": int(r["balcony"]) if pd.notna(r.get("balcony")) else None,
            "price": price,
            "price_display": format_lakhs(price) if price is not None else "—",
            "price_per_sqft": round(pps, 0) if pps is not None else None,
            "price_per_sqft_display": format_inr(pps) if pps is not None else "—",
        })
    prices = [i["price"] for i in items if i["price"] is not None]
    median = float(np.median(prices)) if prices else None
    return _safe({
        "items": items,
        "count": len(items),
        "median_price": median,
        "median_price_display": format_lakhs(median) if median is not None else "—",
        "query": inp,
    })


# ----------------------------------------------------------------------------- static (production)
# When the frontend has been built (`npm run build` -> web/dist), serve it so the
# whole product runs from this single origin. In dev the Vite server handles the UI.
_DIST = os.path.join(PROJECT_ROOT, "frontend", "dist")
if os.path.isdir(_DIST):
    _ASSETS = os.path.join(_DIST, "assets")
    if os.path.isdir(_ASSETS):
        app.mount("/assets", StaticFiles(directory=_ASSETS), name="assets")

    @app.get("/{full_path:path}")
    def spa(full_path: str):
        if full_path.startswith("api"):
            raise HTTPException(404, "Not found.")
        candidate = os.path.join(_DIST, full_path)
        if full_path and os.path.isfile(candidate):
            return FileResponse(candidate)
        return FileResponse(os.path.join(_DIST, "index.html"))


if __name__ == "__main__":
    import uvicorn
    # Warm the store so the first request isn't slow and load errors surface now.
    _print_startup_diagnostic()
    # Production: bind to 0.0.0.0 and use $PORT (Render sets this).
    _host = os.environ.get("HOST", "0.0.0.0")
    _port = int(os.environ.get("PORT", 8000))
    print(f"[api] listening on {_host}:{_port}  (docs: /docs)", flush=True)
    uvicorn.run(app, host=_host, port=_port, log_level="info")

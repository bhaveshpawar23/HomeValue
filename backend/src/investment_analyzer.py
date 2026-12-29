"""
investment_analyzer.py — turn a fitted model into a prediction, an uncertainty
band, and an investment verdict.

Definitions:
  discount_pct = (predicted - listing) / predicted * 100
      > 0  => listed BELOW the model estimate (potential deal)
      < 0  => listed ABOVE the model estimate (potentially overpriced)
  score = clip(50 + SCORE_SLOPE * discount_pct, 0, 100)
  Prediction interval uses empirical residual quantiles from the held-out test
  set (stored in model_metadata.json) — a conformal-style band, not a guess.
"""
from __future__ import annotations
import numpy as np
import pandas as pd

from src import config

FEATURE_SOURCE_COLS = ["area_type", "availability", "location",
                       "total_sqft", "bath", "balcony", "bhk"]


def _row(input_dict: dict) -> pd.DataFrame:
    return pd.DataFrame([{c: input_dict.get(c) for c in FEATURE_SOURCE_COLS}])


def predict_price(model, input_dict: dict) -> float:
    """Predicted price in Lakhs (always non-negative)."""
    pred = float(model.predict(_row(input_dict))[0])
    return max(pred, 0.0)


def prediction_interval(pred: float, meta: dict) -> tuple[float, float]:
    """(low, high) in Lakhs from stored residual quantiles: y ~= pred + residual."""
    lo_q = meta.get("resid_lower_q", -meta.get("resid_std", 0.0) * 1.64)
    hi_q = meta.get("resid_upper_q", meta.get("resid_std", 0.0) * 1.64)
    low = max(pred + lo_q, 0.0)
    high = max(pred + hi_q, low)
    return low, high


def verdict_for(discount_pct: float) -> str:
    if discount_pct >= config.GOOD_DEAL_PCT:
        return "UNDERPRICED / GOOD DEAL"
    if discount_pct <= config.OVERPRICED_PCT:
        return "OVERPRICED"
    return "FAIRLY PRICED"


def _band(score: float) -> str:
    for lo, hi, label in config.SCORE_BANDS:
        if lo <= score <= hi:
            return label
    return "Neutral"


def investment_score(predicted: float, listing: float) -> dict:
    """Deal metrics when a listing price (Lakhs) is supplied."""
    discount_pct = (predicted - listing) / predicted * 100.0 if predicted > 0 else 0.0
    score = float(np.clip(50.0 + config.SCORE_SLOPE * discount_pct, 0, 100))
    return {
        "listing_price": float(listing),
        "discount_pct": float(discount_pct),
        "score": round(score, 1),
        "band": _band(score),
        "verdict": verdict_for(discount_pct),
    }


def analyze(model, meta: dict, input_dict: dict, listing_price: float | None = None) -> dict:
    """Full analysis: prediction, interval, and (optionally) investment verdict."""
    pred = predict_price(model, input_dict)
    low, high = prediction_interval(pred, meta)
    result = {
        "predicted_price": pred,
        "pi_low": low,
        "pi_high": high,
        "pi_coverage": int(round((config.PI_UPPER_Q - config.PI_LOWER_Q) * 100)),
    }
    if listing_price is not None and listing_price > 0:
        result.update(investment_score(pred, float(listing_price)))
    return result

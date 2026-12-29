"""
app.py — SmartHouse AI — House Price Prediction & Investment Analyzer.

A 7-page Streamlit dashboard over the ACTUAL trained model. Every number shown
here is read from models/model_metadata.json and outputs/* produced by
src/train_pipeline.py — nothing is hard-coded or invented. If the model has not
been trained yet, the app says so instead of faking results.

Run:  python -m streamlit run app.py
"""
from __future__ import annotations
import os
import sys
import json
import numpy as np
import pandas as pd
import streamlit as st

_BACKEND_ROOT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(_BACKEND_ROOT)  # project root
sys.path.insert(0, _BACKEND_ROOT)  # so `from src import ...` works
sys.path.insert(0, ROOT)

from src import config, investment_analyzer as ia, similar_properties as sp
from src.feature_engineering import FeatureEngineer  # noqa: F401  (needed to unpickle)
from utils.formatting import format_lakhs, format_inr, format_pct, format_int, lakhs_to_rupees

st.set_page_config(page_title="SmartHouse AI", page_icon="🏠",
                   layout="wide", initial_sidebar_state="expanded")

# --------------------------------------------------------------------------- style
st.markdown("""
<style>
  .block-container {padding-block-start: 2rem; max-inline-size: 1200px;}
  .hero {background: linear-gradient(120deg,#1e3a8a,#2563eb); color:#fff;
         padding: 1.6rem 2rem; border-radius: 16px; margin-block-end: 1.2rem;}
  .hero h1 {color:#fff; margin:0; font-size: 2.0rem;}
  .hero p {color:#dbeafe; margin:.3rem 0 0 0;}
  .metric-card {background:#f8fafc; border:1px solid #e2e8f0; border-radius:12px;
                padding: 1rem 1.2rem; text-align:center;}
  .metric-card .v {font-size:1.6rem; font-weight:700; color:#1e3a8a;}
  .metric-card .l {font-size:.8rem; color:#64748b; text-transform:uppercase; letter-spacing:.04em;}
  .verdict {padding:1rem 1.4rem; border-radius:12px; font-size:1.3rem; font-weight:700; text-align:center;}
  .v-good {background:#dcfce7; color:#166534; border:1px solid #86efac;}
  .v-fair {background:#fef9c3; color:#854d0e; border:1px solid #fde047;}
  .v-over {background:#fee2e2; color:#991b1b; border:1px solid #fca5a5;}
  .bar-track {background:#e5e7eb; border-radius:999px; block-size:22px; position:relative; overflow:hidden;}
  .bar-fill {block-size:100%; border-radius:999px;}
  .note {background:#f1f5f9; border-inline-start:4px solid #2563eb; padding:.7rem 1rem; border-radius:6px; font-size:.9rem;}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------------------------------- loaders
@st.cache_resource
def load_model():
    import joblib
    if not os.path.exists(config.MODEL_PATH):
        return None
    return joblib.load(config.MODEL_PATH)


@st.cache_data
def load_json(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def load_csv(path, **kw):
    return pd.read_csv(path, **kw) if os.path.exists(path) else None


META = load_json(config.METADATA_PATH)
UI = load_json(os.path.join(config.OUTPUTS_DIR, "ui_options.json"))
SUMMARY = load_json(config.DATA_SUMMARY_JSON)
CLEAN = load_csv(os.path.join(config.DATA_DIR, "clean_data.csv"))
CMP = load_csv(config.MODEL_COMPARISON_CSV, index_col=0)
CV = load_csv(config.CV_RESULTS_CSV, index_col=0)
DICT = load_csv(config.DATA_DICTIONARY_CSV)
PERM = load_csv(config.FEATURE_IMPORTANCE_CSV)
MODEL = load_model()

TEAM = [
    ("Member 1", "Data & EDA", "Cleaning, parsing, EDA, data dictionary"),
    ("Member 2", "Modelling", "Model zoo, cross-validation, tuning"),
    ("Member 3", "Explainability & Investment", "Importances, scoring, intervals"),
    ("Member 4", "Application & Report", "Streamlit dashboard, documentation"),
]

NOT_READY = MODEL is None or META is None


def metric_card(col, value, label):
    col.markdown(f"<div class='metric-card'><div class='v'>{value}</div>"
                 f"<div class='l'>{label}</div></div>", unsafe_allow_html=True)


def score_bar(score: float):
    # green->amber->red gradient; marker at `score`
    color = "#16a34a" if score >= 60 else ("#f59e0b" if score >= 40 else "#dc2626")
    st.markdown(
        f"<div class='bar-track'><div class='bar-fill' "
        f"style='inline-size:{max(2,min(100,score))}%;background:{color};'></div></div>",
        unsafe_allow_html=True)


# --------------------------------------------------------------------------- input form
def property_form(key: str, with_listing: bool = False) -> dict:
    c1, c2, c3 = st.columns(3)
    locs = (UI or {}).get("categorical", {}).get("location", ["Whitefield"])
    areas = (UI or {}).get("categorical", {}).get("area_type", ["Super built-up Area"])
    num = (UI or {}).get("numeric", {})
    sqft_rng = num.get("total_sqft", {"min": 300, "max": 6000, "median": 1200})

    with c1:
        location = st.selectbox("Location", locs,
                                index=locs.index("Whitefield") if "Whitefield" in locs else 0,
                                key=f"{key}_loc")
        area_type = st.selectbox("Area type", areas, key=f"{key}_area")
    with c2:
        total_sqft = st.number_input("Total area (sq.ft)", min_value=100.0,
                                     max_value=float(sqft_rng.get("max", 6000)) * 1.5,
                                     value=float(sqft_rng.get("median", 1200)),
                                     step=50.0, key=f"{key}_sqft")
        bhk = st.selectbox("Bedrooms (BHK)", [1, 2, 3, 4, 5, 6], index=1, key=f"{key}_bhk")
    with c3:
        bath = st.number_input("Bathrooms", 1, 10, 2, key=f"{key}_bath")
        balcony = st.number_input("Balconies", 0, 6, 1, key=f"{key}_balc")
    ready = st.checkbox("Ready to move in", value=True, key=f"{key}_ready")

    inp = {"area_type": area_type,
           "availability": "Ready To Move" if ready else "Under Construction",
           "location": location, "total_sqft": float(total_sqft),
           "bath": int(bath), "balcony": int(balcony), "bhk": int(bhk)}

    if with_listing:
        default = float(SUMMARY["target_stats"]["median"]) if SUMMARY else 80.0
        listing = st.number_input("Listing / asking price (₹ Lakhs)", min_value=1.0,
                                  value=round(default, 1), step=1.0, key=f"{key}_list")
        return inp, float(listing)
    return inp


# --------------------------------------------------------------------------- pages
def page_home():
    st.markdown(
        "<div class='hero'><h1>🏠 SmartHouse AI</h1>"
        "<p>House Price Prediction &amp; Investment Analyzer — Bengaluru housing market</p></div>",
        unsafe_allow_html=True)

    if NOT_READY:
        st.warning("⚠️ The model has not been trained yet. Run "
                   "`python _runner.py src/train_pipeline.py 8771` first. "
                   "All figures below come from the trained model — none are hard-coded.")
        return

    m = META["test_metrics"]
    c1, c2, c3, c4 = st.columns(4)
    metric_card(c1, META["best_model"], "Best model")
    metric_card(c2, f"{m['R2']:.3f}", "Test R²")
    metric_card(c3, format_lakhs(m["MAE"]), "Mean abs. error")
    metric_card(c4, format_int(META["n_rows_clean"]), "Clean records")

    st.markdown("### What this app does")
    st.markdown(
        "- **Predicts** a fair market price (with an uncertainty band) for a Bengaluru property.\n"
        "- **Scores the deal** (0–100) versus a listing price and gives a verdict.\n"
        "- **Explains** which inputs drive the price, and shows **comparable** real listings.\n"
        "- Trained on real data with a leakage-safe pipeline; metrics are measured, not assumed.")

    st.markdown("### End-to-end workflow")
    st.code("data → clean/parse → EDA → feature engineering → 8-model comparison\n"
            "     → 5-fold CV → hyperparameter tuning → final model → explainability\n"
            "     → prediction + uncertainty → investment analysis → this dashboard",
            language="text")

    st.markdown("### Team")
    st.table(pd.DataFrame(TEAM, columns=["Member", "Role", "Responsibilities"]))
    st.markdown("<div class='note'>Metrics are computed on a held-out test set the "
                "model never saw during training. See <b>About the Model</b> for method "
                "and limitations.</div>", unsafe_allow_html=True)


def page_eda():
    st.header("📊 Dataset & EDA")
    if SUMMARY is None:
        st.warning("Run the training pipeline to generate EDA artefacts.")
        return
    ts = SUMMARY["target_stats"]
    c1, c2, c3, c4 = st.columns(4)
    metric_card(c1, format_int(SUMMARY["raw_shape"][0]), "Raw rows")
    metric_card(c2, format_int(SUMMARY["clean_shape"][0]), "Clean rows")
    metric_card(c3, format_int(SUMMARY["n_locations"]), "Locations")
    metric_card(c4, f"{ts['skew_raw']:.2f} → {ts['skew_log1p']:.2f}", "Price skew (raw→log)")

    st.markdown("#### Cleaning steps (rows removed)")
    rep = SUMMARY["cleaning_report"]
    st.table(pd.DataFrame([
        {"step": k.replace("_", " "), "rows": v}
        for k, v in rep.items() if k.startswith("dropped") or k in ("raw_rows", "clean_rows")]))

    st.markdown("#### Target — price (Lakhs)")
    c1, c2, c3, c4 = st.columns(4)
    metric_card(c1, format_lakhs(ts["min"]), "Min")
    metric_card(c2, format_lakhs(ts["median"]), "Median")
    metric_card(c3, format_lakhs(ts["mean"]), "Mean")
    metric_card(c4, format_lakhs(ts["max"]), "Max")

    st.markdown("#### Visualisations")
    eda_files = sorted([f for f in os.listdir(config.EDA_DIR)
                        if f.endswith(".png")]) if os.path.isdir(config.EDA_DIR) else []
    cols = st.columns(2)
    for i, f in enumerate(eda_files):
        cols[i % 2].image(os.path.join(config.EDA_DIR, f),
                          caption=f.replace("_", " ").replace(".png", ""),
                          use_container_width=True)

    if DICT is not None:
        st.markdown("#### Data dictionary")
        st.dataframe(DICT, use_container_width=True, hide_index=True)


def page_performance():
    st.header("🏆 Model Performance")
    if CMP is None or META is None:
        st.warning("Run the training pipeline to generate model results.")
        return
    st.markdown(f"**Winner: `{META['best_model']}`** — chosen by lowest cross-validated "
                f"{config.PRIMARY_METRIC}. All metrics are in real Lakhs on a held-out test set.")
    m = META["test_metrics"]
    c1, c2, c3, c4, c5 = st.columns(5)
    metric_card(c1, format_lakhs(m["MAE"]), "MAE")
    metric_card(c2, format_lakhs(m["RMSE"]), "RMSE")
    metric_card(c3, f"{m['R2']:.3f}", "R²")
    metric_card(c4, f"{m['MAPE']:.1f}%", "MAPE")
    metric_card(c5, format_lakhs(np.sqrt(m["MSE"])), "√MSE check")

    st.markdown("#### Holdout comparison (all models)")
    st.dataframe(CMP.style.format("{:.3f}"), use_container_width=True)
    st.bar_chart(CMP["R2"])

    if CV is not None:
        st.markdown("#### 5-fold cross-validation")
        show = CV[[c for c in CV.columns if c.endswith("_mean") or c.endswith("_std")]]
        st.dataframe(show.style.format("{:.3f}"), use_container_width=True)

    if PERM is not None:
        st.markdown("#### Which inputs drive the prediction? (permutation importance)")
        imp = PERM.set_index("feature")["importance_mean"].sort_values()
        st.bar_chart(imp)
        st.caption("Drop in test R² when each raw input is randomly shuffled — "
                   "model-agnostic and measured on unseen data.")

    st.markdown("<div class='note'><b>Why no “accuracy”?</b> This is a regression problem "
                "(predicting a number), so we report error magnitudes (MAE, RMSE, MAPE) and "
                "variance explained (R²). Accuracy is only meaningful for classification.</div>",
                unsafe_allow_html=True)


def _predict_block(inp):
    res = ia.analyze(MODEL, META, inp, listing_price=None)
    c1, c2, c3 = st.columns(3)
    metric_card(c1, format_lakhs(res["predicted_price"]), "Predicted price")
    metric_card(c2, format_lakhs(res["pi_low"]), f"Low ({res['pi_coverage']}% band)")
    metric_card(c3, format_lakhs(res["pi_high"]), f"High ({res['pi_coverage']}% band)")
    st.caption(f"≈ {format_inr(lakhs_to_rupees(res['predicted_price']))} "
               f"(range {format_inr(lakhs_to_rupees(res['pi_low']))} – "
               f"{format_inr(lakhs_to_rupees(res['pi_high']))})")
    return res


def page_predict():
    st.header("💰 Price Predictor")
    if NOT_READY:
        st.warning("Train the model first.")
        return
    inp = property_form("pred")
    if st.button("Predict price", type="primary"):
        _predict_block(inp)
        if META.get("top_factors"):
            st.markdown("#### Top price drivers (global model importance)")
            tf = pd.DataFrame(META["top_factors"])
            st.bar_chart(tf.set_index("label")["importance"])


def page_investment():
    st.header("📈 Investment Analyzer")
    if NOT_READY:
        st.warning("Train the model first.")
        return
    inp, listing = property_form("inv", with_listing=True)
    if st.button("Analyze deal", type="primary"):
        res = ia.analyze(MODEL, META, inp, listing_price=listing)
        c1, c2, c3 = st.columns(3)
        metric_card(c1, format_lakhs(res["predicted_price"]), "Model estimate")
        metric_card(c2, format_lakhs(res["listing_price"]), "Listing price")
        metric_card(c3, format_pct(res["discount_pct"]), "Est. vs listing")

        verdict = res["verdict"]
        cls = ("v-good" if "GOOD" in verdict else "v-over" if "OVER" in verdict else "v-fair")
        st.markdown(f"<div class='verdict {cls}'>{verdict}</div>", unsafe_allow_html=True)
        st.write("")
        st.markdown(f"**Investment score: {res['score']} / 100 — {res['band']}**")
        score_bar(res["score"])
        st.write("")
        st.caption(f"Fair-value band ({res['pi_coverage']}%): "
                   f"{format_lakhs(res['pi_low'])} – {format_lakhs(res['pi_high'])}. "
                   f"Score = 50 + {config.SCORE_SLOPE}×(discount %), clipped to 0–100.")
        if res["listing_price"] < res["pi_low"]:
            st.success("Listing is **below** the model's fair-value band — worth a closer look.")
        elif res["listing_price"] > res["pi_high"]:
            st.error("Listing is **above** the model's fair-value band — likely rich.")
        else:
            st.info("Listing sits **within** the model's fair-value band.")


def page_similar():
    st.header("🔎 Similar Properties")
    if CLEAN is None:
        st.warning("Train the model first (clean_data.csv is produced by the pipeline).")
        return
    inp = property_form("sim")
    if st.button("Find comparable listings", type="primary"):
        comps = sp.find_similar(CLEAN, inp, k=8)
        show = comps.copy()
        if "price" in show:
            show["price"] = show["price"].apply(lambda v: format_lakhs(v))
        if "price_per_sqft" in show:
            show["price_per_sqft"] = show["price_per_sqft"].apply(lambda v: format_inr(v))
        st.dataframe(show, use_container_width=True, hide_index=True)
        if "price" in comps:
            st.caption(f"Median price of these comparables: "
                       f"{format_lakhs(comps['price'].median())}")


def page_about():
    st.header("ℹ️ About the Model")
    if META is None:
        st.warning("Train the model first.")
        return
    st.markdown(f"""
**Pipeline.** Raw CSV → row-level cleaning (parse `total_sqft` ranges/units, parse
`bhk` from `size`, drop duplicates, remove impossible rooms & per-location
price/sqft outliers) → `FeatureEngineer` (engineered ratios, `is_ready`) →
`ColumnTransformer` (median-impute + scale numeric, one-hot `area_type`,
**target-encode** `location`) → **{META['best_model']}** wrapped in a
`TransformedTargetRegressor` that learns on `log1p(price)`.

**Target leakage handled.** `price_per_sqft` = price ÷ area, so it is **excluded
from the features** (used only for cleaning and the Similar-Properties view).

**Uncertainty.** The band is a conformal-style interval from empirical residual
quantiles ({int(META['pi_lower_q']*100)}–{int(META['pi_upper_q']*100)}%) on the test set.
""")
    m = META["test_metrics"]
    st.markdown("#### Measured test performance")
    st.table(pd.DataFrame([{
        "MAE (Lakh)": round(m["MAE"], 2), "RMSE (Lakh)": round(m["RMSE"], 2),
        "R²": round(m["R2"], 4), "MAPE %": round(m["MAPE"], 1)}]))

    st.markdown("#### Honest limitations")
    st.markdown(
        "- Bengaluru-only, historical snapshot; not a live valuation.\n"
        "- Per-location outlier cleaning uses the target and is applied before the "
        "split, which can make test metrics **slightly optimistic**.\n"
        "- `society` (41% missing) was dropped; no macro/time features (interest rates, year).\n"
        "- RMSE ≫ MAE because a few ultra-premium properties remain — errors there are large.")

    st.markdown("#### Best hyperparameters")
    st.json(META.get("best_params", {}))
    st.markdown("#### Reproducibility")
    st.json({"created_at": META.get("created_at"), "dataset": META.get("dataset_file"),
             **META.get("versions", {})})


# --------------------------------------------------------------------------- nav
PAGES = {
    "🏠 Home": page_home,
    "📊 Dataset & EDA": page_eda,
    "🏆 Model Performance": page_performance,
    "💰 Price Predictor": page_predict,
    "📈 Investment Analyzer": page_investment,
    "🔎 Similar Properties": page_similar,
    "ℹ️ About the Model": page_about,
}

st.sidebar.title("🏠 SmartHouse AI")
st.sidebar.caption("House Price Prediction & Investment Analyzer")
if not NOT_READY:
    st.sidebar.success(f"Model: {META['best_model']}\n\nTest R² = {META['test_metrics']['R2']:.3f}")
else:
    st.sidebar.error("Model not trained yet")
choice = st.sidebar.radio("Navigate", list(PAGES.keys()))
st.sidebar.markdown("---")
st.sidebar.caption("Regression metrics (MAE/RMSE/R²/MAPE) — not classification accuracy.")
PAGES[choice]()

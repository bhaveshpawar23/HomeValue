# 🎤 SmartHouse AI — Presentation Notes

**Project:** SmartHouse AI — House Price Prediction & Investment Analyzer
**Dataset:** Bengaluru house prices (`Indian_House_Data.csv`, 13,320 rows)
**Final model:** HistGradientBoosting — **Test R² 0.695, MAE ₹22.0 Lakh, MAPE 18.1%**
**Suggested length:** 10–12 minutes + demo + viva

---

## 0. One-line pitch

> "We built an end-to-end ML system that estimates a Bengaluru home's fair price
> *with an uncertainty band*, then tells you whether a listing is a good deal —
> and every number in our app comes from a real trained model, not a hard-coded value."

---

## 1. Slide-by-slide flow

| # | Slide | Key points | Who |
|---|---|---|---|
| 1 | Title & team | Project name, 4 members + roles | Member 1 |
| 2 | Problem & motivation | Buyers can't tell fair price from hype; we predict price + score the deal | Member 1 |
| 3 | Dataset | 13,320 Bengaluru listings, 9 columns; show the messy `total_sqft`/`size` | Member 1 |
| 4 | Cleaning | Parse sqft ranges/units, `size`→BHK, drop 530 dups + outliers → **9,682 rows** | Member 1 |
| 5 | EDA | Price skew 8.06→0.86 (log), corr: bath/BHK/sqft; top locations | Member 1→2 |
| 6 | Feature engineering | Ratios, `is_ready`; **target-encode** location; **exclude `price_per_sqft` (leakage)** | Member 2 |
| 7 | Models & metrics | 8 models, log-target, MAE/RMSE/R²/MAPE (not accuracy) | Member 2 |
| 8 | Comparison & CV | Table; HistGB best holdout; CV shows top ensembles tied | Member 2 |
| 9 | Selection & tuning | CV rank + holdout tie-break; **tuning kept defaults (didn't beat them)** | Member 2→3 |
| 10 | Explainability & uncertainty | Permutation importance; conformal-style interval | Member 3 |
| 11 | Investment logic | discount %, score 0–100, verdict bands | Member 3 |
| 12 | Live demo | Walk the 7 pages | Member 4 |
| 13 | Limitations & honesty | Optimistic cleaning, no macro features, heavy tail | Member 4 |
| 14 | Conclusion & future work | SHAP, more cities, live listings | Member 4 |

---

## 2. Member-by-member script (what to say)

### Member 1 — Data & EDA (slides 1–5)
- "Our target is **price in Lakhs** (1 Lakh = ₹100,000; 100 Lakh = 1 Crore)."
- "The raw data is genuinely messy: `total_sqft` mixes plain numbers, **ranges**
  like `2100 - 2850`, and **units** like `34.46 Sq. Meter`. We wrote a parser that
  converts everything to square feet."
- "`size` is text like `2 BHK` / `4 Bedroom`, so we parse the number into `bhk`."
- "Price is heavily right-skewed — **skew 8.06** — so we model **log1p(price)**,
  which brings skew down to **0.86**. That single choice lifts every model."
- "Cleaning takes us from 13,320 to **9,682 rows**: 530 duplicates, impossible
  rooms (< 300 sqft/bedroom), and per-location price/sqft outliers."

### Member 2 — Modelling (slides 6–9)
- "All 8 models share the **same pipeline**: FeatureEngineer → impute+scale numeric,
  one-hot `area_type`, **target-encode** the 1,305 `location` values."
- "We wrap every model in a `TransformedTargetRegressor` so it learns on log-price
  but predicts back in real Lakhs — so all our metrics are in real money."
- "We report **MAE, RMSE, R², MAPE** — not accuracy, because this is regression."
- "On the held-out test set, **HistGradientBoosting wins: R² 0.695, MAE ₹22 L**.
  5-fold CV shows the top ensembles are statistically tied (all within one std),
  so we pick the one with the best held-out error."
- "We tuned it with randomized search — honestly, **tuning didn't beat the
  defaults on the holdout, so we kept the defaults.** We built that guard in on
  purpose so we never ship a worse model."

### Member 3 — Explainability & Investment (slides 10–11)
- "Which inputs matter? **Permutation importance** on unseen data: **total area**
  dominates (ΔR² 0.78), then **BHK** (0.27), **location** (0.17), **bath** (0.13)."
- "We don't just give a point estimate — we give an **uncertainty band** from the
  model's own residual quantiles (5th–95th). For this model that's roughly
  −₹38 L / +₹52 L around the estimate."
- "Investment logic: `discount = (predicted − listing)/predicted`. Score =
  50 + 2×discount%, clipped to 0–100. ≥ +10% → **Good Deal**, ≤ −10% → **Overpriced**."

### Member 4 — App & Report (slides 12–14)
- Drive the **live demo** (script below).
- "Everything you see is loaded from the trained model's metadata — if we delete
  the model file, the app tells you to train first instead of faking numbers."
- Deliver the **limitations** honestly (slide 13).

---

## 3. Live demo script (2–3 min)

1. **Home** — point at the headline cards (model, R², MAE, records).
2. **Dataset & EDA** — show cleaning table + price distribution / correlation figures.
3. **Model Performance** — comparison table, R² bar chart, permutation importance.
4. **Price Predictor** — enter *Whitefield, 1200 sqft, 2 BHK, 2 bath* → show price +
   band + top drivers.
5. **Investment Analyzer** — same property, listing ₹55 L → verdict + score gauge.
6. **Similar Properties** — show real comparable listings with ₹/sqft.
7. **About the Model** — show methodology + **limitations** (sets up honesty).

---

## 4. Honesty talking points (say these out loud)

- "Our per-location outlier cleaning uses the price, and we do it before the split
  — that's the standard recipe for this dataset, but it can make our test numbers
  **slightly optimistic**. We flag it in the report."
- "`price_per_sqft` would give near-perfect R², but it's **price ÷ area** — pure
  leakage — so we **excluded it** from the features."
- "R² ≈ 0.70 with MAPE ≈ 18% is honest for messy real-estate data. The few
  ultra-premium homes blow up RMSE — that's why RMSE (₹69 L) ≫ MAE (₹22 L)."

---

## 5. Timing cheat-sheet

- Intro + data/EDA: 3 min (M1)
- Modelling + results: 3 min (M2)
- Explainability + investment: 2 min (M3)
- Demo + limitations + conclusion: 3 min (M4)
- Q&A: see `VIVA_QUESTIONS.md`

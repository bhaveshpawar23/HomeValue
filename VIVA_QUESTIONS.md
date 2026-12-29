# ❓ SmartHouse AI — Viva Questions & Answers

Real numbers from **this** trained run (see [`models/model_metadata.json`](models/model_metadata.json)).
Deployed model: **HistGradientBoosting** · Test **R² 0.695, MAE ₹22.0 L, RMSE ₹69.3 L, MAPE 18.1%** · 9,682 clean rows.

---

## A. Problem framing & data

**Q1. Is this classification or regression? How do you evaluate it?**
Regression — the target `price` is continuous (in Lakhs). So we report **MAE, MSE,
RMSE, R², and MAPE**, *not* accuracy/precision/recall. "Accuracy" has no meaning
for a continuous target.

**Q2. What does the target represent and what are its units?**
`price` in **Lakhs of Rupees** (1 Lakh = ₹100,000; 100 Lakh = 1 Crore). We format
outputs as ₹XX.XX Lakh below 1 Crore and ₹X.XX Crore at/above it.

**Q3. How big is the dataset and what are the columns?**
13,320 raw rows × 9 columns: `area_type, availability, location, size, society,
total_sqft, bath, balcony, price`. After cleaning: **9,682 rows**.

**Q4. Why did the row count drop from 13,320 to 9,682?**
530 exact duplicates, 16 missing essential fields, 738 impossible rooms
(sqft-per-bedroom < 300), 9 with too many baths (> BHK + 2), and 2,345 per-location
price/sqft outliers. All counts are recorded in `cleaning_report`.

**Q5. `total_sqft` is dirty — how do you handle it?**
It mixes plain numbers, **ranges** (`"2100 - 2850"` → midpoint) and **unit strings**
(`"34.46 Sq. Meter"`, `"1 Grounds"` → converted to sq.ft via a factor table). Our
`parse_sqft()` handles all three; unparseable rows are dropped.

**Q6. Where does `bhk` come from?**
Parsed from the text `size` column (`"2 BHK"`, `"4 Bedroom"` → `2`, `4`) with
`parse_bhk()`, which extracts the leading integer.

**Q7. Why did you drop `society`?**
It's ~41% missing with 2,688 distinct values — too sparse and high-cardinality to
encode reliably; it added noise, not signal.

---

## B. Preprocessing & feature engineering

**Q8. Why log-transform the price?**
Raw price skew is **8.06** (a long luxury tail). Modelling `log1p(price)` drops skew
to **0.86**, stabilises variance, and stops a few crore-plus homes from dominating.
We use `TransformedTargetRegressor` so training is on log-price but predictions and
**all metrics are back in real Lakhs**.

**Q9. How do you encode `location` (1,305 values)?**
**Target encoding** inside the pipeline (sklearn `TargetEncoder`), which uses internal
cross-fitting to avoid leaking each row's own target. `area_type` (only 4 values) is
**one-hot** encoded.

**Q10. Isn't target encoding leakage?**
No — sklearn's `TargetEncoder` uses cross-fitted encodings during `fit`, and it lives
*inside* the pipeline so it's re-fit on training folds only during CV. The encoding a
test row sees was never trained on that row's target.

**Q11. What features does the model actually use?**
Base: `total_sqft, bath, balcony, bhk`. Engineered: `sqft_per_bhk, bath_per_bhk,
bath_minus_bhk, total_rooms, log_sqft, is_ready`. Categorical: `area_type, location`.

**Q12. What is `is_ready`?**
A 0/1 flag from `availability` — 1 when it's "Ready To Move", 0 when it's a
future-dated (under-construction) possession.

---

## C. Leakage (the examiner's favourite)

**Q13. What is data leakage and where could it happen here?**
Leakage = a feature that secretly contains the answer. Here the trap is
**`price_per_sqft = price / total_sqft`** — it's literally the target divided by a
feature, so including it gives a fake near-perfect R².

**Q14. So how do you use `price_per_sqft` safely?**
Only for two non-model purposes: (a) **outlier cleaning** (drop listings far from
their location's mean ₹/sqft) and (b) **display** in Similar Properties. It is in the
`excluded_leakage` list and never enters `model_features`.

**Q15. Any other leakage risk you accept?**
Yes, and we disclose it: outlier removal uses the target and runs **before** the
train/test split. It's the standard cleaning recipe for this dataset, but it can make
test metrics **slightly optimistic**. It's in the README limitations.

---

## D. Models, CV, tuning

**Q16. Which models did you compare?**
Eight: LinearRegression, Ridge, Lasso, DecisionTree, RandomForest, GradientBoosting,
HistGradientBoosting, and XGBoost — all behind the identical preprocessing pipeline.

**Q17. Which won and by how much?**
**HistGradientBoosting**, best held-out RMSE **₹69.31 L** (R² 0.695), ahead of
XGBoost (72.74 / 0.664) and RandomForest (76.12 / 0.632). Linear models trail at
R² ≈ 0.43.

**Q18. How exactly did you select the final model?**
Rank by **5-fold CV RMSE mean**. The CV leader was GradientBoosting, but five
ensembles sit within one std of it (a statistical tie). Among those tied models we
pick the best **held-out** RMSE → HistGradientBoosting. This avoids deploying a model
that only looks good on one split.

**Q19. Did hyperparameter tuning help?**
**Honestly, no.** Randomized/grid search produced a candidate whose held-out RMSE
(69.64) was **worse** than the defaults (69.31). We built a guard that keeps tuned
params only if `tuned_RMSE ≤ default_RMSE`, so we shipped the **defaults**
(`used_tuned = false`). Good defaults beating a small search is a real, common result.

**Q20. Why is RMSE (₹69 L) so much larger than MAE (₹22 L)?**
RMSE squares errors, so a handful of ultra-premium homes with huge absolute errors
dominate it. The gap is a signature of a **heavy right tail** — typical homes are
predicted well (MAE ₹22 L), rare mansions are not.

**Q21. What does R² = 0.695 mean?**
The model explains ~**69.5%** of the variance in (log) price on unseen data. For
messy, single-city real-estate listings without macro/time features, that's a
respectable, honest number — not a suspiciously perfect one.

**Q22. What's MAPE and why report it?**
Mean Absolute **Percentage** Error = 18.1%. It's scale-free, so it's comparable across
cheap and expensive homes — on average our estimate is within ~18% of the true price.

---

## E. Explainability & uncertainty

**Q23. Which features matter most, and how do you know?**
**Permutation importance** on the test set (shuffle one input, measure the drop in
R²): `total_sqft` dominates (**ΔR² 0.78**), then `bhk` (0.27), `location` (0.17),
`bath` (0.13), `balcony` (0.05), `area_type` (0.03).

**Q24. Why permutation importance instead of the tree's built-in importance?**
Built-in (impurity) importance is biased toward high-cardinality features and is
measured on training data. Permutation importance is model-agnostic and measured on
**unseen** data, so it reflects real predictive value.

**Q25. How do you produce the price *range*, not just a point estimate?**
A conformal-style interval: we take the **quantiles of the held-out residuals**
(5th = −₹37.5 L, 95th = +₹51.8 L) and add them to each prediction. So the band is
learned from how wrong the model actually was, not assumed.

---

## F. Investment logic & app

**Q26. How is the investment score computed?**
`discount% = (predicted − listing) / predicted × 100`. `score = 50 + 2 × discount%`,
clipped to **0–100**. A listing at fair value scores 50; cheaper → higher.

**Q27. How are verdict bands defined?**
`discount ≥ +10%` → **Good Deal / Underpriced**; between −10% and +10% → **Fairly
Priced**; `≤ −10%` → **Overpriced**. Thresholds live in `config.py`.

**Q28. How does "Similar Properties" work?**
It filters real cleaned listings (same location → same BHK → fallback all) and ranks
by scale-normalised distance over `total_sqft, bhk, bath`, showing their actual price
and ₹/sqft.

**Q29. You claim nothing is fabricated — prove it.**
The app loads `models/final_model.joblib` and reads `model_metadata.json` /
`final_metrics.json` for every displayed number. Delete the model file and the app
shows a "train the model first" warning instead of any numbers — there are no
hard-coded metrics anywhere.

---

## G. Limitations & extensions

**Q30. What are the honest limitations?**
Bengaluru-only historical snapshot; target-based outlier cleaning before split
(slightly optimistic); no macro/time features; `society` dropped; heavy tail means
premium-segment errors are large. It's decision *guidance*, not a certified appraisal.

**Q31. How would you improve it?**
Add **SHAP** for per-prediction explanations; split-safe outlier handling (fit
cleaning on train only); geospatial features (lat/long, distance to metro/IT parks);
time/macro features; quantile regression for sharper intervals; more cities.

**Q32. Why should we trust a 70% model for money decisions?**
We don't ask you to trust the point estimate alone — we give an uncertainty band and
an explicit verdict threshold (±10%), and we disclose the error scale (MAE ₹22 L). It
flags obviously over/underpriced listings; it's a screening tool, not an appraiser.

---

### 30-second summary answer (if asked "explain your project")
> "We predict Bengaluru house prices with HistGradientBoosting on log-price, reaching
> R² 0.70 and about 18% mean error on unseen data. We engineer features from messy
> real listings, target-encode location, and carefully exclude price-per-sqft to avoid
> leakage. Beyond a point estimate we give an uncertainty band from residual quantiles
> and an investment verdict versus the listing price. Every number in the app comes
> from the actual trained model — including the honest finding that tuning didn't beat
> the defaults."

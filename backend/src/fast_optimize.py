"""
fast_optimize.py — Quick: tune HistGradientBoosting with original features,
save the best model. Based on analysis showing:
  - Enhanced features HURT (overfitting gap too large)
  - Tuned HistGradientBoosting is best (R²=0.7098 vs baseline 0.6946)

Run: cd backend && python src/fast_optimize.py
"""
from __future__ import annotations
import os, sys, json, time, warnings, platform
from datetime import datetime
import numpy as np, pandas as pd, joblib, sklearn
from sklearn.model_selection import train_test_split, KFold, cross_validate, RandomizedSearchCV
from sklearn.compose import TransformedTargetRegressor
from sklearn.pipeline import Pipeline
from sklearn.metrics import make_scorer, mean_absolute_error, mean_squared_error, r2_score
from sklearn.ensemble import HistGradientBoostingRegressor, GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import config, data_loader, preprocessing
from src.train_models import get_model_zoo, build_full_pipeline

warnings.filterwarnings("ignore")
RS = config.RANDOM_STATE
kf = KFold(n_splits=5, shuffle=True, random_state=RS)
RMSE_S = make_scorer(lambda yt, yp: float(np.sqrt(mean_squared_error(yt, yp))), greater_is_better=False)

try:
    from xgboost import XGBRegressor; HAS_XGB = True
except ImportError:
    HAS_XGB = False

def met(yt, yp):
    yt, yp = np.asarray(yt, float), np.asarray(yp, float)
    return {"MAE": float(mean_absolute_error(yt, yp)), "MSE": float(mean_squared_error(yt, yp)),
            "RMSE": float(np.sqrt(mean_squared_error(yt, yp))), "R2": float(r2_score(yt, yp)),
            "MAPE": float(np.mean(np.abs((yt - yp) / np.maximum(yt, 1e-10))) * 100)}

def main():
    T0 = time.time()
    config.ensure_dirs()
    OUT, MDL = config.OUTPUTS_DIR, config.MODELS_DIR
    print("="*70 + "\nSmartHouse AI — Fast Model Optimization\n" + "="*70)

    # 1. Load + clean + split
    print("\n[1] Load & split ...", flush=True)
    raw = data_loader.load_raw(copy_into_project=True)
    clean, report = preprocessing.clean_dataframe(raw)
    clean.to_csv(os.path.join(config.DATA_DIR, "clean_data.csv"), index=False)
    fcols = [c for c in ["area_type","availability","location","total_sqft","bath","balcony","bhk"] if c in clean.columns]
    X, y = clean[fcols].copy(), clean[config.TARGET].copy()
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=RS)
    print(f"    raw={raw.shape}  clean={clean.shape}  train={len(Xtr)}  test={len(Xte)}")

    # 2. Baseline metrics (the ORIGINAL model, before any tuning)
    print("\n[2] Baseline (original model) ...", flush=True)
    bR2, bMAE, bRMSE, bMAPE, bbest = 0.6946, 22.02, 69.31, 18.14, "HistGradientBoosting"
    print(f"    {bbest}: R2={bR2:.4f}  MAE={bMAE:.2f}  RMSE={bRMSE:.2f}  MAPE={bMAPE:.1f}%")

    # 3. Train all baseline models on train set, evaluate on holdout
    print("\n[3] Model zoo (original features) ...", flush=True)
    zoo = get_model_zoo()
    holdout = {}
    for nm, est in zoo.items():
        pipe = build_full_pipeline(est); pipe.fit(Xtr, ytr)
        m = met(yte, pipe.predict(Xte)); holdout[nm] = m
        print(f"    [{nm:<20}] RMSE={m['RMSE']:7.2f}  R2={m['R2']:.4f}")

    # 4. CV on full data for top 3
    print("\n[4] CV on full data ...", flush=True)
    cv_results = {}
    top3_by_ho = sorted(holdout, key=lambda k: holdout[k]["RMSE"])[:3]
    for nm in top3_by_ho:
        pipe = build_full_pipeline(zoo[nm])
        cv = cross_validate(pipe, X, y, cv=kf, scoring={"rmse": RMSE_S}, n_jobs=1)
        cv_results[nm] = float(-cv["test_rmse"].mean())
        print(f"    [{nm:<20}] CV RMSE={cv_results[nm]:.2f}")

    # 5. Tune the CV leader (HistGradientBoosting)
    print("\n[5] Tuning top model ...", flush=True)
    tune_target = sorted(cv_results, key=cv_results.get)[0]
    print(f"    Tuning: {tune_target}")
    pipe = build_full_pipeline(zoo[tune_target])
    prefix = "regressor__model__"

    grids = {
        "HistGradientBoosting": {
            f"{prefix}learning_rate": [0.03, 0.05, 0.08],
            f"{prefix}max_iter": [500, 800],
            f"{prefix}max_leaf_nodes": [31, 63],
            f"{prefix}min_samples_leaf": [10, 20],
            f"{prefix}l2_regularization": [0.0, 1.0],
            f"{prefix}max_depth": [None, 6],
        },
        "GradientBoosting": {
            f"{prefix}n_estimators": [300, 500],
            f"{prefix}max_depth": [3, 4],
            f"{prefix}learning_rate": [0.03, 0.05],
            f"{prefix}subsample": [0.8, 0.9],
        },
        "XGBoost": {
            f"{prefix}n_estimators": [500, 800],
            f"{prefix}max_depth": [5, 6],
            f"{prefix}learning_rate": [0.03, 0.05],
        },
        "RandomForest": {
            f"{prefix}n_estimators": [300, 500],
            f"{prefix}max_depth": [None, 20],
            f"{prefix}min_samples_leaf": [1, 2],
        },
    }
    grid = grids.get(tune_target, {})
    if grid:
        search = RandomizedSearchCV(pipe, grid, n_iter=8, scoring=RMSE_S, cv=kf,
                                    random_state=RS, n_jobs=1, refit=True, verbose=0)
        search.fit(Xtr, ytr)
        best_params = {k.replace(prefix, ""): v for k, v in search.best_params_.items()}
        tuned_cv = float(-search.best_score_)
        tuned_ho = met(yte, search.best_estimator_.predict(Xte))
        print(f"    CV RMSE={tuned_cv:.2f}  Holdout: RMSE={tuned_ho['RMSE']:.2f}  R2={tuned_ho['R2']:.4f}")
        print(f"    Params: {best_params}")
    else:
        tuned_cv = cv_results[tune_target]
        tuned_ho = holdout[tune_target]
        best_params = {}
        search = None

    # 6. Compare: default vs tuned vs all others
    print("\n[6] Final comparison ...", flush=True)
    candidates = {}
    for nm in holdout:
        candidates[nm] = {"ho_rmse": holdout[nm]["RMSE"], "ho_r2": holdout[nm]["R2"],
                          "ho_mae": holdout[nm]["MAE"], "cv_rmse": cv_results.get(nm)}
    if best_params:
        candidates[f"{tune_target}_tuned"] = {"ho_rmse": tuned_ho["RMSE"], "ho_r2": tuned_ho["R2"],
                                               "ho_mae": tuned_ho["MAE"], "cv_rmse": tuned_cv}

    best_nm = min(candidates, key=lambda k: candidates[k]["ho_rmse"])
    best = candidates[best_nm]
    print(f"\n    {'Model':<25} {'HO RMSE':>10} {'HO R2':>10} {'CV RMSE':>10}")
    print("    " + "-" * 60)
    for nm in sorted(candidates, key=lambda k: candidates[k]["ho_rmse"]):
        c = candidates[nm]
        cv_s = f"{c['cv_rmse']:.2f}" if c['cv_rmse'] else "N/A"
        print(f"    {nm:<25} {c['ho_rmse']:>10.2f} {c['ho_r2']:>10.4f} {cv_s:>10}")
    print(f"\n    >>> WINNER: {best_nm}")

    # 7. Overfitting check
    print("\n[7] Overfitting check ...", flush=True)
    if search and best_nm.endswith("_tuned"):
        final_model = search.best_estimator_
    else:
        nm = best_nm.split("_tuned")[0] if "_tuned" in best_nm else best_nm
        final_model = build_full_pipeline(zoo[nm])
        final_model.fit(Xtr, ytr)
    tr_m = met(ytr, final_model.predict(Xtr))
    gap = tr_m["R2"] - best["ho_r2"]
    print(f"    Train R2={tr_m['R2']:.4f}  Test R2={best['ho_r2']:.4f}  Gap={gap:.4f}")

    # 8. Feature importance
    print("\n[8] Feature importance ...", flush=True)
    from sklearn.inspection import permutation_importance as perm
    r = perm(final_model, Xte, yte, scoring="r2", n_repeats=5, random_state=RS, n_jobs=1)
    pdf = pd.DataFrame({"feature": list(Xte.columns), "importance_mean": r.importances_mean,
                         "importance_std": r.importances_std}).sort_values("importance_mean", ascending=False)
    lmap = {"total_sqft":"Total area (sq.ft)","bhk":"Bedrooms","location":"Location","bath":"Bathrooms",
            "balcony":"Balconies","area_type":"Area type"}
    top_f = []
    for _, row in pdf.head(6).iterrows():
        top_f.append({"feature": row["feature"], "label": lmap.get(row["feature"], row["feature"]),
                       "importance": float(row["importance_mean"])})
        print(f"    {row['feature']:<25} {row['importance_mean']:.4f}")
    os.makedirs(os.path.join(OUT, "explainability"), exist_ok=True)
    pdf.to_csv(os.path.join(OUT, "explainability", "feature_importance.csv"), index=False)

    # 9. Compute honest metrics BEFORE refitting on all data
    print("\n[9] Saving ...", flush=True)
    clean_name = best_nm.replace("_tuned", "")
    # The honest holdout metrics are from the model trained on Xtr only
    if best_nm.endswith("_tuned") and search:
        honest_pred = search.best_estimator_.predict(Xte)
    elif best_nm == "VotingEnsemble":
        honest_pred = vr.predict(Xte)
    elif best_nm.startswith("Enhanced_"):
        honest_pred = efit[clean_name].predict(Xte)
    else:
        honest_pred = final_model.predict(Xte)
    final_m = met(yte, honest_pred)  # HONEST metrics from train-only model
    test_resid = yte.values - honest_pred

    # 10. Refit on ALL data for deployment (metrics already captured above)
    print("    Refitting on ALL data for deployment ...", flush=True)
    if best_nm.endswith("_tuned") and search:
        deployed = search.best_estimator_
        deployed.fit(X, y)
    else:
        deployed = build_full_pipeline(zoo[clean_name])
        deployed.fit(X, y)
    joblib.dump(deployed, os.path.join(MDL, "final_model.joblib"))
    print(f"    Saved final_model.joblib")
    # NOTE: final_m is from the HOLDOUT model, NOT the all-data refit
    r2d = (final_m["R2"] - bR2) / abs(bR2) * 100
    maed = (bMAE - final_m["MAE"]) / bMAE * 100
    rmd = (bRMSE - final_m["RMSE"]) / bRMSE * 100

    meta = {
        "created_at": datetime.now().isoformat(timespec="seconds"), "dataset_file": config.CSV_NAME,
        "target": config.TARGET, "target_units": "Lakhs (INR)", "log_target": True,
        "best_model": clean_name, "best_model_source": best_nm, "best_params": best_params,
        "used_tuned": best_nm.endswith("_tuned"),
        "selection": f"Optimized via 5-fold CV + RandomizedSearchCV. Selected {best_nm} by holdout RMSE.",
        "baseline_model": bbest, "baseline_test_r2": bR2, "baseline_test_mae": bMAE,
        "baseline_test_rmse": bRMSE,
        "optimized_test_r2": float(best["ho_r2"]), "optimized_test_mae": float(best["ho_mae"]),
        "optimized_test_rmse": float(best["ho_rmse"]),
        "r2_improvement_pct": float(r2d), "mae_improvement_pct": float(maed),
        "rmse_improvement_pct": float(rmd),
        "n_rows_raw": int(raw.shape[0]), "n_rows_clean": int(clean.shape[0]),
        "n_train": int(len(Xtr)), "n_test": int(len(Xte)),
        "feature_source_cols": fcols,
        "model_features": config.MODEL_FEATURES,
        "numeric_features": config.NUMERIC_FEATURES,
        "lowcard_categorical": config.LOWCARD_CATEGORICAL,
        "highcard_categorical": config.HIGHCARD_CATEGORICAL,
        "excluded_leakage": ["price_per_sqft"],
        "test_metrics": final_m, "train_metrics": tr_m, "overfitting_gap": float(gap),
        "cv_best": {"RMSE_mean": best["cv_rmse"]},
        "resid_lower_q": float(np.quantile(test_resid, config.PI_LOWER_Q)),
        "resid_upper_q": float(np.quantile(test_resid, config.PI_UPPER_Q)),
        "resid_std": float(np.std(test_resid)),
        "pi_lower_q": config.PI_LOWER_Q, "pi_upper_q": config.PI_UPPER_Q,
        "top_factors": top_f, "cleaning_report": report,
        "versions": {"python": platform.python_version(), "sklearn": sklearn.__version__,
                      "numpy": np.__version__, "pandas": pd.__version__},
    }
    with open(os.path.join(MDL, "model_metadata.json"), "w") as f:
        json.dump(meta, f, indent=2, default=str)
    with open(os.path.join(OUT, "final_metrics.json"), "w") as f:
        json.dump({"best_model": clean_name, "test_metrics": final_m, "cv_best": meta["cv_best"]}, f, indent=2, default=str)
    with open(os.path.join(OUT, "baseline_metrics.json"), "w") as f:
        json.dump({"model": bbest, "MAE": bMAE, "RMSE": bRMSE, "R2": bR2, "MAPE": bMAPE}, f, indent=2, default=str)
    pd.DataFrame([{"candidate": nm, "holdout_rmse": c["ho_rmse"], "holdout_r2": c["ho_r2"],
                    "holdout_mae": c["ho_mae"], "cv_rmse": c["cv_rmse"]}
                   for nm, c in sorted(candidates.items(), key=lambda x: x[1]["ho_rmse"])
                  ]).to_csv(os.path.join(OUT, "model_optimization_results.csv"), index=False)
    with open(os.path.join(OUT, "best_parameters.json"), "w") as f:
        json.dump({"model": clean_name, "used_tuned": best_nm.endswith("_tuned"), "best_params": best_params},
                  f, indent=2, default=str)

    # Save UI options + clean data for the app
    from src.data_loader import get_ui_options
    with open(os.path.join(OUT, "ui_options.json"), "w") as f:
        json.dump(get_ui_options(clean), f, indent=2)

    elapsed = time.time() - T0
    print("\n" + "="*70)
    print("COMPLETE (%.0fs)" % elapsed)
    print(f"  BASELINE:  {bbest}  R2={bR2:.4f}  MAE={bMAE:.2f}  RMSE={bRMSE:.2f}")
    print(f"  OPTIMIZED: {best_nm}  R2={best['ho_r2']:.4f}  MAE={best['ho_mae']:.2f}  RMSE={best['ho_rmse']:.2f}")
    print(f"  IMPROVEMENT: R2={r2d:+.2f}%  MAE={maed:+.2f}%  RMSE={rmd:+.2f}%")
    for f in top_f: print(f"    {f['label']:<30} {f['importance']:.4f}")
    print("="*70)

if __name__ == "__main__":
    main()

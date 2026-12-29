"""
config.py — Central configuration for SmartHouse AI.

All paths, schema constants, feature groupings, and business thresholds live
here so the rest of the codebase never hard-codes column names or magic numbers.
Values were derived from the ACTUAL inspection of the dataset
(Bengaluru house prices, delivered as Indian_House_Data.csv) — see
outputs/inspection_report.txt — not assumed.
"""
from __future__ import annotations
import os

# --------------------------------------------------------------------------- paths
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")
MODELS_DIR = os.path.join(ROOT, "models")
OUTPUTS_DIR = os.path.join(ROOT, "outputs")
EDA_DIR = os.path.join(OUTPUTS_DIR, "eda")
MODEL_CMP_DIR = os.path.join(OUTPUTS_DIR, "model_comparison")
CV_DIR = os.path.join(OUTPUTS_DIR, "cross_validation")
EXPLAIN_DIR = os.path.join(OUTPUTS_DIR, "explainability")

CSV_NAME = "Indian_House_Data.csv"
CSV_PATH = os.path.join(DATA_DIR, CSV_NAME)

MODEL_PATH = os.path.join(MODELS_DIR, "final_model.joblib")
METADATA_PATH = os.path.join(MODELS_DIR, "model_metadata.json")

MODEL_COMPARISON_CSV = os.path.join(OUTPUTS_DIR, "model_comparison.csv")
CV_RESULTS_CSV = os.path.join(OUTPUTS_DIR, "cross_validation_results.csv")
BEST_PARAMS_JSON = os.path.join(OUTPUTS_DIR, "best_parameters.json")
FINAL_METRICS_JSON = os.path.join(OUTPUTS_DIR, "final_metrics.json")
DATA_SUMMARY_JSON = os.path.join(OUTPUTS_DIR, "data_summary.json")
DATA_DICTIONARY_CSV = os.path.join(OUTPUTS_DIR, "data_dictionary.csv")
FEATURE_IMPORTANCE_CSV = os.path.join(EXPLAIN_DIR, "feature_importance.csv")

ALL_DIRS = [DATA_DIR, MODELS_DIR, OUTPUTS_DIR, EDA_DIR, MODEL_CMP_DIR, CV_DIR, EXPLAIN_DIR]


def ensure_dirs() -> None:
    for d in ALL_DIRS:
        os.makedirs(d, exist_ok=True)


# --------------------------------------------------------------------------- schema
# Target: property price in Indian Lakhs (1 Lakh = 100,000 INR; 100 Lakh = 1 Crore).
TARGET = "price"
# Price is heavily right-skewed (skew ~8.0); modelling log1p(price) is far more
# stable (skew ~0.86). The pipeline wraps the estimator in a
# TransformedTargetRegressor so predictions come back in original Lakhs.
LOG_TARGET = True

# Raw columns present in the source CSV.
RAW_INPUT_COLUMNS = ["area_type", "availability", "location", "size", "society",
                     "total_sqft", "bath", "balcony", "price"]

# Columns dropped before modelling and WHY (documented for the viva):
#  - society: 41% missing and 2,688 unique values -> mostly noise.
#  - size:    parsed into the numeric `bhk` feature, then dropped.
#  - price_per_sqft: == price / total_sqft -> leaks the target; used ONLY for
#    outlier cleaning and for display in Similar Properties, never as a feature.
DROP_COLS_DOC = {
    "society": "41% missing, 2,688 unique -> noise, dropped",
    "size": "text like '2 BHK' -> parsed into numeric `bhk`, then dropped",
    "price_per_sqft": "= price / total_sqft -> TARGET LEAKAGE, excluded from features",
}

# ----- feature groups fed to the model (AFTER feature engineering) -----
# Raw-ish numeric columns (parsed/cleaned).
BASE_NUMERIC = ["total_sqft", "bath", "balcony", "bhk"]
# Engineered numeric columns (created by FeatureEngineer).
ENGINEERED_NUMERIC = ["sqft_per_bhk", "bath_per_bhk", "bath_minus_bhk",
                      "total_rooms", "log_sqft", "is_ready"]
NUMERIC_FEATURES = BASE_NUMERIC + ENGINEERED_NUMERIC

# Low-cardinality categoricals -> one-hot encoded.
LOWCARD_CATEGORICAL = ["area_type"]
# High-cardinality categoricals -> target (mean) encoding with internal CV.
HIGHCARD_CATEGORICAL = ["location"]
CATEGORICAL_FEATURES = LOWCARD_CATEGORICAL + HIGHCARD_CATEGORICAL

MODEL_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES

# --------------------------------------------------------------------------- cleaning
# total_sqft may be a plain number, a range ("2100 - 2850"), or unit-suffixed
# ("34.46Sq. Meter"). These factors convert non-sqft units to square feet.
SQFT_UNIT_FACTORS = {
    "sq. meter": 10.7639, "sq.meter": 10.7639, "sq. yards": 9.0, "sq.yards": 9.0,
    "perch": 272.25, "acres": 43560.0, "cents": 435.6, "guntha": 1089.0,
    "grounds": 2400.0,
}
MIN_SQFT_PER_BHK = 300      # a bedroom smaller than 300 sqft is a data error
MAX_BATH_OVER_BHK = 2       # more than (bhk + 2) bathrooms is implausible
# Per-location price_per_sqft outlier removal keeps rows within +/- N std of the
# location mean (the standard cleaning step for this dataset). Documented as a
# cleaning decision that uses the target and is applied before the split.
PPS_STD_CLIP = 1.0

# --------------------------------------------------------------------------- modelling
RANDOM_STATE = 42
TEST_SIZE = 0.20
CV_FOLDS = 5
MODELING_SAMPLE_SIZE = None   # dataset is small (~13k) -> use all rows
PRIMARY_METRIC = "RMSE"       # rank models by RMSE (lower is better)

# --------------------------------------------------------------------------- investment
# discount_pct = (predicted - listing) / predicted * 100
#   positive => listed cheaper than the model's estimate (potential deal).
GOOD_DEAL_PCT = 10.0        # discount >= +10%  -> UNDERPRICED / GOOD DEAL
OVERPRICED_PCT = -10.0      # discount <= -10%  -> OVERPRICED
# (Between the two => FAIRLY PRICED.)

# Investment score (0-100) = clip(50 + SCORE_SLOPE * discount_pct, 0, 100),
# nudged toward 50 when the prediction is very uncertain.
SCORE_SLOPE = 2.0
SCORE_BANDS = [
    (80, 100, "Strong Potential"),
    (60, 79, "Good Potential"),
    (40, 59, "Neutral"),
    (20, 39, "Weak"),
    (0, 19, "Poor"),
]

# Prediction interval via empirical residual quantiles (conformal-style).
PI_LOWER_Q = 0.05
PI_UPPER_Q = 0.95

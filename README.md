# SmartHouse AI

SmartHouse AI is a Bengaluru-focused property intelligence product that estimates fair market value from real listing data, explains the model's main drivers, compares asking prices, and finds comparable properties.

## Live Demo

| Component | Live URL |
|---|---|
| Frontend (Vercel) | [Open the live application](https://smart-house-ai-property-intelligenc.vercel.app/) |
| Backend API (Render) | [Open the backend](https://smarthouse-ai-property-intelligence.onrender.com/) |
| API Health Check | [Check `/health`](https://smarthouse-ai-property-intelligence.onrender.com/health) |
| API Documentation | [Open `/docs`](https://smarthouse-ai-property-intelligence.onrender.com/docs) |

## Screenshots

| Overview | Dataset & EDA |
|---|---|
| ![Overview](screenshots/Overview.png) | ![Dataset & EDA](screenshots/Dataset%20%26%20EDA.png) |

| Model Performance | Price Predictor |
|---|---|
| ![Model Performance](screenshots/Model%20Performance.png) | ![Price Predictor](screenshots/Price%20Predictor.png) |

| Investment Analyzer | Similar Properties |
|---|---|
| ![Investment Analyzer](screenshots/Investment%20Analyzer.png) | ![Similar Properties](screenshots/Similiar%20Properties.png) |

| About the Model | Dark Mode |
|---|---|
| ![About the Model](screenshots/About%20the%20Model.png) | ![Dark Mode](screenshots/Dark%20Mode.png) |

## Features

- Model-backed Bengaluru property price prediction with an estimated range.
- Investment analysis with value gap, score, verdict, and model drivers.
- Similar-property search using the cleaned listing dataset.
- Dataset exploration, model comparison, cross-validation, and explainability views.
- Responsive React interface with light and dark themes.
- FastAPI endpoints that expose the same persisted model and generated artifacts used by the app.
- Production deployment with Vercel and Render.
- Dedicated `/health` and `/ready` endpoints for monitoring and deployment readiness.

## Project Structure

```text
SmartHouseAI/
│
├── frontend/                 # React + Vite frontend
├── backend/                  # Python / ML / FastAPI backend
├── dataset/                  # Source datasets
├── screenshots/              # UI screenshots used in this README
├── render.yaml               # Render deployment configuration
└── README.md
```

## Machine Learning Workflow

1. Load and clean the Bengaluru housing listings.
2. Parse area ranges and units, normalize BHK values, and remove invalid records and outliers.
3. Engineer property features and exclude `price_per_sqft` to avoid target leakage.
4. Train comparable regression models on `log1p(price)` through a shared preprocessing pipeline.
5. Select the best model using held-out metrics and cross-validation artifacts.
6. Persist the model, metadata, metrics, feature importance, and UI options for the API.
7. Serve predictions and investment analysis through FastAPI.
8. Present results through a responsive React application.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Lightweight health check |
| GET | `/ready` | Readiness probe |
| GET | `/api/health` | Legacy model health check |
| GET | `/api/summary` | Overview KPIs |
| GET | `/api/options` | Property form options |
| GET | `/api/eda` | Dataset and EDA data |
| GET | `/api/models` | Model metrics and comparisons |
| POST | `/api/predict` | Property price prediction |
| POST | `/api/investment-analysis` | Investment analysis |
| POST | `/api/similar-properties` | Comparable properties |

Interactive API documentation is available at `/docs` on the deployed backend.

## Quick Start

### Backend

```bash
cd backend
python -m venv .venv

# Windows
.venv\\Scripts\\activate

# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
python -u api/server.py
```

The API runs locally at:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The Vite development server runs at:

```text
http://127.0.0.1:5173
```

Create a production build with:

```bash
npm run build
```

For production, set:

```text
VITE_API_BASE_URL=https://smarthouse-ai-property-intelligence.onrender.com
```

## Deployment

| Component | Platform | Configuration |
|---|---|---|
| Frontend | Vercel | React + Vite |
| Backend | Render | FastAPI service defined in `render.yaml` |
| Health Check | Render / Uptime Monitor | `/health` |

### Backend - Render

The backend is deployed at:

[https://smarthouse-ai-property-intelligence.onrender.com/](https://smarthouse-ai-property-intelligence.onrender.com/)

Health endpoint:

[https://smarthouse-ai-property-intelligence.onrender.com/health](https://smarthouse-ai-property-intelligence.onrender.com/health)

Readiness endpoint:

[https://smarthouse-ai-property-intelligence.onrender.com/ready](https://smarthouse-ai-property-intelligence.onrender.com/ready)

The Render service installs `backend/requirements.txt`, starts the FastAPI application with Uvicorn, binds to `0.0.0.0`, and uses the platform-provided `$PORT`.

### Frontend - Vercel

The frontend is deployed at:

[https://smart-house-ai-property-intelligenc.vercel.app/](https://smart-house-ai-property-intelligenc.vercel.app/)

The production React application uses the Render backend through:

```text
VITE_API_BASE_URL=https://smarthouse-ai-property-intelligence.onrender.com
```

The Render backend should allow the production Vercel origin through its CORS configuration.

## Health Checks and Monitoring

### Liveness

```http
GET /health
```

Expected response:

```json
{
	"status": "ok",
	"service": "SmartHouse AI API"
}
```

### Readiness

```http
GET /ready
```

The readiness endpoint checks whether the backend is ready to serve predictions and returns `200` when ready or `503` when it is not.

### Uptime Monitoring URL

Use the following URL for external uptime monitoring:

```text
https://smarthouse-ai-property-intelligence.onrender.com/health
```

## Model Performance

| Metric | Value |
|---|---|
| Best Model | HistGradientBoosting |
| Test R² | 0.695 |
| Test MAE | ₹22.02 Lakh |

The current model artifact reports these held-out test metrics. The target is property price in Indian Lakhs, and the model learns on a log-transformed target before converting predictions back to Lakhs.

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, Tailwind CSS, Framer Motion, Recharts, Lucide React |
| Backend | Python, FastAPI, Uvicorn, Pandas, NumPy, scikit-learn, Joblib |
| Model | HistGradientBoosting with feature engineering, preprocessing, and persisted metadata |
| Deployment | Vercel + Render |

## Retraining

The training and evaluation scripts live in `backend/src/`.

The production model is trained and serialized with this pinned runtime:

| Package | Version |
|---|---|
| Python | 3.11.9 |
| NumPy | 1.26.4 |
| pandas | 2.2.3 |
| scikit-learn | 1.5.2 |
| joblib | 1.4.2 |
| XGBoost | 2.1.4 |

Create the same environment before retraining:

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python src/train_pipeline.py
```

Review the generated outputs in:

```text
backend/outputs/
```

after retraining before deploying a new model.

The persisted model is stored at:

```text
backend/models/final_model.joblib
```

## Project Notes / Limitations

- Predictions are estimates, not guaranteed sale prices or appraisals.
- The training data represents the Bengaluru market and should not be generalized to other cities without retraining.
- Historical listing data does not capture every macroeconomic, neighborhood, legal, or property-specific factor.
- The prediction interval communicates model uncertainty; it is not a formal valuation guarantee.
- Model performance depends on the quality and coverage of the available housing data.

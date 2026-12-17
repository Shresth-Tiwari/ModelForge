# ModelForge — One-Click ML Model Comparator

**Tagline: Upload. Train. Compare.**

ModelForge is a machine-learning model comparison platform with a **React frontend** and **FastAPI backend**. Users upload tabular data, choose classification or regression, select algorithms, and compare their results.

## Project identity

- **Name:** ModelForge
- **Tagline:** Upload. Train. Compare.
- **Type:** AutoML / model comparison platform
- **Frontend:** React + Vite
- **Backend:** FastAPI
- **ML:** Scikit-learn

## Home page specification

The home page should be a clean, responsive landing page with these sections:

1. **Navigation:** ModelForge logo, Home, Features, How It Works, About Us, Contact.
2. **Hero:** Heading “Build. Train. Compare.”, a short description, and a large, prominent **+ Upload Dataset** control.
3. **Upload area:** The plus control opens the file picker; also support drag-and-drop. Initially accept CSV and Excel (`.xlsx`) files. Show the maximum file size and accepted formats.
4. **How It Works:** Upload dataset → Select task, target and algorithms → Compare models.
5. **Features:** Dataset preview, classification and regression, multiple algorithms, metrics, charts, downloadable reports and optional model export.
6. **About Us:** Explain the purpose of ModelForge and who it helps. Display the project contact email.
7. **Footer:** Project name, navigation links, contact email and copyright.

### Suggested hero layout

```text
ModelForge                         Home  Features  How It Works  About Us

                    Build. Train. Compare.
          Compare machine-learning models on your own data.

                         ┌───────────────┐
                         │       +       │
                         │ Upload Dataset│
                         └───────────────┘
                    CSV and Excel supported
```

The plus button must trigger a real upload flow; it must not be decorative.

## About Us copy

> ModelForge is a machine-learning model comparison platform built to simplify experimentation with machine-learning algorithms. Users can upload datasets, select a prediction task, choose algorithms, and compare model performance using relevant evaluation metrics.
>
> Our goal is to make baseline model experimentation more accessible while encouraging sound practices such as appropriate preprocessing, fair evaluation, and reproducible experiments.
>
> **Contact:** YOUR_EMAIL@example.com

**Email placeholder:** You have not provided the email address to display. Replace `YOUR_EMAIL@example.com` with your actual project contact email before publishing. Do not publish the placeholder.

## Base URLs (local development)

| Service | Base URL | Purpose |
|---|---|---|
| React website | `http://localhost:5173` | User-facing home page |
| FastAPI backend | `http://localhost:8000` | REST API |
| Swagger UI | `http://localhost:8000/docs` | Interactive API docs |
| ReDoc | `http://localhost:8000/redoc` | Alternative API docs |
| Health check | `http://localhost:8000/health` | Backend status |

The React app is the website home page. The FastAPI base URL is the API server, not the website's home page. These are local development URLs, not deployed public URLs.

Frontend `.env`:

```env
VITE_API_BASE_URL=http://localhost:8000
```

Backend environment example:

```env
FRONTEND_ORIGIN=http://localhost:5173
MAX_UPLOAD_SIZE_MB=25
```

Make upload limits configurable. The 25 MB value is only an initial example.

## Technology stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React | Pages, upload flow, results dashboard |
| Frontend tooling | Vite | Development and build |
| Styling | CSS or Tailwind CSS | Responsive UI |
| Backend | FastAPI | REST API |
| Validation | Pydantic | Request/response validation |
| Data | Pandas, NumPy | Dataset processing |
| ML | Scikit-learn | Preprocessing, training, evaluation |
| Excel | OpenPyXL | `.xlsx` support |
| Model persistence | Joblib | Save fitted pipelines |
| Charts | Recharts or Plotly | Results visualization |
| Testing | Pytest | Automated tests |
| Database (later) | PostgreSQL | Users and experiment history |

Start without authentication or a database. Add those after the core upload-to-comparison workflow works.

## Architecture

```text
React Frontend
      |
      | upload dataset / call API
      v
FastAPI Backend
      |
      v
File validation and dataset loading
      |
      v
Dataset preview and inspection
      |
      v
Task + target + algorithm selection
      |
      v
Preprocessing pipeline
      |
      v
Train/test split
      |
      v
Train and evaluate selected models
      |
      +--------------------+
      |                    |
      v                    v
Comparison results     Model export
      |
      v
React results dashboard
```

Use the same train/test split and evaluation procedure for all selected algorithms.

## Proposed API endpoints

Use `/api/v1` as the API prefix.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Backend health |
| POST | `/api/v1/datasets/upload` | Upload CSV or Excel |
| GET | `/api/v1/datasets/{dataset_id}` | Dataset information |
| GET | `/api/v1/datasets/{dataset_id}/preview` | Preview rows |
| POST | `/api/v1/experiments` | Start model comparison |
| GET | `/api/v1/experiments/{experiment_id}` | Experiment status/results |
| GET | `/api/v1/experiments/{experiment_id}/report` | Download report |
| GET | `/api/v1/experiments/{experiment_id}/models/{model_id}` | Download model |

These are proposed routes; implement and document them as development progresses.

### Example experiment request

```json
{
  "dataset_id": "dataset_123",
  "task": "classification",
  "target_column": "Purchased",
  "algorithms": ["logistic_regression", "knn", "random_forest"],
  "test_size": 0.2,
  "random_state": 42
}
```

### Example response (illustrative values only)

```json
{
  "experiment_id": "experiment_123",
  "task": "classification",
  "results": [
    {
      "algorithm": "Logistic Regression",
      "accuracy": 0.87,
      "precision": 0.85,
      "recall": 0.88,
      "f1_score": 0.86
    },
    {
      "algorithm": "KNN",
      "accuracy": 0.82,
      "precision": 0.80,
      "recall": 0.83,
      "f1_score": 0.81
    }
  ]
}
```

## Algorithms

### Classification
- Logistic Regression
- K-Nearest Neighbors (KNN)
- Decision Tree Classifier
- Random Forest Classifier
- Support Vector Machine (SVM)
- Naive Bayes
- Gradient Boosting Classifier

### Regression
- Linear Regression
- Ridge Regression
- Lasso Regression
- K-Nearest Neighbors Regressor
- Decision Tree Regressor
- Random Forest Regressor
- Support Vector Regressor (SVR)
- Gradient Boosting Regressor

Only show algorithms compatible with the selected task.

## Evaluation metrics

**Classification:** Accuracy, precision, recall, F1-score, ROC-AUC when applicable, and confusion matrix. State the averaging method for multiclass precision/recall/F1. Accuracy alone can mislead on imbalanced data.

**Regression:** R², Mean Absolute Error (MAE), and Root Mean Squared Error (RMSE). Do not call regression metrics “accuracy.” Higher R² is generally better; lower MAE/RMSE is generally better.

## Suggested repository structure

```text
modelforge/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── routes/
│   │   │   ├── health.py
│   │   │   ├── datasets.py
│   │   │   └── experiments.py
│   │   ├── schemas/
│   │   │   ├── dataset.py
│   │   │   └── experiment.py
│   │   ├── services/
│   │   │   ├── data_loader.py
│   │   │   ├── validation.py
│   │   │   ├── preprocessing.py
│   │   │   ├── model_registry.py
│   │   │   ├── trainer.py
│   │   │   └── evaluator.py
│   │   └── core/config.py
│   ├── tests/
│   ├── uploads/
│   ├── models/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── .env.example
├── .gitignore
└── README.md
```

Do not commit uploaded datasets, private data, model binaries, secrets, or virtual environments.

## Installation and local run

Prerequisites: Python 3.10+, Node.js LTS, npm, and Git.

Clone the repository:

```bash
git clone <your-repository-url>
cd modelforge
```

### Backend

```bash
cd backend
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install fastapi uvicorn python-multipart pandas numpy scikit-learn openpyxl joblib pydantic pytest
```

Run:

```bash
uvicorn app.main:app --reload
```

Backend: `http://localhost:8000`  
Swagger: `http://localhost:8000/docs`

### Frontend

In a second terminal:

```bash
cd frontend
npm install
```

Create `frontend/.env`:

```env
VITE_API_BASE_URL=http://localhost:8000
```

Run:

```bash
npm run dev
```

Frontend: `http://localhost:5173`

## Development roadmap

### Phase 1 — Backend foundation
- FastAPI app and health endpoint.
- CSV and Excel upload.
- File validation.
- Dataset preview and data-quality summary.

### Phase 2 — ML engine
- Classification/regression task selection.
- Algorithm registry.
- Preprocessing using `ColumnTransformer` and `Pipeline`.
- Model training and task-appropriate metrics.

### Phase 3 — React frontend
- Navigation and home page.
- Large plus upload control and drag-and-drop.
- Dataset preview and target selection.
- Task and algorithm selection.
- Comparison table and charts.

### Phase 4 — Results and export
- Experiment result retrieval.
- Report download and model export.
- Cross-validation.
- Training-time comparison.

### Phase 5 — Production improvements
- PostgreSQL experiment history.
- Authentication if needed.
- Background jobs for long-running training.
- Secure temporary file storage and cleanup.
- Separate frontend/backend deployment.

## ML engineering and security requirements

1. Use the same train/test split for all selected models.
2. Fit imputers, encoders, scalers, and transformations on training data only.
3. Use Scikit-learn pipelines to prevent preprocessing leakage.
4. Never include the target column among input features.
5. Use stratified splitting for classification where appropriate.
6. Warn when classes have too few examples.
7. Do not rank imbalanced classification datasets by accuracy alone.
8. Report regression metrics instead of classification accuracy.
9. Catch individual model failures and show useful explanations.
10. Add cross-validation to reduce dependence on one random split.
11. Record random seeds and experiment settings.
12. Treat uploads as untrusted: enforce size limits, validate file types, generate server-side filenames, and clean temporary files.
13. Never deserialize untrusted model files.

## Future enhancements

- Hyperparameter tuning
- Cross-validation comparison
- Feature importance and SHAP explainability
- Class-imbalance handling
- Experiment history
- Predictions on new data using exported models
- User authentication
- PostgreSQL integration
- Background training jobs
- Cloud deployment

Build the core workflow before adding these extras.

## Current project status

**Status: Planning and architecture**

| Component | Status |
|---|---|
| Project structure | Planned |
| FastAPI backend | Not implemented |
| React frontend | Not implemented |
| Dataset upload | Not implemented |
| ML training engine | Not implemented |
| Model comparison | Not implemented |
| Reports and exports | Not implemented |
| Deployment | Not implemented |

Update this table as features are completed.

## Contact

- **Project:** ModelForge
- **Tagline:** Upload. Train. Compare.
- **Email:** YOUR_EMAIL@example.com

Replace the placeholder with your real project email before publishing.

## Disclaimer

ModelForge is an educational and experimental platform. Performance depends on dataset quality, target definition, preprocessing, data splitting, metrics, and model configuration. A high test score does not guarantee good performance on unseen real-world data.

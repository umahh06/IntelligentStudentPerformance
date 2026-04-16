# Intelligent Student Performance Prediction System (FastAPI Backend)

This backend provides:
- JWT-based authentication (`register`, `login`, `me`)
- Student performance prediction using a TensorFlow/Keras `.h5` ANN model
- Service-oriented student performance prediction using a scikit-learn pipeline (`.pkl`)
- Input preprocessing with Pandas, NumPy, and Scikit-learn
- MongoDB persistence for users and prediction history
- Swagger docs at `/docs`

## Project Structure

```text
Backend/
├── main.py
├── requirements.txt
├── .env.example
├── README.md
├── database/
│   ├── __init__.py
│   └── mongodb.py
├── models/
│   ├── __init__.py
│   ├── model_service.py
│   └── artifacts/
│       └── .gitkeep
├── routes/
│   ├── __init__.py
│   ├── auth.py
│   ├── prediction.py
│   └── test.py
├── schemas/
│   ├── __init__.py
│   ├── auth.py
│   ├── prediction.py
│   └── student.py
├── utils/
│   ├── __init__.py
│   ├── config.py
│   ├── exception_handlers.py
│   ├── preprocessing.py
│   ├── security.py
│   └── train_model.py
└── sample_data/
    └── student_performance_sample.csv
```

## API Endpoints

Base prefix: `/api`

- `POST /api/auth/register`
- `POST /api/auth/login` (OAuth2 form data: `username`, `password`)
- `GET /api/auth/me` (Bearer token required)
- `POST /api/predict/` (Bearer token required)
- `POST /api/predict-student-performance` (Bearer token required, scikit-learn service)
- `GET /api/predict/history` (Bearer token required)
- `GET /api/test/ping`
- `POST /api/test/echo-student`

## Sample Student Payload

```json
{
  "attendance": 89.5,
  "study_hours": 3.8,
  "previous_marks": 78,
  "assignment_score": 81,
  "behavior": "good"
}
```

Missing values are supported (`null`) and handled by the preprocessing pipeline using imputers.

## Sample Dataset Format

`sample_data/student_performance_sample.csv` uses:

```csv
attendance,study_hours,previous_marks,assignment_score,behavior,final_score
95,5.5,88,92,good,91
74,,63,65,average,63
,2.4,59,61,average,60
```

## Run Instructions

1. Open terminal in `Backend`.
2. Create and activate virtual environment:
   - Windows PowerShell:
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Create `.env` from template:
   ```powershell
   Copy-Item .env.example .env
   ```
5. Ensure MongoDB is running (`mongodb://localhost:27017` by default).
6. Train and save model artifacts (`.h5` + preprocessor):
   ```powershell
   python utils/train_model.py
   ```
7. Train and save the scikit-learn model artifact (`.pkl`):
   ```powershell
   python -m ml.train --source csv
   ```
8. Optional local prediction smoke test:
   ```powershell
   python -m ml.predict --attendance 85 --internal-marks 78 --study-hours 3.5 --previous-scores 74
   ```
9. Start FastAPI server:
   - Recommended on Windows:
     ```powershell
     .\start-dev.ps1
     ```
   - Check whether it is already running:
     ```powershell
     .\status-dev.ps1
     ```
   - Stop the running backend cleanly:
     ```powershell
     .\stop-dev.ps1
     ```
   - Direct Uvicorn command:
     ```powershell
     uvicorn main:app --reload
     ```
     Use this only when you intentionally want the raw Uvicorn process. It does not protect you from starting a second server on the same port.
10. If port `8000` is already busy:
   - `.\start-dev.ps1` will detect an already-running healthy backend and reuse it.
   - Use `.\start-dev.ps1 -ForceRestart` to stop a stale process and restart on `8000`.
   - Use `.\status-dev.ps1` before starting if you are unsure whether the backend is already up.
   - Use `.\stop-dev.ps1` when you want to stop the current backend before starting it again.
   - Use `.\start-dev.ps1 -Port 8001` if you intentionally want a second instance.
11. Open Swagger UI:
   - `http://127.0.0.1:8000/docs`

## Swagger Test Flow

1. Call `POST /api/auth/register`.
2. Call `POST /api/auth/login` and copy `access_token`.
3. Click **Authorize** in `/docs` and paste `Bearer <token>`.
4. Call `POST /api/predict/`.
5. Call `GET /api/predict/history` to verify stored prediction history.

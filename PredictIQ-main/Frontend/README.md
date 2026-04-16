# Intelligent Student Performance Prediction System - Frontend

Modern React.js frontend for a FastAPI-powered student performance prediction platform.

## Tech Stack

- React (functional components + hooks)
- React Router
- Axios (API integration)
- Recharts (charts)
- Custom responsive CSS
- Vite

## Project Structure

```text
Frontend/
  index.html
  package.json
  .env.example
  src/
    main.jsx
    App.jsx
    index.css
    api/
      client.js
      authApi.js
      predictionApi.js
    context/
      AuthContext.jsx
    components/
      AuthCard.jsx
      Layout.jsx
      ProtectedRoute.jsx
      LoadingSpinner.jsx
      StatCard.jsx
      RiskBadge.jsx
      ChartsSection.jsx
    pages/
      LoginPage.jsx
      RegisterPage.jsx
      DashboardPage.jsx
      StudentFormPage.jsx
      PredictionResultPage.jsx
      HistoryPage.jsx
```

## Setup & Run

1. Install dependencies:

```bash
npm install
```

2. Configure environment:

```bash
cp .env.example .env
```

`VITE_API_BASE_URL` should point to your FastAPI server (default: `http://127.0.0.1:8000`).

3. Start development server:

```bash
npm run dev
```

4. Open app:

`http://localhost:5173`

## FastAPI API Endpoints Expected

- `POST /auth/login`
- `POST /auth/register`
- `GET /dashboard/summary`
- `GET /dashboard/trends`
- `POST /predict`
- `GET /predictions/history`

You can adapt endpoint paths in `src/api/*.js` if your backend uses different URLs.

## Axios Integration Example

`src/api/client.js`:

```js
import axios from "axios";

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000",
  headers: { "Content-Type": "application/json" },
});

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});
```

Prediction API usage example (`src/pages/StudentFormPage.jsx`):

```js
const payload = {
  attendance: Number(form.attendance),
  study_hours: Number(form.study_hours),
  previous_marks: Number(form.previous_marks),
  assignment_score: Number(form.assignment_score),
  behavior: form.behavior,
};

const result = await createPrediction(payload);
```

## Implemented Features

- Login + Register pages with loading/error states
- Protected routes
- Dashboard with:
  - Welcome message
  - Summary cards
  - Performance trend chart
  - Comparison chart
  - Risk distribution chart
- Student input form with required fields + behavior dropdown
- Prediction result page with score, risk level color badge, and recommendation
- Prediction history table page
- Responsive and modern UI

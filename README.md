# Personal Finance Assistant

A full-stack web application for personal finance management with smart insights, ML-based fraud detection, and credit score prediction.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)
![React](https://img.shields.io/badge/React-18-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

## Features

### Core Finance
- **Dashboard** — Balance, income, expenses, savings with Chart.js visualizations
- **Transaction Management** — Full CRUD with 8 categories (Food, Travel, Shopping, Bills, Entertainment, Healthcare, Salary, Others)
- **Reports** — Monthly reports with smart recommendations and PDF export

### Smart Finance
- **Expense Analyzer** — Spending habit analysis, health score (0-100), savings suggestions
- **Budget Planner** — Personalized monthly budget, emergency fund, investment allocation
- **Financial Advisor** — Contextual chat using your real transaction data

### Machine Learning
- **Fraud Detection** — Random Forest classifier (amount, merchant, location, time, device, type)
- **Credit Score Predictor** — Gradient Boosting regression model

### Platform
- **JWT Authentication** — Secure register/login
- **Admin Panel** — Users, transactions, health scores, fraud alerts
- **Response Evaluation** — Rate assistant responses (accuracy, helpfulness, correctness)
- **Logging** — All prompts/responses stored with timestamps and ratings

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point
│   │   ├── config.py            # Environment settings
│   │   ├── database/            # SQLAlchemy models & connection
│   │   ├── models/              # Pydantic schemas
│   │   ├── routes/              # API route handlers
│   │   ├── services/            # Business logic
│   │   ├── repositories/        # Data access layer
│   │   └── utils/               # Security, PDF, dependencies
│   ├── ml_models/               # ML training scripts & saved models
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── contexts/
│   └── package.json
├── database/                    # SQLite DB (auto-created)
└── README.md
```

## Installation

### Prerequisites
- Python 3.10+
- Node.js 18+
- ChatGPT-compatible or Google LLM API key

### Backend Setup

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
copy .env.example .env   # Windows
# cp .env.example .env   # macOS/Linux

uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

App: http://localhost:5173

## API Configuration

### ChatGPT-compatible provider
```env
LLM_PROVIDER=chatgpt
CHAT_API_KEY=sk-your-key-here
CHAT_MODEL=gpt-4o-mini
```

### Google provider
```env
LLM_PROVIDER=google
GOOGLE_API_KEY=your-google-key
GOOGLE_MODEL=gemini-1.5-flash
```

### Default Admin Account
```
Email: admin@finance.com
Password: admin123
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login, get JWT token |
| GET | `/api/dashboard/` | Dashboard statistics |
| GET/POST/PUT/DELETE | `/api/transactions/` | Transaction CRUD |
| POST | `/api/insights/analyze-expenses` | Expense analysis |
| POST | `/api/insights/budget-planner` | Budget planning |
| POST | `/api/insights/advisor` | Financial advisor chat |
| POST | `/api/fraud/check` | Fraud detection |
| POST | `/api/credit/predict` | Credit score prediction |
| POST | `/api/reports/monthly` | Generate monthly report |
| POST | `/api/reports/export-pdf` | Export report as PDF |
| POST | `/api/evaluation/rate` | Rate assistant response |
| GET | `/api/evaluation/stats` | Evaluation metrics |
| GET | `/api/admin/stats` | Admin dashboard stats |

## Architecture

- **Clean Architecture** — Routes → Services → Repositories → Database
- **Repository Pattern** — Data access abstraction
- **Pydantic** — Request/response validation
- **SQLAlchemy ORM** — Database models and queries
- **JWT** — Stateless authentication

## Future Improvements

- Bank account integration via Plaid/Yodlee
- Real-time transaction notifications
- Multi-currency support
- Mobile app (React Native)
- PostgreSQL for production deployment
- Docker containerization

## License

MIT License

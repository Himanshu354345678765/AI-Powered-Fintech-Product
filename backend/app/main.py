"""FastAPI application entry point."""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database.connection import init_db
from app.repositories.base_repository import UserRepository
from app.routes import admin, auth, credit, dashboard, evaluation, fraud, insights, reports, transactions
from app.utils.security import hash_password
from app.database.connection import SessionLocal

settings = get_settings()


def seed_admin():
    """Create default admin user if it doesn't exist."""
    db = SessionLocal()
    try:
        repo = UserRepository(db)
        if not repo.get_by_email(settings.admin_email):
            repo.create(
                email=settings.admin_email,
                full_name="Admin",
                hashed_password=hash_password(settings.admin_password),
                is_admin=True,
            )
    finally:
        db.close()


def train_ml_models():
    """Train ML models on startup if they don't exist."""
    from app.services.fraud_service import train_fraud_model
    from app.services.credit_service import train_credit_model
    from pathlib import Path

    model_dir = Path(__file__).resolve().parent.parent / "ml_models" / "saved"
    if not (model_dir / "fraud_model.joblib").exists():
        train_fraud_model()
    if not (model_dir / "credit_model.joblib").exists():
        train_credit_model()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: init DB, seed admin, train ML models."""
    os.makedirs("database", exist_ok=True)
    init_db()
    seed_admin()
    train_ml_models()
    yield


app = FastAPI(
    title=settings.app_name,
    description="Personal Finance Assistant API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(transactions.router)
app.include_router(dashboard.router)
app.include_router(insights.router)
app.include_router(fraud.router)
app.include_router(credit.router)
app.include_router(reports.router)
app.include_router(admin.router)
app.include_router(evaluation.router)


@app.get("/")
def root():
    """Health check endpoint."""
    return {"message": "Personal Finance Assistant API", "version": "1.0.0", "status": "running"}


@app.get("/api/health")
def health():
    return {"status": "healthy"}

"""Pydantic schemas for request/response validation."""

from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field


# ── Enums ──────────────────────────────────────────────────────────────────────

class TransactionCategory(str, Enum):
    FOOD = "Food"
    TRAVEL = "Travel"
    SHOPPING = "Shopping"
    BILLS = "Bills"
    ENTERTAINMENT = "Entertainment"
    HEALTHCARE = "Healthcare"
    SALARY = "Salary"
    OTHERS = "Others"


class TransactionType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"


# ── Auth ───────────────────────────────────────────────────────────────────────

class UserRegister(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=255)
    password: str = Field(..., min_length=6)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    is_admin: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ── Transactions ───────────────────────────────────────────────────────────────

class TransactionCreate(BaseModel):
    amount: float = Field(..., gt=0)
    category: TransactionCategory
    description: str = ""
    transaction_type: TransactionType
    date: Optional[datetime] = None


class TransactionUpdate(BaseModel):
    amount: Optional[float] = Field(None, gt=0)
    category: Optional[TransactionCategory] = None
    description: Optional[str] = None
    transaction_type: Optional[TransactionType] = None
    date: Optional[datetime] = None


class TransactionResponse(BaseModel):
    id: int
    user_id: int
    amount: float
    category: str
    description: str
    transaction_type: str
    date: datetime
    created_at: datetime

    class Config:
        from_attributes = True


# ── Dashboard ──────────────────────────────────────────────────────────────────

class CategoryBreakdown(BaseModel):
    category: str
    total: float
    count: int


class DashboardStats(BaseModel):
    current_balance: float
    monthly_income: float
    monthly_expenses: float
    savings: float
    category_breakdown: List[CategoryBreakdown]
    monthly_trend: List[dict]


# ── Smart Finance ──────────────────────────────────────────────────────────────

class ExpenseAnalyzerRequest(BaseModel):
    expenses: str = Field(..., description="Free-text description of recent expenses")


class ExpenseAnalyzerResponse(BaseModel):
    analysis: str
    health_score: int = Field(..., ge=0, le=100)
    unnecessary_expenses: List[str]
    savings_suggestions: List[str]
    risky_patterns: List[str]
    log_id: int


class BudgetPlannerRequest(BaseModel):
    income: float = Field(..., gt=0)
    financial_goals: str
    fixed_expenses: str


class BudgetPlannerResponse(BaseModel):
    monthly_budget: dict
    savings_plan: str
    emergency_fund: str
    investment_percentage: float
    daily_spending_limit: float
    full_plan: str
    log_id: int


class AdvisorChatRequest(BaseModel):
    message: str = Field(..., min_length=1)


class AdvisorChatResponse(BaseModel):
    reply: str
    log_id: int


# ── Fraud Detection ────────────────────────────────────────────────────────────

class FraudCheckRequest(BaseModel):
    amount: float
    merchant: str
    location: str
    time: str  # e.g. "14:30" or "02:30 AM"
    device: str
    transaction_type: str


class FraudCheckResponse(BaseModel):
    prediction: str  # Safe | Suspicious
    confidence: float
    risk_factors: List[str]


# ── Credit Score ─────────────────────────────────────────────────────────────────

class CreditScoreRequest(BaseModel):
    income: float = Field(..., gt=0)
    loan_amount: float = Field(..., ge=0)
    existing_debt: float = Field(..., ge=0)
    emi: float = Field(..., ge=0)
    credit_history: str  # excellent | good | fair | poor


class CreditScoreResponse(BaseModel):
    estimated_score: int
    rating: str  # Excellent | Good | Fair | Poor
    factors: List[str]
    recommendations: List[str]


# ── Response Evaluation ────────────────────────────────────────────────────────

class InsightRatingRequest(BaseModel):
    log_id: int
    rating_accuracy: int = Field(..., ge=1, le=5)
    rating_helpfulness: int = Field(..., ge=1, le=5)
    rating_correctness: int = Field(..., ge=1, le=5)
    is_hallucination: bool = False


class InsightLogResponse(BaseModel):
    id: int
    user_id: int
    module: str
    prompt: str
    response: str
    rating_accuracy: Optional[int]
    rating_helpfulness: Optional[int]
    rating_correctness: Optional[int]
    is_hallucination: bool
    created_at: datetime

    class Config:
        from_attributes = True


class EvaluationStats(BaseModel):
    total_responses: int
    average_accuracy: float
    average_helpfulness: float
    average_correctness: float
    hallucination_rate: float
    incorrect_responses: int
    overall_score: float


# ── Admin ──────────────────────────────────────────────────────────────────────

class AdminStats(BaseModel):
    total_users: int
    total_transactions: int
    average_health_score: float
    fraud_alerts: int
    total_insight_responses: int


# ── Reports ────────────────────────────────────────────────────────────────────

class ReportRequest(BaseModel):
    month: int = Field(..., ge=1, le=12)
    year: int = Field(..., ge=2020, le=2030)

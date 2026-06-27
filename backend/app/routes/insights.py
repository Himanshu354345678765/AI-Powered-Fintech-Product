"""Smart finance feature routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import User
from app.models.schemas import (
    AdvisorChatRequest,
    AdvisorChatResponse,
    BudgetPlannerRequest,
    BudgetPlannerResponse,
    ExpenseAnalyzerRequest,
    ExpenseAnalyzerResponse,
)
from app.services.finance_insights_service import FinanceInsightsService
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/api/insights", tags=["Smart Finance"])


@router.post("/analyze-expenses", response_model=ExpenseAnalyzerResponse)
async def analyze_expenses(
    data: ExpenseAnalyzerRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Analyze spending habits and return financial health score."""
    return await FinanceInsightsService(db).analyze_expenses(current_user, data)


@router.post("/budget-planner", response_model=BudgetPlannerResponse)
async def budget_planner(
    data: BudgetPlannerRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Generate a personalized monthly budget plan."""
    return await FinanceInsightsService(db).plan_budget(current_user, data)


@router.post("/advisor", response_model=AdvisorChatResponse)
async def financial_advisor(
    data: AdvisorChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Chat with the smart financial advisor."""
    return await FinanceInsightsService(db).chat_advisor(current_user, data)

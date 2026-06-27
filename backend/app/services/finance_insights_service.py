"""Smart finance features: analyzer, budget planner, advisor."""

from datetime import datetime

from sqlalchemy.orm import Session

from app.database.models import User
from app.models.schemas import (
    AdvisorChatRequest,
    AdvisorChatResponse,
    BudgetPlannerRequest,
    BudgetPlannerResponse,
    ExpenseAnalyzerRequest,
    ExpenseAnalyzerResponse,
)
from app.repositories.base_repository import InsightLogRepository, TransactionRepository
from app.services.llm_service import LLMService


class FinanceInsightsService:
    """Orchestrates smart finance features with user financial context."""

    def __init__(self, db: Session):
        self.db = db
        self.llm = LLMService()
        self.log_repo = InsightLogRepository(db)
        self.tx_repo = TransactionRepository(db)

    def _get_user_context(self, user: User) -> str:
        """Build a financial context string from the user's transaction history."""
        now = datetime.utcnow()
        stats = self.tx_repo.get_monthly_stats(user.id, now.month, now.year)
        balance = self.tx_repo.get_total_balance(user.id)
        categories = self.tx_repo.get_category_breakdown(user.id, now.month, now.year)
        cat_str = ", ".join(f"{c['category']}: ${c['total']:.2f}" for c in categories)
        return (
            f"User: {user.full_name}\n"
            f"Current Balance: ${balance:.2f}\n"
            f"This Month Income: ${stats['income']:.2f}\n"
            f"This Month Expenses: ${stats['expenses']:.2f}\n"
            f"Savings: ${stats['income'] - stats['expenses']:.2f}\n"
            f"Category Breakdown: {cat_str or 'No expenses yet'}"
        )

    async def analyze_expenses(self, user: User, data: ExpenseAnalyzerRequest) -> ExpenseAnalyzerResponse:
        """Analyze spending habits and return health score + suggestions."""
        context = self._get_user_context(user)
        system = (
            "You are an expert personal finance analyst. Analyze the user's spending "
            "and respond ONLY with valid JSON in this exact format:\n"
            '{"analysis": "...", "health_score": 85, "unnecessary_expenses": ["..."], '
            '"savings_suggestions": ["..."], "risky_patterns": ["..."]}'
        )
        prompt = f"User Financial Context:\n{context}\n\nExpenses to analyze:\n{data.expenses}"
        raw = await self.llm.generate(system, prompt)
        parsed = self.llm.extract_json(raw)

        if parsed:
            analysis = parsed.get("analysis", raw)
            health_score = int(parsed.get("health_score", 75))
            unnecessary = parsed.get("unnecessary_expenses", [])
            savings = parsed.get("savings_suggestions", [])
            risky = parsed.get("risky_patterns", [])
        else:
            analysis = raw
            health_score = self.llm.extract_health_score(raw)
            unnecessary, savings, risky = [], [], []

        log = self.log_repo.create(user.id, "expense_analyzer", prompt, raw)
        return ExpenseAnalyzerResponse(
            analysis=analysis,
            health_score=min(100, max(0, health_score)),
            unnecessary_expenses=unnecessary,
            savings_suggestions=savings,
            risky_patterns=risky,
            log_id=log.id,
        )

    async def plan_budget(self, user: User, data: BudgetPlannerRequest) -> BudgetPlannerResponse:
        """Generate a personalized monthly budget plan."""
        context = self._get_user_context(user)
        system = (
            "You are an expert financial planner. Create a detailed budget plan "
            "and respond ONLY with valid JSON:\n"
            '{"monthly_budget": {"Food": 500, "Travel": 200, ...}, '
            '"savings_plan": "...", "emergency_fund": "...", '
            '"investment_percentage": 15, "daily_spending_limit": 50, "full_plan": "..."}'
        )
        prompt = (
            f"User Context:\n{context}\n\n"
            f"Monthly Income: ${data.income:.2f}\n"
            f"Financial Goals: {data.financial_goals}\n"
            f"Fixed Expenses: {data.fixed_expenses}"
        )
        raw = await self.llm.generate(system, prompt)
        parsed = self.llm.extract_json(raw)

        if parsed:
            monthly_budget = parsed.get("monthly_budget", {})
            savings_plan = parsed.get("savings_plan", "")
            emergency_fund = parsed.get("emergency_fund", "")
            investment_pct = float(parsed.get("investment_percentage", 10))
            daily_limit = float(parsed.get("daily_spending_limit", 50))
            full_plan = parsed.get("full_plan", raw)
        else:
            monthly_budget = {}
            savings_plan = emergency_fund = full_plan = raw
            investment_pct, daily_limit = 10.0, 50.0

        log = self.log_repo.create(user.id, "budget_planner", prompt, raw)
        return BudgetPlannerResponse(
            monthly_budget=monthly_budget,
            savings_plan=savings_plan,
            emergency_fund=emergency_fund,
            investment_percentage=investment_pct,
            daily_spending_limit=daily_limit,
            full_plan=full_plan,
            log_id=log.id,
        )

    async def chat_advisor(self, user: User, data: AdvisorChatRequest) -> AdvisorChatResponse:
        """Contextual financial advisor chat."""
        context = self._get_user_context(user)
        system = (
            "You are a friendly, knowledgeable personal financial advisor. "
            "Use the user's actual financial data to give specific, actionable advice. "
            "Be concise but thorough. Always reference their actual numbers when relevant."
        )
        prompt = f"User Financial Data:\n{context}\n\nUser Question: {data.message}"
        reply = await self.llm.generate(system, prompt)
        log = self.log_repo.create(user.id, "financial_advisor", prompt, reply)
        return AdvisorChatResponse(reply=reply, log_id=log.id)

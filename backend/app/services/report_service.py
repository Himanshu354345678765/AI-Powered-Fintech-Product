"""Report generation service."""

from datetime import datetime

from sqlalchemy.orm import Session

from app.database.models import User
from app.repositories.base_repository import TransactionRepository
from app.services.llm_service import LLMService
from app.utils.pdf_generator import generate_monthly_report_pdf


class ReportService:
    """Generate monthly financial reports with smart recommendations."""

    def __init__(self, db: Session):
        self.tx_repo = TransactionRepository(db)
        self.llm = LLMService()

    async def generate_report(self, user: User, month: int, year: int) -> dict:
        """Build a JSON report for the given month."""
        stats = self.tx_repo.get_monthly_stats(user.id, month, year)
        categories = self.tx_repo.get_category_breakdown(user.id, month, year)
        trend = self.tx_repo.get_monthly_trend(user.id)
        savings = stats["income"] - stats["expenses"]
        savings_rate = (savings / stats["income"] * 100) if stats["income"] > 0 else 0

        cat_str = ", ".join(f"{c['category']}: ${c['total']:.2f}" for c in categories)
        prompt = (
            f"Monthly report for {user.full_name}.\n"
            f"Income: ${stats['income']:.2f}, Expenses: ${stats['expenses']:.2f}, "
            f"Savings: ${savings:.2f} ({savings_rate:.1f}% rate).\n"
            f"Categories: {cat_str}\n"
            f"Provide 3-5 actionable financial recommendations as a JSON array of strings."
        )
        raw = await self.llm.generate(
            "You are a financial advisor. Respond with JSON: {\"recommendations\": [\"...\"]}",
            prompt,
        )
        parsed = self.llm.extract_json(raw)
        recommendations = parsed.get("recommendations", []) if parsed else [raw[:200]]

        return {
            "month": month,
            "year": year,
            "total_income": stats["income"],
            "total_expenses": stats["expenses"],
            "savings": savings,
            "savings_rate": round(savings_rate, 1),
            "category_breakdown": categories,
            "monthly_trend": trend,
            "recommendations": recommendations,
        }

    async def export_pdf(self, user: User, month: int, year: int) -> bytes:
        """Generate and return a PDF report."""
        report = await self.generate_report(user, month, year)
        return generate_monthly_report_pdf(
            user_name=user.full_name,
            month=month,
            year=year,
            stats=report,
            recommendations=report["recommendations"],
        )

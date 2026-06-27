"""Transaction and dashboard business logic."""

from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.database.models import User
from app.models.schemas import (
    DashboardStats,
    TransactionCreate,
    TransactionResponse,
    TransactionUpdate,
)
from app.repositories.base_repository import TransactionRepository


class TransactionService:
    """CRUD and analytics for financial transactions."""

    def __init__(self, db: Session):
        self.repo = TransactionRepository(db)

    def list_transactions(self, user_id: int) -> list:
        txs = self.repo.get_by_user(user_id)
        return [TransactionResponse.model_validate(t) for t in txs]

    def create(self, user_id: int, data: TransactionCreate) -> TransactionResponse:
        tx = self.repo.create(
            user_id=user_id,
            amount=data.amount,
            category=data.category.value,
            description=data.description,
            transaction_type=data.transaction_type.value,
            date=data.date or datetime.utcnow(),
        )
        return TransactionResponse.model_validate(tx)

    def update(self, user_id: int, tx_id: int, data: TransactionUpdate) -> TransactionResponse:
        tx = self.repo.get_by_id(tx_id)
        if not tx or tx.user_id != user_id:
            raise HTTPException(status_code=404, detail="Transaction not found")
        update_data = {}
        if data.amount is not None:
            update_data["amount"] = data.amount
        if data.category is not None:
            update_data["category"] = data.category.value
        if data.description is not None:
            update_data["description"] = data.description
        if data.transaction_type is not None:
            update_data["transaction_type"] = data.transaction_type.value
        if data.date is not None:
            update_data["date"] = data.date
        updated = self.repo.update(tx, **update_data)
        return TransactionResponse.model_validate(updated)

    def delete(self, user_id: int, tx_id: int) -> dict:
        tx = self.repo.get_by_id(tx_id)
        if not tx or tx.user_id != user_id:
            raise HTTPException(status_code=404, detail="Transaction not found")
        self.repo.delete(tx)
        return {"message": "Transaction deleted"}

    def get_dashboard(self, user: User) -> DashboardStats:
        """Build dashboard statistics for the current month."""
        now = datetime.utcnow()
        stats = self.repo.get_monthly_stats(user.id, now.month, now.year)
        balance = self.repo.get_total_balance(user.id)
        categories = self.repo.get_category_breakdown(user.id, now.month, now.year)
        trend = self.repo.get_monthly_trend(user.id)

        return DashboardStats(
            current_balance=balance,
            monthly_income=stats["income"],
            monthly_expenses=stats["expenses"],
            savings=stats["income"] - stats["expenses"],
            category_breakdown=categories,
            monthly_trend=trend,
        )

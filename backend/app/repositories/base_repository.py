"""Repository layer — data access abstraction."""

from datetime import datetime
from typing import List, Optional

from sqlalchemy import extract, func
from sqlalchemy.orm import Session

from app.database.models import InsightLog, Transaction, User


class UserRepository:
    """CRUD operations for User entities."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_email(self, email: str) -> Optional[User]:
        return self.db.query(User).filter(User.email == email).first()

    def get_by_id(self, user_id: int) -> Optional[User]:
        return self.db.query(User).filter(User.id == user_id).first()

    def create(self, email: str, full_name: str, hashed_password: str, is_admin: bool = False) -> User:
        user = User(
            email=email,
            full_name=full_name,
            hashed_password=hashed_password,
            is_admin=is_admin,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def count_all(self) -> int:
        return self.db.query(User).count()


class TransactionRepository:
    """CRUD operations for Transaction entities."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, transaction_id: int) -> Optional[Transaction]:
        return self.db.query(Transaction).filter(Transaction.id == transaction_id).first()

    def get_by_user(self, user_id: int, skip: int = 0, limit: int = 100) -> List[Transaction]:
        return (
            self.db.query(Transaction)
            .filter(Transaction.user_id == user_id)
            .order_by(Transaction.date.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def create(self, user_id: int, **kwargs) -> Transaction:
        tx = Transaction(user_id=user_id, **kwargs)
        self.db.add(tx)
        self.db.commit()
        self.db.refresh(tx)
        return tx

    def update(self, transaction: Transaction, **kwargs) -> Transaction:
        for key, value in kwargs.items():
            if value is not None:
                setattr(transaction, key, value)
        self.db.commit()
        self.db.refresh(transaction)
        return transaction

    def delete(self, transaction: Transaction) -> None:
        self.db.delete(transaction)
        self.db.commit()

    def count_all(self) -> int:
        return self.db.query(Transaction).count()

    def get_monthly_stats(self, user_id: int, month: int, year: int) -> dict:
        """Aggregate income/expenses for a given month."""
        base = self.db.query(Transaction).filter(
            Transaction.user_id == user_id,
            extract("month", Transaction.date) == month,
            extract("year", Transaction.date) == year,
        )
        income = (
            base.filter(Transaction.transaction_type == "income")
            .with_entities(func.coalesce(func.sum(Transaction.amount), 0))
            .scalar()
        )
        expenses = (
            base.filter(Transaction.transaction_type == "expense")
            .with_entities(func.coalesce(func.sum(Transaction.amount), 0))
            .scalar()
        )
        return {"income": float(income), "expenses": float(expenses)}

    def get_category_breakdown(self, user_id: int, month: int, year: int) -> List[dict]:
        """Group expenses by category for the given month."""
        rows = (
            self.db.query(
                Transaction.category,
                func.sum(Transaction.amount).label("total"),
                func.count(Transaction.id).label("count"),
            )
            .filter(
                Transaction.user_id == user_id,
                Transaction.transaction_type == "expense",
                extract("month", Transaction.date) == month,
                extract("year", Transaction.date) == year,
            )
            .group_by(Transaction.category)
            .all()
        )
        return [{"category": r.category, "total": float(r.total), "count": r.count} for r in rows]

    def get_monthly_trend(self, user_id: int, months: int = 6) -> List[dict]:
        """Return income/expense totals for the last N months."""
        now = datetime.utcnow()
        trend = []
        for i in range(months - 1, -1, -1):
            m = now.month - i
            y = now.year
            while m <= 0:
                m += 12
                y -= 1
            stats = self.get_monthly_stats(user_id, m, y)
            trend.append({"month": m, "year": y, **stats})
        return trend

    def get_total_balance(self, user_id: int) -> float:
        """Compute net balance across all transactions."""
        income = (
            self.db.query(func.coalesce(func.sum(Transaction.amount), 0))
            .filter(Transaction.user_id == user_id, Transaction.transaction_type == "income")
            .scalar()
        )
        expenses = (
            self.db.query(func.coalesce(func.sum(Transaction.amount), 0))
            .filter(Transaction.user_id == user_id, Transaction.transaction_type == "expense")
            .scalar()
        )
        return float(income) - float(expenses)


class InsightLogRepository:
    """CRUD operations for insight log / evaluation records."""

    def __init__(self, db: Session):
        self.db = db

    def create(self, user_id: int, module: str, prompt: str, response: str) -> InsightLog:
        log = InsightLog(user_id=user_id, module=module, prompt=prompt, response=response)
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log

    def get_by_id(self, log_id: int) -> Optional[InsightLog]:
        return self.db.query(InsightLog).filter(InsightLog.id == log_id).first()

    def rate(self, log: InsightLog, **kwargs) -> InsightLog:
        for key, value in kwargs.items():
            setattr(log, key, value)
        self.db.commit()
        self.db.refresh(log)
        return log

    def get_all(self, skip: int = 0, limit: int = 100) -> List[InsightLog]:
        return (
            self.db.query(InsightLog)
            .order_by(InsightLog.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_user(self, user_id: int) -> List[InsightLog]:
        return self.db.query(InsightLog).filter(InsightLog.user_id == user_id).all()

    def count_all(self) -> int:
        return self.db.query(InsightLog).count()

    def get_evaluation_stats(self) -> dict:
        """Compute aggregate evaluation metrics."""
        logs = self.db.query(InsightLog).all()
        rated = [l for l in logs if l.rating_accuracy is not None]
        if not rated:
            return {
                "total_responses": len(logs),
                "average_accuracy": 0,
                "average_helpfulness": 0,
                "average_correctness": 0,
                "hallucination_rate": 0,
                "incorrect_responses": 0,
                "overall_score": 0,
            }
        hallucinations = sum(1 for l in rated if l.is_hallucination)
        incorrect = sum(1 for l in rated if l.rating_correctness and l.rating_correctness <= 2)
        avg_acc = sum(l.rating_accuracy for l in rated) / len(rated)
        avg_help = sum(l.rating_helpfulness for l in rated) / len(rated)
        avg_corr = sum(l.rating_correctness for l in rated) / len(rated)
        return {
            "total_responses": len(logs),
            "average_accuracy": round(avg_acc, 2),
            "average_helpfulness": round(avg_help, 2),
            "average_correctness": round(avg_corr, 2),
            "hallucination_rate": round(hallucinations / len(rated) * 100, 2),
            "incorrect_responses": incorrect,
            "overall_score": round((avg_acc + avg_help + avg_corr) / 3, 2),
        }

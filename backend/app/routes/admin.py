"""Admin panel routes."""

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.schemas import AdminStats, InsightLogResponse
from app.repositories.base_repository import InsightLogRepository, TransactionRepository, UserRepository
from app.utils.dependencies import get_admin_user

router = APIRouter(prefix="/api/admin", tags=["Admin"])


@router.get("/stats", response_model=AdminStats)
def get_admin_stats(
    db: Session = Depends(get_db),
    _admin=Depends(get_admin_user),
):
    """Return platform-wide statistics for the admin dashboard."""
    user_repo = UserRepository(db)
    tx_repo = TransactionRepository(db)
    log_repo = InsightLogRepository(db)

    eval_stats = log_repo.get_evaluation_stats()
    fraud_alerts = sum(1 for log in log_repo.get_all(limit=1000) if log.is_hallucination)

    return AdminStats(
        total_users=user_repo.count_all(),
        total_transactions=tx_repo.count_all(),
        average_health_score=eval_stats.get("overall_score", 0),
        fraud_alerts=fraud_alerts,
        total_insight_responses=log_repo.count_all(),
    )


@router.get("/insight-logs", response_model=List[InsightLogResponse])
def get_all_insight_logs(
    db: Session = Depends(get_db),
    _admin=Depends(get_admin_user),
):
    """Return all smart assistant interaction logs."""
    logs = InsightLogRepository(db).get_all(limit=200)
    return [InsightLogResponse.model_validate(log) for log in logs]

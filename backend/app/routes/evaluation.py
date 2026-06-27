"""Response evaluation and rating routes."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import User
from app.models.schemas import EvaluationStats, InsightLogResponse, InsightRatingRequest
from app.repositories.base_repository import InsightLogRepository
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/api/evaluation", tags=["Response Evaluation"])


@router.post("/rate")
def rate_response(
    data: InsightRatingRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Rate a smart assistant response on accuracy, helpfulness, and correctness."""
    repo = InsightLogRepository(db)
    log = repo.get_by_id(data.log_id)
    if not log:
        raise HTTPException(status_code=404, detail="Log not found")
    repo.rate(
        log,
        rating_accuracy=data.rating_accuracy,
        rating_helpfulness=data.rating_helpfulness,
        rating_correctness=data.rating_correctness,
        is_hallucination=data.is_hallucination,
    )
    return {"message": "Rating saved successfully"}


@router.get("/stats", response_model=EvaluationStats)
def get_evaluation_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return aggregate evaluation metrics."""
    stats = InsightLogRepository(db).get_evaluation_stats()
    return EvaluationStats(**stats)


@router.get("/logs", response_model=List[InsightLogResponse])
def get_my_logs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return insight logs for the current user."""
    logs = InsightLogRepository(db).get_by_user(current_user.id)
    return [InsightLogResponse.model_validate(log) for log in logs]

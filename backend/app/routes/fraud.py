"""Fraud detection routes."""

from fastapi import APIRouter, Depends

from app.database.models import User
from app.models.schemas import FraudCheckRequest, FraudCheckResponse
from app.services.fraud_service import FraudDetectionService
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/api/fraud", tags=["Fraud Detection"])

_fraud_service = FraudDetectionService()


@router.post("/check", response_model=FraudCheckResponse)
def check_fraud(
    data: FraudCheckRequest,
    current_user: User = Depends(get_current_user),
):
    """Check if a transaction is safe or suspicious."""
    result = _fraud_service.predict(
        amount=data.amount,
        merchant=data.merchant,
        location=data.location,
        time_str=data.time,
        device=data.device,
        transaction_type=data.transaction_type,
    )
    return FraudCheckResponse(**result)

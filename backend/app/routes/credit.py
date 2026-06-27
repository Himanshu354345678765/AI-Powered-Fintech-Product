"""Credit score prediction routes."""

from fastapi import APIRouter, Depends

from app.database.models import User
from app.models.schemas import CreditScoreRequest, CreditScoreResponse
from app.services.credit_service import CreditScoreService
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/api/credit", tags=["Credit Score"])

_credit_service = CreditScoreService()


@router.post("/predict", response_model=CreditScoreResponse)
def predict_credit_score(
    data: CreditScoreRequest,
    current_user: User = Depends(get_current_user),
):
    """Predict estimated credit score from financial inputs."""
    result = _credit_service.predict(
        income=data.income,
        loan_amount=data.loan_amount,
        existing_debt=data.existing_debt,
        emi=data.emi,
        credit_history=data.credit_history,
    )
    return CreditScoreResponse(**result)

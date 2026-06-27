"""Report generation and PDF export routes."""

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import User
from app.models.schemas import ReportRequest
from app.services.report_service import ReportService
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.post("/monthly")
async def get_monthly_report(
    data: ReportRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Generate a monthly financial report with smart recommendations."""
    return await ReportService(db).generate_report(current_user, data.month, data.year)


@router.post("/export-pdf")
async def export_pdf(
    data: ReportRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Export monthly report as a PDF file."""
    pdf_bytes = await ReportService(db).export_pdf(current_user, data.month, data.year)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=report_{data.year}_{data.month:02d}.pdf"},
    )

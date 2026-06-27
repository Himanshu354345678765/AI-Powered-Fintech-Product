"""PDF report generation using ReportLab."""

import io
from datetime import datetime
from typing import Any, Dict, List

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generate_monthly_report_pdf(
    user_name: str,
    month: int,
    year: int,
    stats: Dict[str, Any],
    recommendations: List[str],
) -> bytes:
    """Build a monthly finance report PDF and return raw bytes."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.75 * inch)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "Title",
        parent=styles["Heading1"],
        fontSize=22,
        textColor=colors.HexColor("#1e40af"),
        spaceAfter=20,
    )
    heading_style = ParagraphStyle(
        "Heading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#374151"),
        spaceBefore=12,
        spaceAfter=6,
    )

    month_names = [
        "", "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December",
    ]
    elements = [
        Paragraph("Personal Finance Assistant — Monthly Report", title_style),
        Paragraph(f"Prepared for: <b>{user_name}</b>", styles["Normal"]),
        Paragraph(f"Period: {month_names[month]} {year}", styles["Normal"]),
        Paragraph(
            f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}",
            styles["Normal"],
        ),
        Spacer(1, 20),
        Paragraph("Financial Summary", heading_style),
    ]

    summary_data = [
        ["Metric", "Amount"],
        ["Total Income", f"${stats.get('total_income', 0):,.2f}"],
        ["Total Expenses", f"${stats.get('total_expenses', 0):,.2f}"],
        ["Net Savings", f"${stats.get('savings', 0):,.2f}"],
        ["Savings Rate", f"{stats.get('savings_rate', 0):.1f}%"],
    ]
    summary_table = Table(summary_data, colWidths=[3 * inch, 2.5 * inch])
    summary_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e40af")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 11),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f3f4f6")]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8),
        ])
    )
    elements.append(summary_table)
    elements.append(Spacer(1, 16))

    # Category breakdown
    categories = stats.get("category_breakdown", [])
    if categories:
        elements.append(Paragraph("Expense by Category", heading_style))
        cat_data = [["Category", "Amount", "Count"]]
        for cat in categories:
            cat_data.append([cat["category"], f"${cat['total']:,.2f}", str(cat["count"])])
        cat_table = Table(cat_data, colWidths=[2.5 * inch, 1.5 * inch, 1 * inch])
        cat_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#059669")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 6),
            ])
        )
        elements.append(cat_table)
        elements.append(Spacer(1, 16))

    # Smart Recommendations
    if recommendations:
        elements.append(Paragraph("Smart Recommendations", heading_style))
        for rec in recommendations:
            elements.append(Paragraph(f"• {rec}", styles["Normal"]))
            elements.append(Spacer(1, 4))

    doc.build(elements)
    buffer.seek(0)
    return buffer.read()

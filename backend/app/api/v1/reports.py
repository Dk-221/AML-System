from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.services.report_service import report_service

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.get("")
def list_reports():
    return [
        {
            "name": "Transaction monitoring report",
            "description": "Transaction volumes, flagged activity and rule coverage.",
            "cadence": "Daily · 06:00 UTC",
            "type": "transactions",
        },
        {
            "name": "Suspicious activity summary",
            "description": "Alert volumes, escalations and analyst disposition overview.",
            "cadence": "Daily · 06:15 UTC",
            "type": "alerts",
        },
        {
            "name": "Customer risk report",
            "description": "Customer risk distribution and due diligence review queue.",
            "cadence": "Weekly · Monday",
            "type": "customers",
        },
        {
            "name": "Case resolution report",
            "description": "Open, closed and overdue case status by analyst.",
            "cadence": "Weekly · Friday",
            "type": "cases",
        },
    ]

@router.get("/summary")
def get_report_summary(db: Session = Depends(get_db)):
    return report_service.get_summary(db)

@router.get("/export")
def export_report_csv(
    type: str = Query("transactions", alias="type"),
    db: Session = Depends(get_db),
):
    csv_str = report_service.export_csv(db, type)
    filename = f"{type.lower().replace(' ', '-')}-2026-11-30.csv"
    return Response(
        content=csv_str,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )

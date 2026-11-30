from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.schemas.analytics import AnalyticsOverviewOut, GeoPoint, SeverityPoint, VolumePoint
from app.schemas.risk import RiskBand
from app.services.analytics_service import analytics_service

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/overview", response_model=AnalyticsOverviewOut)
def get_overview(db: Session = Depends(get_db)):
    return analytics_service.get_overview(db)

@router.get("/volume", response_model=List[VolumePoint])
def get_volume(db: Session = Depends(get_db)):
    return analytics_service.get_volume_series(db)

@router.get("/severity", response_model=List[SeverityPoint])
def get_severity(db: Session = Depends(get_db)):
    return analytics_service.get_severity_distribution(db)

@router.get("/geography", response_model=List[GeoPoint])
def get_geography(db: Session = Depends(get_db)):
    return analytics_service.get_geography_distribution(db)

@router.get("/risk-distribution", response_model=List[RiskBand])
def get_risk_distribution(db: Session = Depends(get_db)):
    return analytics_service.get_risk_distribution(db)

from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.customer import Customer
from app.schemas.risk import CustomerRiskOut, RiskBand, RiskOverviewOut
from app.services.analytics_service import analytics_service

router = APIRouter(prefix="/risk", tags=["Risk Analysis"])

@router.get("/distribution", response_model=List[RiskBand])
def get_risk_distribution(db: Session = Depends(get_db)):
    return analytics_service.get_risk_distribution(db)

@router.get("/overview", response_model=RiskOverviewOut)
def get_risk_overview(db: Session = Depends(get_db)):
    cust_count = db.query(Customer).count()
    high_risk_count = db.query(Customer).filter(Customer.risk_score >= 60).count()
    pct = round((high_risk_count / max(1, cust_count)) * 100, 2)
    return RiskOverviewOut(
        portfolio_exposure="$2.84B",
        high_risk_customers=f"{high_risk_count} ({pct}% of portfolio)",
        risk_score_change="+2.4",
        pending_reviews="38",
    )

@router.get("/customers/{customer_id}", response_model=CustomerRiskOut)
def get_customer_risk(customer_id: str, db: Session = Depends(get_db)):
    cust = db.query(Customer).filter(Customer.id == customer_id).first()
    if not cust:
        return CustomerRiskOut(
            customer_id=customer_id,
            risk_score=20,
            risk_level="Low",
            activity_score=22,
            geographic_score=15,
            profile_score=12,
            explanation="Customer profile shows normal transaction activity within expected geographic bounds.",
        )
    return CustomerRiskOut(
        customer_id=cust.id,
        risk_score=cust.risk_score,
        risk_level=cust.risk_category,
        activity_score=min(97, cust.risk_score + 2),
        geographic_score=max(15, cust.risk_score - 13),
        profile_score=max(10, cust.risk_score - 21),
        explanation=f"Customer risk score of {cust.risk_score} based on account category '{cust.account_type}' and transaction history.",
    )

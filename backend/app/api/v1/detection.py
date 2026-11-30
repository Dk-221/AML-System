import json
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.detection.engine import aml_engine
from app.models.alert import Alert
from app.models.detection import DetectionResult, DetectionRule
from app.models.transaction import Transaction
from app.schemas.detection import DetectionOut, MonitoringRunResult, RuleOut

router = APIRouter(tags=["Detection & Monitoring"])

@router.get("/detections", response_model=List[DetectionOut])
@router.get("/detection/results", response_model=List[DetectionOut])
def get_detections(
    search: Optional[str] = None,
    severity: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    query = db.query(DetectionResult).order_by(DetectionResult.created_at.desc())

    if severity and severity != "All severities":
        query = query.filter(DetectionResult.severity == severity)

    results = query.limit(limit).all()
    output = []
    for r in results:
        conditions = []
        if r.conditions_triggered:
            try:
                conditions = json.loads(r.conditions_triggered)
            except Exception:
                conditions = [r.conditions_triggered]

        output.append(
            DetectionOut(
                name=r.rule_name,
                description=r.rule_rel.description if r.rule_rel else "Monitoring scenario condition",
                conditions=conditions,
                severity=r.severity,
                score=r.score,
                transactionId=r.transaction_id,
                time=r.time_str or (r.created_at.strftime("%H:%M:%S") if r.created_at else "09:42:00"),
                rationale=r.rationale,
            )
        )
    return output

@router.get("/detection/rules", response_model=List[RuleOut])
def get_rules(db: Session = Depends(get_db)):
    rules = db.query(DetectionRule).all()
    out = []
    for r in rules:
        params = {}
        if r.parameters:
            try:
                params = json.loads(r.parameters)
            except Exception:
                pass
        out.append(
            RuleOut(
                id=r.id,
                name=r.name,
                category=r.category,
                description=r.description,
                severity=r.severity,
                weight=r.weight,
                is_active=r.is_active,
                parameters=params,
            )
        )
    return out

@router.post("/detection/run", response_model=MonitoringRunResult)
@router.post("/monitoring/run", response_model=MonitoringRunResult)
def run_monitoring(db: Session = Depends(get_db)):
    # Run detection on recent transactions
    txns = db.query(Transaction).order_by(Transaction.timestamp.desc()).limit(100).all()
    anomalies = 0
    new_alerts = 0

    for tx in txns:
        history = db.query(Transaction).filter(
            Transaction.sender_id == tx.sender_id,
            Transaction.id != tx.id,
        ).limit(20).all()
        res = aml_engine.evaluate_transaction(tx, history)
        if res.triggered_rules:
            anomalies += 1
            if res.should_alert:
                # Check if alert already exists
                existing = db.query(Alert).filter(Alert.transaction_id == tx.id).first()
                if not existing:
                    new_alerts += 1
                    alt = Alert(
                        id=f"ALT-2026-{tx.id.replace('TXN-', '')}",
                        transaction_id=tx.id,
                        customer=tx.sender,
                        customer_id=tx.sender_id,
                        rule=res.primary_rule,
                        risk=res.risk_score,
                        severity=res.primary_severity,
                        analyst="Unassigned",
                        status="New",
                        time=tx.time_str or "09:45:00",
                        rationale=res.explanation,
                    )
                    db.add(alt)
    db.commit()

    return MonitoringRunResult(
        transactions_evaluated=len(txns),
        anomalies_detected=anomalies,
        alerts_created=new_alerts,
        status="Completed",
    )

@router.get("/monitoring/status")
def monitoring_status():
    return {
        "status": "Operational",
        "engine": "Rules-based AML Detection Engine",
        "active_rules": 42,
        "avg_latency_ms": 38,
        "mode": "Deterministic explainable scenarios",
    }

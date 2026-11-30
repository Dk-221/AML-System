import csv
from datetime import datetime, timezone
import io
from typing import Any, Dict, List
from sqlalchemy.orm import Session
from app.models.alert import Alert
from app.models.case import Case
from app.models.customer import Customer
from app.models.transaction import Transaction

class ReportService:
    @staticmethod
    def get_summary(db: Session) -> Dict[str, Any]:
        total_tx = db.query(Transaction).count()
        flagged_tx = db.query(Transaction).filter(Transaction.risk >= 60).count()
        total_alerts = db.query(Alert).count()
        open_cases = db.query(Case).filter(Case.status != "Closed").count()
        resolved_cases = db.query(Case).filter(Case.status == "Resolved").count()

        return {
            "title": "AML Operational Activity Summary",
            "generated_at": datetime.now(timezone.utc).strftime("%b %d, %Y %H:%M:%S UTC"),
            "total_transactions_monitored": total_tx,
            "suspicious_transactions": flagged_tx,
            "total_alerts": total_alerts,
            "open_cases": open_cases,
            "resolved_cases": resolved_cases,
            "status": "Operational",
        }

    @staticmethod
    def export_csv(db: Session, report_type: str) -> str:
        output = io.StringIO()
        report_lower = report_type.lower()

        if "alert" in report_lower or "suspicious" in report_lower:
            alerts = db.query(Alert).order_by(Alert.created_at.desc()).all()
            writer = csv.writer(output)
            writer.writerow(["Alert ID", "Transaction ID", "Customer", "Rule", "Risk Score", "Severity", "Analyst", "Status", "Time", "Rationale"])
            for a in alerts:
                writer.writerow([a.id, a.transaction_id, a.customer, a.rule, a.risk, a.severity, a.analyst, a.status, a.time, a.rationale])

        elif "customer" in report_lower:
            customers = db.query(Customer).order_by(Customer.risk_score.desc()).all()
            writer = csv.writer(output)
            writer.writerow(["Customer ID", "Name", "Account Type", "Country", "Risk Score", "Category", "Status", "Joined"])
            for c in customers:
                writer.writerow([c.id, c.name, c.account_type, c.country, c.risk_score, c.risk_category, c.status, c.joined_date.strftime("%b %d, %Y") if c.joined_date else ""])

        elif "case" in report_lower:
            cases = db.query(Case).order_by(Case.created_at.desc()).all()
            writer = csv.writer(output)
            writer.writerow(["Case ID", "Title", "Priority", "Category", "Analyst", "Created", "Due", "Status", "Customer", "Transaction"])
            for c in cases:
                writer.writerow([c.id, c.title, c.priority, c.category, c.analyst, c.created, c.due, c.status, c.customer, c.transaction])

        else:
            # Default to transactions
            txns = db.query(Transaction).order_by(Transaction.timestamp.desc()).limit(1000).all()
            writer = csv.writer(output)
            writer.writerow(["Transaction ID", "Sender", "Sender ID", "Receiver", "Receiver ID", "Amount", "Currency", "Type", "Country", "Risk Score", "Status", "Rule", "Timestamp"])
            for t in txns:
                writer.writerow([t.id, t.sender, t.sender_id or "", t.receiver, t.receiver_id or "", t.amount, t.currency, t.type, t.country, t.risk, t.status, t.rule, t.time_str])

        return output.getvalue()

report_service = ReportService()

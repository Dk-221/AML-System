import csv
from datetime import datetime, timezone
import io
import json
import random
from typing import Any, Dict, List, Optional, Tuple
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.detection.engine import aml_engine
from app.models.alert import Alert
from app.models.customer import Customer
from app.models.detection import DetectionResult, DetectionRule
from app.models.transaction import Transaction
from app.schemas.transaction import TransactionCreate, TransactionImportResult, TransactionOut
from app.services.audit_service import audit_service

class TransactionService:
    @staticmethod
    def get_transactions(
        db: Session,
        search: Optional[str] = None,
        country: Optional[str] = None,
        risk_level: Optional[str] = None,
        min_amount: Optional[float] = None,
        max_amount: Optional[float] = None,
        customer_id: Optional[str] = None,
        sort_by: str = "risk",
        order: str = "desc",
        page: int = 1,
        limit: int = 100,
    ) -> List[TransactionOut]:
        query = db.query(Transaction)

        if country and country != "All countries":
            query = query.filter(Transaction.country == country)

        if risk_level and risk_level != "All risk levels":
            if risk_level == "Critical":
                query = query.filter(Transaction.risk >= 80)
            elif risk_level == "High":
                query = query.filter(Transaction.risk >= 60, Transaction.risk < 80)
            elif risk_level == "Medium":
                query = query.filter(Transaction.risk >= 30, Transaction.risk < 60)
            elif risk_level == "Low":
                query = query.filter(Transaction.risk < 30)

        if min_amount is not None:
            query = query.filter(Transaction.amount >= min_amount)
        if max_amount is not None:
            query = query.filter(Transaction.amount <= max_amount)

        if customer_id:
            query = query.filter((Transaction.sender_id == customer_id) | (Transaction.receiver_id == customer_id))

        if search:
            term = f"%{search}%"
            query = query.filter(
                (Transaction.id.ilike(term))
                | (Transaction.sender.ilike(term))
                | (Transaction.receiver.ilike(term))
                | (Transaction.country.ilike(term))
                | (Transaction.type.ilike(term))
                | (Transaction.rule.ilike(term))
                | (Transaction.sender_id.ilike(term))
            )

        # Sorting
        if sort_by == "risk":
            query = query.order_by(Transaction.risk.desc() if order == "desc" else Transaction.risk.asc())
        elif sort_by == "amount":
            query = query.order_by(Transaction.amount.desc() if order == "desc" else Transaction.amount.asc())
        elif sort_by == "time":
            query = query.order_by(Transaction.timestamp.desc() if order == "desc" else Transaction.timestamp.asc())
        else:
            query = query.order_by(Transaction.timestamp.desc())

        offset = (page - 1) * limit
        transactions = query.offset(offset).limit(limit).all()

        return [
            TransactionOut(
                id=t.id,
                sender=t.sender,
                senderId=t.sender_id or "—",
                receiver=t.receiver,
                receiverId=t.receiver_id or "—",
                amount=t.amount,
                currency=t.currency,
                type=t.type,
                country=t.country,
                risk=t.risk,
                status=t.status,
                time=t.time_str or (t.timestamp.strftime("%H:%M:%S") if t.timestamp else "00:00:00"),
                rule=t.rule,
            )
            for t in transactions
        ]

    @staticmethod
    def get_transaction_by_id(db: Session, transaction_id: str) -> TransactionOut:
        t = db.query(Transaction).filter(Transaction.id == transaction_id).first()
        if not t:
            raise HTTPException(status_code=404, detail=f"Transaction {transaction_id} not found")
        return TransactionOut(
            id=t.id,
            sender=t.sender,
            senderId=t.sender_id or "—",
            receiver=t.receiver,
            receiverId=t.receiver_id or "—",
            amount=t.amount,
            currency=t.currency,
            type=t.type,
            country=t.country,
            risk=t.risk,
            status=t.status,
            time=t.time_str or (t.timestamp.strftime("%H:%M:%S") if t.timestamp else "00:00:00"),
            rule=t.rule,
        )

    @staticmethod
    def create_transaction(
        db: Session,
        data: TransactionCreate,
        current_analyst: str = "System",
    ) -> TransactionOut:
        now = datetime.now(timezone.utc)
        time_str = now.strftime("%H:%M:%S")

        # Generate unique TXN ID
        rand_id = f"TXN-{random.randint(9000000, 9999999)}"
        while db.query(Transaction).filter(Transaction.id == rand_id).first():
            rand_id = f"TXN-{random.randint(9000000, 9999999)}"

        # Find or link customer
        sender_cust = None
        if data.senderId:
            sender_cust = db.query(Customer).filter(Customer.id == data.senderId).first()
        if not sender_cust:
            sender_cust = db.query(Customer).filter(Customer.name.ilike(data.sender)).first()

        sender_id = sender_cust.id if sender_cust else data.senderId or f"CUS-{random.randint(10000, 99999)}"

        # Query customer transaction history for detection engine
        history = []
        if sender_cust:
            history = db.query(Transaction).filter(Transaction.sender_id == sender_cust.id).order_by(Transaction.timestamp.desc()).limit(50).all()

        temp_tx = Transaction(
            id=rand_id,
            sender=data.sender,
            sender_id=sender_id,
            receiver=data.receiver,
            receiver_id=data.receiverId or f"CUS-{random.randint(10000, 99999)}",
            sender_account=data.senderAccount,
            receiver_account=data.receiverAccount,
            amount=data.amount,
            currency=data.currency,
            type=data.type,
            country=data.country,
            risk=0,
            status="New",
            time_str=time_str,
            rule="None",
            timestamp=now,
            created_at=now,
        )

        # Run AML detection engine
        eval_result = aml_engine.evaluate_transaction(temp_tx, customer_history=history)

        temp_tx.risk = eval_result.risk_score
        temp_tx.rule = eval_result.primary_rule
        temp_tx.status = "In review" if eval_result.should_alert else "New"

        db.add(temp_tx)
        db.commit()

        # Save detection results & create alert if triggered
        if eval_result.triggered_rules:
            for rule_res in eval_result.triggered_rules:
                det = DetectionResult(
                    rule_id=rule_res.rule_id,
                    rule_name=rule_res.rule_name,
                    transaction_id=rand_id,
                    severity=rule_res.severity,
                    score=rule_res.risk_score_contribution,
                    conditions_triggered=json.dumps(rule_res.conditions_triggered),
                    rationale=rule_res.rationale,
                    time_str=time_str,
                    created_at=now,
                )
                db.add(det)

            if eval_result.should_alert:
                alert_id = f"ALT-2026-{random.randint(10000, 99999)}"
                new_alert = Alert(
                    id=alert_id,
                    transaction_id=rand_id,
                    customer=data.sender,
                    customer_id=sender_id,
                    rule=eval_result.primary_rule,
                    risk=eval_result.risk_score,
                    severity=eval_result.primary_severity,
                    analyst="Unassigned",
                    status="New",
                    time=time_str,
                    rationale=eval_result.explanation,
                    created_at=now,
                )
                db.add(new_alert)

                audit_service.log_event(
                    db,
                    analyst="System",
                    action="Generated alert",
                    resource=alert_id,
                    description=f"Automated AML alert triggered on transaction {rand_id} for {data.sender} ({eval_result.primary_rule}).",
                )

            db.commit()

        # Update customer risk score
        if sender_cust:
            if eval_result.risk_score > sender_cust.risk_score:
                sender_cust.risk_score = eval_result.risk_score
                sender_cust.risk_category = "Critical" if eval_result.risk_score >= 80 else "High" if eval_result.risk_score >= 60 else "Medium"
                db.commit()

        audit_service.log_event(
            db,
            analyst=current_analyst,
            action="Created transaction",
            resource=rand_id,
            description=f"Transaction {rand_id} of {data.currency} {data.amount:,.2f} recorded (Risk: {temp_tx.risk}).",
        )

        return TransactionOut(
            id=temp_tx.id,
            sender=temp_tx.sender,
            senderId=temp_tx.sender_id,
            receiver=temp_tx.receiver,
            receiverId=temp_tx.receiver_id,
            amount=temp_tx.amount,
            currency=temp_tx.currency,
            type=temp_tx.type,
            country=temp_tx.country,
            risk=temp_tx.risk,
            status=temp_tx.status,
            time=temp_tx.time_str,
            rule=temp_tx.rule,
        )

    @staticmethod
    def import_csv(db: Session, csv_content: str, current_analyst: str = "Analyst") -> TransactionImportResult:
        reader = csv.DictReader(io.StringIO(csv_content))
        imported = 0
        failed = 0
        alerts_count = 0
        errors = []

        fieldnames = [f.strip().lower() for f in (reader.fieldnames or [])]
        required_fields = ["sender", "receiver", "amount"]
        missing = [f for f in required_fields if not any(f in fn for fn in fieldnames)]
        if missing:
            return TransactionImportResult(
                imported_count=0,
                failed_count=0,
                alerts_generated=0,
                errors=[f"CSV missing mandatory header columns: {', '.join(missing)}"],
            )

        for row_idx, row in enumerate(reader, start=1):
            try:
                # Normalize keys
                clean_row = {k.strip().lower(): (v.strip() if v else "") for k, v in row.items()}
                sender = clean_row.get("sender") or clean_row.get("sender_name")
                receiver = clean_row.get("receiver") or clean_row.get("receiver_name")
                amount_str = clean_row.get("amount", "").replace("$", "").replace(",", "")

                if not sender or not receiver or not amount_str:
                    failed += 1
                    errors.append(f"Row {row_idx}: Missing sender, receiver, or amount.")
                    continue

                try:
                    amount = float(amount_str)
                    if amount <= 0:
                        raise ValueError("Amount must be positive.")
                except ValueError as ve:
                    failed += 1
                    errors.append(f"Row {row_idx}: Invalid amount '{amount_str}'.")
                    continue

                currency = clean_row.get("currency", "USD")
                tx_type = clean_row.get("type") or clean_row.get("transaction_type", "Wire transfer")
                country = clean_row.get("country", "United States")
                sender_id = clean_row.get("senderid") or clean_row.get("sender_id")
                receiver_id = clean_row.get("receiverid") or clean_row.get("receiver_id")

                txn_create = TransactionCreate(
                    sender=sender,
                    senderId=sender_id,
                    receiver=receiver,
                    receiverId=receiver_id,
                    amount=amount,
                    currency=currency,
                    type=tx_type,
                    country=country,
                )

                res = TransactionService.create_transaction(db, txn_create, current_analyst=current_analyst)
                imported += 1
                if res.status == "In review":
                    alerts_count += 1

            except Exception as e:
                failed += 1
                errors.append(f"Row {row_idx}: {str(e)}")

        audit_service.log_event(
            db,
            analyst=current_analyst,
            action="Imported transactions",
            resource=f"{imported} records",
            description=f"CSV import completed. Imported: {imported}, Failed: {failed}, Alerts created: {alerts_count}.",
        )

        return TransactionImportResult(
            imported_count=imported,
            failed_count=failed,
            alerts_generated=alerts_count,
            errors=errors[:20],  # Return up to 20 errors
        )

transaction_service = TransactionService()

from datetime import datetime, timezone
import random
from typing import Dict, List, Optional
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models.case import Case, CaseNote
from app.models.customer import Customer
from app.models.transaction import Transaction
from app.schemas.case import CaseCreate, CaseNoteCreate, CaseNoteOut, CaseOut, CaseUpdate
from app.services.audit_service import audit_service

class CaseService:
    @staticmethod
    def get_cases(
        db: Session,
        search: Optional[str] = None,
        priority: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 100,
    ) -> List[CaseOut]:
        query = db.query(Case).order_by(Case.created_at.desc())

        if priority and priority != "All priorities":
            query = query.filter(Case.priority == priority)
        if status and status != "All statuses":
            query = query.filter(Case.status == status)
        if search:
            term = f"%{search}%"
            query = query.filter(
                (Case.id.ilike(term))
                | (Case.title.ilike(term))
                | (Case.customer.ilike(term))
                | (Case.analyst.ilike(term))
                | (Case.category.ilike(term))
            )

        cases = query.limit(limit).all()
        return [
            CaseOut(
                id=c.id,
                title=c.title,
                priority=c.priority,
                category=c.category,
                analyst=c.analyst,
                created=c.created,
                due=c.due,
                status=c.status,
                customer=c.customer,
                transaction=c.transaction,
            )
            for c in cases
        ]

    @staticmethod
    def get_case_by_id(db: Session, case_id: str) -> CaseOut:
        c = db.query(Case).filter(Case.id == case_id).first()
        if not c:
            raise HTTPException(status_code=404, detail=f"Case {case_id} not found")
        return CaseOut(
            id=c.id,
            title=c.title,
            priority=c.priority,
            category=c.category,
            analyst=c.analyst,
            created=c.created,
            due=c.due,
            status=c.status,
            customer=c.customer,
            transaction=c.transaction,
        )

    @staticmethod
    def create_case(db: Session, data: CaseCreate, current_analyst: str = "Analyst") -> CaseOut:
        # Check if customer ID or customer Name was passed
        cust = db.query(Customer).filter((Customer.id == data.customer) | (Customer.name == data.customer)).first()
        customer_name = cust.name if cust else data.customer
        customer_id = cust.id if cust else None

        # Resolve transaction if passed
        txn_id = data.transaction or "—"
        if txn_id == "—" and cust:
            latest_txn = db.query(Transaction).filter(Transaction.sender_id == cust.id).order_by(Transaction.timestamp.desc()).first()
            if latest_txn:
                txn_id = latest_txn.id

        now = datetime.now(timezone.utc)
        created_str = now.strftime("%b %d, %Y")
        # Due in 7 days
        from datetime import timedelta
        due_str = (now + timedelta(days=7)).strftime("%b %d, %Y")
        
        # Generate ID: CAS-2026-XXXXX
        rand_id = f"CAS-2026-{random.randint(10000, 99999)}"
        # Ensure uniqueness
        while db.query(Case).filter(Case.id == rand_id).first():
            rand_id = f"CAS-2026-{random.randint(10000, 99999)}"

        new_case = Case(
            id=rand_id,
            title=data.title,
            priority=data.priority,
            category=data.category or "Analyst review",
            analyst=data.analyst,
            created=created_str,
            due=due_str,
            status="Open",
            customer=customer_name,
            customer_id=customer_id,
            transaction=txn_id,
            created_at=now,
        )
        db.add(new_case)
        db.commit()

        if data.note:
            note = CaseNote(
                case_id=rand_id,
                analyst=data.analyst,
                note=data.note.strip(),
                created_at=now,
            )
            db.add(note)
            db.commit()

        audit_service.log_event(
            db,
            analyst=current_analyst,
            action="Created case",
            resource=rand_id,
            description=f"Created investigation case '{data.title}' for customer '{customer_name}'.",
        )

        return CaseOut(
            id=new_case.id,
            title=new_case.title,
            priority=new_case.priority,
            category=new_case.category,
            analyst=new_case.analyst,
            created=new_case.created,
            due=new_case.due,
            status=new_case.status,
            customer=new_case.customer,
            transaction=new_case.transaction,
        )

    @staticmethod
    def update_case(
        db: Session,
        case_id: str,
        patch: CaseUpdate,
        current_analyst: str = "Analyst",
    ) -> CaseOut:
        c = db.query(Case).filter(Case.id == case_id).first()
        if not c:
            raise HTTPException(status_code=404, detail=f"Case {case_id} not found")

        changes = []
        if patch.title:
            c.title = patch.title
            changes.append(f"title to '{patch.title}'")
        if patch.priority:
            c.priority = patch.priority
            changes.append(f"priority to '{patch.priority}'")
        if patch.status and patch.status != c.status:
            old_status = c.status
            c.status = patch.status
            changes.append(f"status from '{old_status}' to '{patch.status}'")
            audit_service.log_event(
                db,
                analyst=current_analyst,
                action="Updated case status",
                resource=c.id,
                description=f"Changed case {c.id} status from '{old_status}' to '{patch.status}'.",
            )
        if patch.analyst and patch.analyst != c.analyst:
            old_analyst = c.analyst
            c.analyst = patch.analyst
            changes.append(f"assigned analyst from '{old_analyst}' to '{patch.analyst}'")
            audit_service.log_event(
                db,
                analyst=current_analyst,
                action="Reassigned case",
                resource=c.id,
                description=f"Reassigned case {c.id} from {old_analyst} to {patch.analyst}.",
            )

        c.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(c)

        return CaseOut(
            id=c.id,
            title=c.title,
            priority=c.priority,
            category=c.category,
            analyst=c.analyst,
            created=c.created,
            due=c.due,
            status=c.status,
            customer=c.customer,
            transaction=c.transaction,
        )

    @staticmethod
    def add_note(db: Session, case_id: str, note_data: CaseNoteCreate, current_analyst: str = "Analyst") -> CaseNoteOut:
        c = db.query(Case).filter(Case.id == case_id).first()
        if not c:
            raise HTTPException(status_code=404, detail=f"Case {case_id} not found")

        now = datetime.now(timezone.utc)
        note = CaseNote(
            case_id=case_id,
            analyst=note_data.analyst or current_analyst,
            note=note_data.note.strip(),
            created_at=now,
        )
        db.add(note)
        db.commit()
        db.refresh(note)

        audit_service.log_event(
            db,
            analyst=current_analyst,
            action="Added case note",
            resource=case_id,
            description=f"Added note to case {case_id}: {note_data.note[:80]}...",
        )

        return CaseNoteOut(
            id=note.id,
            case_id=note.case_id,
            analyst=note.analyst,
            note=note.note,
            created_at=note.created_at.strftime("%b %d, %Y %H:%M:%S"),
        )

    @staticmethod
    def get_notes(db: Session, case_id: str) -> List[str]:
        notes = db.query(CaseNote).filter(CaseNote.case_id == case_id).order_by(CaseNote.created_at.asc()).all()
        return [n.note for n in notes]

    @staticmethod
    def get_all_notes_grouped(db: Session) -> Dict[str, List[str]]:
        notes = db.query(CaseNote).order_by(CaseNote.created_at.asc()).all()
        grouped: Dict[str, List[str]] = {}
        for n in notes:
            if n.case_id not in grouped:
                grouped[n.case_id] = []
            grouped[n.case_id].append(n.note)
        return grouped

case_service = CaseService()

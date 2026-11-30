from datetime import datetime, timezone
import random
from typing import List, Optional
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models.alert import Alert
from app.models.customer import BankAccount, Customer
from app.models.transaction import Transaction
from app.schemas.customer import BankAccountOut, CustomerCreate, CustomerDetailOut, CustomerOut

class CustomerService:
    @staticmethod
    def get_customers(
        db: Session,
        search: Optional[str] = None,
        category: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 100,
    ) -> List[CustomerOut]:
        query = db.query(Customer).order_by(Customer.risk_score.desc())

        if category and category != "All categories":
            query = query.filter(Customer.risk_category == category)
        if status and status != "All statuses":
            query = query.filter(Customer.status == status)
        if search:
            term = f"%{search}%"
            query = query.filter(
                (Customer.id.ilike(term))
                | (Customer.name.ilike(term))
                | (Customer.country.ilike(term))
                | (Customer.account_type.ilike(term))
            )

        customers = query.limit(limit).all()
        results = []
        for c in customers:
            # Count transactions and alerts dynamically
            tx_count = db.query(Transaction).filter((Transaction.sender_id == c.id) | (Transaction.receiver_id == c.id)).count()
            alt_count = db.query(Alert).filter(Alert.customer_id == c.id).count()
            joined_str = c.joined_date.strftime("%b %d, %Y") if c.joined_date else "Jan 01, 2022"
            results.append(
                CustomerOut(
                    id=c.id,
                    name=c.name,
                    accountType=c.account_type,
                    country=c.country,
                    transactions=tx_count,
                    risk=c.risk_score,
                    category=c.risk_category,
                    status=c.status,
                    alerts=alt_count,
                    joined=joined_str,
                )
            )
        return results

    @staticmethod
    def get_customer_by_id(db: Session, customer_id: str) -> CustomerDetailOut:
        c = db.query(Customer).filter(Customer.id == customer_id).first()
        if not c:
            raise HTTPException(status_code=404, detail=f"Customer {customer_id} not found")

        tx_count = db.query(Transaction).filter((Transaction.sender_id == c.id) | (Transaction.receiver_id == c.id)).count()
        alt_count = db.query(Alert).filter(Alert.customer_id == c.id).count()
        joined_str = c.joined_date.strftime("%b %d, %Y") if c.joined_date else "Jan 01, 2022"

        accounts = db.query(BankAccount).filter(BankAccount.customer_id == c.id).all()
        account_outs = [
            BankAccountOut(
                id=acc.id,
                account_number=acc.account_number,
                account_type=acc.account_type,
                currency=acc.currency,
                balance=acc.balance,
                status=acc.status,
            )
            for acc in accounts
        ]

        # Activity, Geographic, and Profile score breakdown
        act_score = min(97, c.risk_score + 2)
        geo_score = max(15, c.risk_score - 13)
        prof_score = max(10, c.risk_score - 21)

        return CustomerDetailOut(
            id=c.id,
            name=c.name,
            accountType=c.account_type,
            country=c.country,
            transactions=tx_count,
            risk=c.risk_score,
            category=c.risk_category,
            status=c.status,
            alerts=alt_count,
            joined=joined_str,
            accounts=account_outs,
            activity_score=act_score,
            geographic_score=geo_score,
            profile_score=prof_score,
        )

    @staticmethod
    def create_customer(db: Session, data: CustomerCreate) -> CustomerOut:
        # Generate CUS-XXXXX
        rand_id = f"CUS-{random.randint(10000, 99999)}"
        while db.query(Customer).filter(Customer.id == rand_id).first():
            rand_id = f"CUS-{random.randint(10000, 99999)}"

        now = datetime.now(timezone.utc)
        cust = Customer(
            id=rand_id,
            name=data.name,
            account_type=data.accountType,
            country=data.country,
            risk_score=25,
            risk_category="Low",
            status=data.status or "Active",
            joined_date=now,
            created_at=now,
        )
        db.add(cust)
        db.commit()
        db.refresh(cust)

        # Create default checking account
        acc = BankAccount(
            customer_id=rand_id,
            account_number=f"ACC-{random.randint(10000000, 99999999)}",
            account_type="Checking",
            currency="USD",
            balance=10000.0,
            status="Active",
            created_at=now,
        )
        db.add(acc)
        db.commit()

        return CustomerOut(
            id=cust.id,
            name=cust.name,
            accountType=cust.account_type,
            country=cust.country,
            transactions=0,
            risk=cust.risk_score,
            category=cust.risk_category,
            status=cust.status,
            alerts=0,
            joined=now.strftime("%b %d, %Y"),
        )

customer_service = CustomerService()

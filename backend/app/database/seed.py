import json
import random
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from app.core.security import get_password_hash
from app.database.session import SessionLocal, engine, Base
from app.detection.engine import aml_engine
from app.models.alert import Alert
from app.models.audit import AuditLog
from app.models.case import Case, CaseNote
from app.models.customer import BankAccount, Customer
from app.models.detection import DetectionResult, DetectionRule
from app.models.risk import RiskAssessment
from app.models.screening import ScreeningRecord
from app.models.transaction import Counterparty, Transaction
from app.models.user import Role, User

# Ensure tables exist
Base.metadata.create_all(bind=engine)

def seed_database():
    db: Session = SessionLocal()
    try:
        print("[*] Starting AML_System synthetic database seeding...")

        # 1. Seed Roles
        roles_data = [
            ("Admin", "Full administrative access and user management", "all"),
            ("AML Manager", "Compliance oversight, case approvals, rule tuning", "cases:approve,rules:edit,alerts:reassign"),
            ("AML Analyst", "Investigation triage, alert disposition, evidence logging", "alerts:view,alerts:resolve,cases:create,cases:update"),
            ("Viewer", "Read-only access to monitoring dashboards and reports", "view_only"),
        ]
        roles_map = {}
        for r_name, r_desc, r_perms in roles_data:
            role = db.query(Role).filter(Role.name == r_name).first()
            if not role:
                role = Role(name=r_name, description=r_desc, permissions=r_perms)
                db.add(role)
                db.commit()
                db.refresh(role)
            roles_map[r_name] = role

        # 2. Seed Users
        users_data = [
            ("admin@northstar.com", "AdminPass123!", "Admin User", "Admin"),
            ("manager@northstar.com", "ManagerPass123!", "Sarah Walker", "AML Manager"),
            ("analyst@institution.com", "Password123!", "Maya Chen", "AML Analyst"),
            ("maya.chen@northstar.com", "Password123!", "Maya Chen", "AML Analyst"),
            ("l.patel@northstar.com", "Password123!", "L. Patel", "AML Analyst"),
            ("d.okafor@northstar.com", "Password123!", "D. Okafor", "AML Analyst"),
            ("viewer@northstar.com", "ViewerPass123!", "Devon Okafor", "Viewer"),
        ]
        for email, password, full_name, r_name in users_data:
            user = db.query(User).filter(User.email == email).first()
            if not user:
                user = User(
                    email=email,
                    hashed_password=get_password_hash(password),
                    full_name=full_name,
                    role=r_name,
                    role_id=roles_map[r_name].id,
                    is_active=True,
                )
                db.add(user)
        db.commit()
        print("[+] Seeded system roles and demo users.")

        # 3. Seed Detection Rules
        rules_data = [
            ("RULE-STR-01", "Potential structuring", "Structuring", "Repeated sub-threshold deposits within 48h to avoid CTR reporting", "High", 35, {"reporting_threshold": 10000, "lower_bound": 8000, "window_hours": 48}),
            ("RULE-SMF-01", "Smurfing / Multi-party layering", "Smurfing", "Distributed transfers across distinct counterparties or accounts within 72h", "High", 30, {"window_hours": 72, "min_counterparties": 3}),
            ("RULE-VEL-01", "Transaction velocity", "Velocity", "Sharp surge in transaction frequency over short time periods", "Medium", 25, {"window_minutes": 60, "burst_threshold": 4}),
            ("RULE-AMT-01", "Unusual transaction amount", "Amount", "Transfer materially deviates from customer 90-day baseline or exceeds threshold", "Medium", 25, {"multiplier_threshold": 4.0, "absolute_high": 200000}),
            ("RULE-BEH-01", "Rapid cross-border movement", "Behavioral", "Sudden high-velocity international wires to newly added beneficiaries", "Critical", 40, {"window_hours": 2}),
            ("RULE-GEO-01", "Geographic activity anomaly", "Geographic", "Activity involving high-risk jurisdictions or offshore secrecy havens", "High", 30, {"threshold": "high_risk_list"}),
            ("RULE-CP-01", "High-risk counterparty", "Counterparty", "Payment involves entities on compliance watchlists or unlicensed MSBs", "High", 35, {"watchlist": "internal_high_risk"}),
        ]
        for rid, name, cat, desc, sev, weight, params in rules_data:
            rule = db.query(DetectionRule).filter(DetectionRule.id == rid).first()
            if not rule:
                rule = DetectionRule(
                    id=rid,
                    name=name,
                    category=cat,
                    description=desc,
                    severity=sev,
                    weight=weight,
                    is_active=True,
                    parameters=json.dumps(params),
                )
                db.add(rule)
        db.commit()
        print("[+] Seeded detection rules.")

        # 4. Seed Core Frontend Customers
        core_customers = [
            ("CUS-00814", "Northstar Imports LLC", "Commercial · Trade finance", "United States", 94, "Critical", "Under review", datetime(2021, 3, 18)),
            ("CUS-00241", "Elena Vasquez", "Individual · Premium", "United States", 88, "High", "Active", datetime(2019, 6, 2)),
            ("CUS-00908", "Pacific Crest Holdings", "Business · Corporate", "Singapore", 82, "High", "Restricted", datetime(2022, 11, 29)),
            ("CUS-00603", "James Whitmore", "Individual · Private banking", "United Kingdom", 71, "Medium", "Active", datetime(2018, 8, 11)),
            ("CUS-00197", "Baltic Logistics OÜ", "Business · SME", "Estonia", 67, "Medium", "Under review", datetime(2023, 1, 5)),
            ("CUS-00712", "Amina Diallo", "Individual · Standard", "Senegal", 59, "Medium", "Active", datetime(2024, 2, 14)),
            ("CUS-00072", "Cedar Ridge Capital", "Business · Institutional", "Switzerland", 42, "Low", "Active", datetime(2017, 7, 20)),
            ("CUS-00451", "Luca Moretti", "Individual · Standard", "Italy", 18, "Standard", "Active", datetime(2021, 9, 9)),
            ("CUS-00404", "Atlas Energy Trading", "Business · Corporate", "Azerbaijan", 91, "Critical", "Under review", datetime(2020, 4, 12)),
            ("CUS-00146", "Silverline Ventures", "Business · Venture capital", "Netherlands", 76, "High", "Active", datetime(2021, 11, 3)),
            ("CUS-00473", "Harborview Properties", "Business · Real estate", "British Virgin Islands", 86, "Critical", "Restricted", datetime(2020, 1, 15)),
            ("CUS-00566", "Maya Chen", "Individual · Standard", "Singapore", 33, "Low", "Active", datetime(2022, 5, 20)),
        ]

        customer_objs = {}
        for cid, name, acct_type, country, risk, cat, status, joined in core_customers:
            cust = db.query(Customer).filter(Customer.id == cid).first()
            if not cust:
                cust = Customer(
                    id=cid,
                    name=name,
                    account_type=acct_type,
                    country=country,
                    risk_score=risk,
                    risk_category=cat,
                    status=status,
                    joined_date=joined,
                )
                db.add(cust)
                db.flush()
                # Create bank account
                acc = BankAccount(
                    customer_id=cid,
                    account_number=f"ACC-{random.randint(10000000, 99999999)}",
                    account_type="Corporate" if "Business" in acct_type or "Commercial" in acct_type else "Checking",
                    currency="USD",
                    balance=float(random.randint(50000, 5000000)),
                    status="Active",
                )
                db.add(acc)
            customer_objs[cid] = cust

        # Generate additional synthetic customers to exceed 100
        countries_pool = [
            "United States", "United Kingdom", "Germany", "France", "Canada", "Singapore",
            "Switzerland", "Japan", "Australia", "Netherlands", "United Arab Emirates",
            "Hong Kong", "Italy", "Spain", "Sweden", "South Korea", "Estonia", "Latvia"
        ]
        types_pool = [
            "Individual · Standard", "Individual · Premium", "Individual · Private banking",
            "Business · SME", "Business · Corporate", "Commercial · Trade finance",
            "Business · Institutional", "Business · Technology", "Business · Consulting"
        ]
        first_names = ["Alexander", "Beatrice", "Carlos", "Dmitri", "Emma", "Farhan", "Grace", "Hiroshi", "Isabella", "Julian", "Katarina", "Liam", "Mei", "Nikolai", "Olivia", "Pavel", "Quinn", "Rashid", "Sofia", "Tariq", "Uma", "Viktor", "Wendy", "Xavier", "Yuki", "Zainab"]
        last_names = ["Smith", "Tanaka", "Müller", "Dubois", "Petrov", "Santos", "Novak", "O'Connor", "Johansson", "Al-Mansoor", "Kowalski", "Bauer", "Popov", "Rossi", "Bergman", "Nakamura", "Van Dijk", "Kim", "Larsson", "Fischer"]
        company_names = ["Apex Logistics", "Beacon Financial", "Catalyst Dynamics", "Delta Maritime", "Echo Trading", "Falcon Global", "Genesis Holdings", "Horizon Imports", "Imperial Freight", "Jupiter Capital", "Kestrel Marine", "Luminary Tech", "Monarch Ventures", "Nexus Industrial", "Orion Resources", "Pinnacle Advisory", "Quantum Commodities", "Redwood Partners", "Summit Engineering", "Titan Energy", "Vanguard Chemical", "Zenith Aerospace"]

        existing_count = db.query(Customer).count()
        needed_customers = max(0, 110 - existing_count)

        for i in range(needed_customers):
            c_num = 1000 + i
            cid = f"CUS-0{c_num}"
            is_company = random.random() < 0.45
            if is_company:
                name = f"{random.choice(company_names)} {random.choice(['LLC', 'Inc', 'GmbH', 'Ltd', 'Group'])}"
                acct_type = random.choice([t for t in types_pool if "Business" in t or "Commercial" in t])
            else:
                name = f"{random.choice(first_names)} {random.choice(last_names)}"
                acct_type = random.choice([t for t in types_pool if "Individual" in t])

            country = random.choice(countries_pool)
            risk = random.choices([random.randint(5, 29), random.randint(30, 59), random.randint(60, 79), random.randint(80, 95)], weights=[60, 25, 10, 5])[0]
            cat = "Critical" if risk >= 80 else "High" if risk >= 60 else "Medium" if risk >= 30 else "Low"
            status = "Restricted" if cat == "Critical" and random.random() < 0.5 else "Under review" if cat in ["Critical", "High"] and random.random() < 0.4 else "Active"
            joined = datetime.now(timezone.utc) - timedelta(days=random.randint(60, 2000))

            cust = Customer(
                id=cid,
                name=name,
                account_type=acct_type,
                country=country,
                risk_score=risk,
                risk_category=cat,
                status=status,
                joined_date=joined,
            )
            db.add(cust)
            db.flush()
            acc = BankAccount(
                customer_id=cid,
                account_number=f"ACC-{random.randint(10000000, 99999999)}",
                account_type="Checking",
                currency="USD",
                balance=float(random.randint(10000, 800000)),
                status="Active",
            )
            db.add(acc)
            customer_objs[cid] = cust

        db.commit()
        print(f"[+] Total customers in database: {db.query(Customer).count()}.")

        # 5. Seed Core Baseline Transactions from mock-data
        core_txns = [
            ("TXN-9042187", "Northstar Imports LLC", "CUS-00814", "Meridian Trade Group", "CUS-00418", 48250, "USD", "International wire", "Hong Kong", 94, "New", "09:42:18", "Rapid cross-border movement"),
            ("TXN-9042179", "Elena Vasquez", "CUS-00241", "Vasquez Consulting Ltd", "CUS-00891", 9850, "USD", "Wire transfer", "United Kingdom", 88, "In review", "09:38:51", "Potential structuring"),
            ("TXN-9042151", "Pacific Crest Holdings", "CUS-00908", "Al Noor Exchange", "CUS-00302", 125000, "EUR", "SWIFT transfer", "United Arab Emirates", 82, "Escalated", "09:31:06", "High-risk counterparty"),
            ("TXN-9042132", "James Whitmore", "CUS-00603", "Whitmore Family Trust", "CUS-00604", 24500, "USD", "ACH transfer", "United States", 71, "New", "09:24:43", "Unusual transaction amount"),
            ("TXN-9042104", "Baltic Logistics OÜ", "CUS-00197", "Danube Freight GmbH", "CUS-00278", 76500, "GBP", "International wire", "Latvia", 67, "In review", "09:17:12", "Transaction velocity"),
            ("TXN-9042088", "Amina Diallo", "CUS-00712", "Sahara Commodities SARL", "CUS-00319", 7400, "USD", "Wire transfer", "Senegal", 59, "New", "09:11:34", "Geographic activity anomaly"),
            ("TXN-9042059", "Cedar Ridge Capital", "CUS-00072", "Stonegate Partners", "CUS-00903", 210000, "USD", "SWIFT transfer", "Switzerland", 42, "Resolved", "09:04:27", "Unusual transaction amount"),
            ("TXN-9042011", "Luca Moretti", "CUS-00451", "Moretti Design Studio", "CUS-00460", 3200, "EUR", "Card payment", "Italy", 18, "Resolved", "08:56:03", "Behavioral baseline deviation"),
            ("TXN-9041986", "Atlas Energy Trading", "CUS-00404", "Caspian Petrochem FZE", "CUS-00952", 87500, "USD", "International wire", "Azerbaijan", 91, "New", "08:49:19", "High-risk counterparty"),
            ("TXN-9041941", "Silverline Ventures", "CUS-00146", "Silverline Holdings BV", "CUS-00149", 12100, "EUR", "Wire transfer", "Netherlands", 76, "In review", "08:42:55", "Potential structuring"),
            ("TXN-9041902", "Harborview Properties", "CUS-00473", "Crown Isle Realty", "CUS-00622", 350000, "USD", "SWIFT transfer", "British Virgin Islands", 86, "Escalated", "08:35:42", "Unusual geographic activity"),
            ("TXN-9041865", "Maya Chen", "CUS-00566", "Chen Family Office", "CUS-00571", 6700, "USD", "ACH transfer", "Singapore", 33, "Resolved", "08:28:10", "Transaction velocity"),
        ]

        now = datetime.now(timezone.utc)
        for tid, sender, sid, receiver, rid, amt, curr, t_type, country, risk, status, t_str, rule in core_txns:
            tx = db.query(Transaction).filter(Transaction.id == tid).first()
            if not tx:
                tx = Transaction(
                    id=tid,
                    sender=sender,
                    sender_id=sid,
                    receiver=receiver,
                    receiver_id=rid,
                    amount=amt,
                    currency=curr,
                    type=t_type,
                    country=country,
                    risk=risk,
                    status=status,
                    time_str=t_str,
                    rule=rule,
                    timestamp=now - timedelta(minutes=random.randint(5, 120)),
                )
                db.add(tx)
        db.commit()

        # 6. Seed additional synthetic transactions up to 520+
        existing_txns = db.query(Transaction).count()
        needed_txns = max(0, 520 - existing_txns)
        all_customers = db.query(Customer).all()
        txn_types = ["Wire transfer", "International wire", "SWIFT transfer", "ACH transfer", "Card payment"]
        currencies = ["USD", "EUR", "GBP", "CAD", "CHF", "SGD", "AED", "HKD"]

        # Intentionally create structuring and velocity patterns
        for i in range(needed_txns):
            t_num = 9041800 - i
            tid = f"TXN-{t_num}"
            cust = random.choice(all_customers)
            receiver_cust = random.choice(all_customers)
            while receiver_cust.id == cust.id:
                receiver_cust = random.choice(all_customers)

            # Generate varying patterns:
            # 1. 5% Structuring: $9,200 - $9,950
            # 2. 5% High value: $220,000 - $850,000
            # 3. 5% High-risk country: BVI, Azerbaijan, UAE, Senegal
            # 4. 85% Normal random: $150 - $45,000
            pattern_dice = random.random()
            if pattern_dice < 0.06:
                amt = float(random.choice([9200, 9450, 9600, 9750, 9800, 9850, 9900]))
                country = cust.country
                tx_type = random.choice(["Wire transfer", "International wire"])
            elif pattern_dice < 0.12:
                amt = float(random.randint(180000, 850000))
                country = random.choice(["British Virgin Islands", "Switzerland", "United Arab Emirates", "Hong Kong"])
                tx_type = "SWIFT transfer"
            elif pattern_dice < 0.18:
                amt = float(random.randint(12000, 95000))
                country = random.choice(["Azerbaijan", "British Virgin Islands", "United Arab Emirates", "Senegal", "Hong Kong"])
                tx_type = "International wire"
            else:
                amt = float(random.randint(250, 38000))
                country = cust.country
                tx_type = random.choice(txn_types)

            curr = "USD" if country == "United States" else "EUR" if country in ["Germany", "France", "Italy", "Netherlands"] else "GBP" if country == "United Kingdom" else random.choice(currencies)
            t_time = now - timedelta(hours=random.randint(1, 72), minutes=random.randint(0, 59))
            t_str = t_time.strftime("%H:%M:%S")

            tx = Transaction(
                id=tid,
                sender=cust.name,
                sender_id=cust.id,
                receiver=receiver_cust.name,
                receiver_id=receiver_cust.id,
                amount=amt,
                currency=curr,
                type=tx_type,
                country=country,
                risk=15,
                status="New",
                time_str=t_str,
                rule="None",
                timestamp=t_time,
            )

            # Run engine evaluation for accurate explainable score & triggered rule
            eval_res = aml_engine.evaluate_transaction(tx)
            tx.risk = eval_res.risk_score
            tx.rule = eval_res.primary_rule
            tx.status = "In review" if eval_res.should_alert else "New"
            db.add(tx)

        db.commit()
        print(f"[+] Total transactions in database: {db.query(Transaction).count()}.")

        # 7. Seed Core Baseline Alerts
        core_alerts = [
            ("ALT-2026-04182", "TXN-9042187", "Northstar Imports LLC", "Rapid cross-border movement", 94, "Critical", "Unassigned", "New", "09:42:18", "Four outgoing wires totaling $182,400 were sent to newly added beneficiaries within 22 minutes. Recipient jurisdiction differs from the customer’s established trade corridor."),
            ("ALT-2026-04179", "TXN-9042179", "Elena Vasquez", "Potential structuring", 88, "High", "M. Chen", "In review", "09:38:51", "Three deposits fell just below the $10,000 reporting threshold over a 48-hour period across two branches."),
            ("ALT-2026-04151", "TXN-9042151", "Pacific Crest Holdings", "High-risk counterparty", 82, "High", "D. Okafor", "Escalated", "09:31:06", "Payment destination is associated with a high-risk intermediary network and has no prior relationship to this customer."),
            ("ALT-2026-04132", "TXN-9042132", "James Whitmore", "Unusual transaction amount", 71, "Medium", "L. Patel", "New", "09:24:43", "Transfer is 6.4× above the customer’s 90-day median outgoing payment and is directed to a recently opened related account."),
            ("ALT-2026-04104", "TXN-9042104", "Baltic Logistics OÜ", "Transaction velocity", 67, "Medium", "S. Walker", "In review", "09:17:12", "Eight outbound payments were initiated within 35 minutes, representing a 4.2× increase over the normal daily frequency."),
            ("ALT-2026-04088", "TXN-9042088", "Amina Diallo", "Geographic activity anomaly", 59, "Low", "Unassigned", "New", "09:11:34", "Transaction originates from a location not seen on the account in the previous 12 months."),
        ]
        for aid, txid, cust, rule, risk, sev, analyst, status, t_str, rat in core_alerts:
            alt = db.query(Alert).filter(Alert.id == aid).first()
            if not alt:
                alt = Alert(
                    id=aid,
                    transaction_id=txid,
                    customer=cust,
                    rule=rule,
                    risk=risk,
                    severity=sev,
                    analyst=analyst,
                    status=status,
                    time=t_str,
                    rationale=rat,
                )
                db.add(alt)
        db.commit()

        # Generate alerts for flagged transactions in DB
        flagged_txns = db.query(Transaction).filter(Transaction.risk >= 60).limit(40).all()
        for ftx in flagged_txns:
            existing = db.query(Alert).filter(Alert.transaction_id == ftx.id).first()
            if not existing:
                sev = "Critical" if ftx.risk >= 80 else "High" if ftx.risk >= 60 else "Medium"
                alt_id = f"ALT-2026-{random.randint(10000, 99999)}"
                new_a = Alert(
                    id=alt_id,
                    transaction_id=ftx.id,
                    customer=ftx.sender,
                    customer_id=ftx.sender_id,
                    rule=ftx.rule if ftx.rule != "None" else "Unusual transaction amount",
                    risk=ftx.risk,
                    severity=sev,
                    analyst=random.choice(["M. Chen", "L. Patel", "D. Okafor", "S. Walker", "Unassigned"]),
                    status=random.choice(["New", "In review", "Escalated"]),
                    time=ftx.time_str or "09:15:00",
                    rationale=f"Transaction of {ftx.currency} {ftx.amount:,.2f} to {ftx.receiver} in {ftx.country} triggered rule '{ftx.rule}'.",
                )
                db.add(new_a)
        db.commit()
        print(f"[+] Total alerts in database: {db.query(Alert).count()}.")

        # 8. Seed Core Baseline Cases
        core_cases = [
            ("CAS-2026-00847", "Northstar Imports · Cross-border movement", "Critical", "Layering", "M. Chen", "Nov 27, 2026", "Nov 30, 2026", "In progress", "Northstar Imports LLC", "TXN-9042187"),
            ("CAS-2026-00842", "Vasquez · Repeated sub-threshold deposits", "High", "Structuring", "L. Patel", "Nov 26, 2026", "Dec 02, 2026", "Open", "Elena Vasquez", "TXN-9042179"),
            ("CAS-2026-00831", "Pacific Crest · Counterparty review", "High", "High-risk counterparty", "D. Okafor", "Nov 24, 2026", "Dec 01, 2026", "In progress", "Pacific Crest Holdings", "TXN-9042151"),
            ("CAS-2026-00816", "Baltic Logistics · Payment velocity", "Medium", "Velocity", "S. Walker", "Nov 22, 2026", "Dec 04, 2026", "Open", "Baltic Logistics OÜ", "TXN-9042104"),
            ("CAS-2026-00794", "Harborview · Beneficial ownership review", "High", "Geographic risk", "M. Chen", "Nov 19, 2026", "Nov 28, 2026", "Escalated", "Harborview Properties", "TXN-9041902"),
        ]
        for cid, title, priority, cat, analyst, created, due, status, customer, txn in core_cases:
            c = db.query(Case).filter(Case.id == cid).first()
            if not c:
                c = Case(
                    id=cid,
                    title=title,
                    priority=priority,
                    category=cat,
                    analyst=analyst,
                    created=created,
                    due=due,
                    status=status,
                    customer=customer,
                    transaction=txn,
                )
                db.add(c)
                db.flush()
                # Add default notes
                note1 = CaseNote(
                    case_id=cid,
                    analyst=analyst,
                    note="Initial compliance triage complete. Flagged for enhanced due diligence.",
                )
                db.add(note1)
        db.commit()
        print(f"[+] Total cases in database: {db.query(Case).count()}.")

        # 9. Seed Core Baseline Detections
        core_detections = [
            ("Structuring", "Repeated transactions potentially designed to avoid reporting thresholds.", ["3 deposits within 48 hours", "Each transaction below $10,000", "Aggregate exceeds $25,000"], "High", 88, "TXN-9042179", "09:38:51", "Three cash deposits of $9,850, $9,600, and $9,750 were made over two days. Their combined value is materially above the reporting threshold."),
            ("Rapid cross-border movement", "Funds move through newly added international beneficiaries at unusual speed.", ["4 outbound wires in 22 minutes", "Beneficiary added within 24 hours", "Unseen destination corridor"], "Critical", 94, "TXN-9042187", "09:42:18", "Recent beneficiary changes and a compressed series of wires exceed this customer’s established activity pattern."),
            ("Transaction velocity", "A sharp increase in transaction frequency over the customer baseline.", ["8 payments within 35 minutes", "4.2× normal daily frequency"], "Medium", 67, "TXN-9042104", "09:17:12", "Payment frequency is significantly above the rolling 90-day profile for this customer."),
            ("Unusual transaction amount", "A payment is materially different from the customer’s historic transaction profile.", ["6.4× 90-day median", "Newly opened linked account"], "Medium", 71, "TXN-9042132", "09:24:43", "The payment is an outlier compared with the account’s normal activity and is directed to a recently opened linked account."),
            ("High-risk counterparty", "Payment involves a counterparty with elevated internal risk indicators.", ["Elevated intermediary network", "No prior relationship"], "High", 82, "TXN-9042151", "09:31:06", "The receiving institution is connected to a high-risk intermediary network and has no observed historical link to this customer."),
        ]
        for name, desc, conds, sev, score, txid, t_str, rat in core_detections:
            r_obj = db.query(DetectionRule).filter(DetectionRule.name.ilike(f"%{name}%")).first()
            rid = r_obj.id if r_obj else "RULE-STR-01"
            det = DetectionResult(
                rule_id=rid,
                rule_name=name,
                transaction_id=txid,
                severity=sev,
                score=score,
                conditions_triggered=json.dumps(conds),
                rationale=rat,
                time_str=t_str,
            )
            db.add(det)
        db.commit()

        # 10. Seed Screening Records
        screening_data = [
            ("Northstar Trade Holdings", "Business", "Hong Kong", 92, "Synthetic Watchlist A", "Needs review", "Northstar Imports LLC"),
            ("Elena M. Vasquez", "Individual", "United States", 74, "Synthetic PEP sample", "Possible match", "Elena Vasquez"),
            ("Pacific Crest Trading Ltd", "Business", "Singapore", 61, "Synthetic Adverse Media", "Cleared", "Pacific Crest Holdings"),
            ("Whitmore International Ltd", "Business", "United Kingdom", 58, "Synthetic Watchlist B", "Cleared", "James Whitmore"),
            ("Al Noor Financial Exchange", "Business", "United Arab Emirates", 95, "Synthetic Sanctions List", "Needs review", "Al Noor Exchange"),
            ("Caspian Petrochemical FZE", "Business", "Azerbaijan", 89, "Synthetic Watchlist A", "Needs review", "Atlas Energy Trading"),
            ("Crown Isle Properties Ltd", "Business", "British Virgin Islands", 84, "Synthetic Offshore Watchlist", "Needs review", "Harborview Properties"),
        ]
        from app.services.screening_service import normalize_name
        for name, kind, country, score, source, status, cust in screening_data:
            rec = db.query(ScreeningRecord).filter(ScreeningRecord.name == name).first()
            if not rec:
                rec = ScreeningRecord(
                    name=name,
                    kind=kind,
                    country=country,
                    score=score,
                    source=source,
                    status=status,
                    customer=cust,
                    normalized_name=normalize_name(name),
                )
                db.add(rec)
        db.commit()

        # 11. Seed Audit Events
        audit_events = [
            ("M. Chen", "Escalated alert", "ALT-2026-04151", "09:46:02", "Escalated high-risk counterparty review to investigation."),
            ("L. Patel", "Added analyst note", "CAS-2026-00842", "09:40:28", "Requested prior 90-day cash deposit history."),
            ("D. Okafor", "Updated case status", "CAS-2026-00831", "09:33:14", "Changed status from Open to In progress."),
            ("S. Walker", "Reviewed transaction", "TXN-9042104", "09:19:51", "Reviewed velocity alert and attached payment schedule."),
            ("M. Chen", "Executed screening", "Northstar Imports LLC", "08:50:11", "Screened customer against synthetic watchlist."),
            ("System", "Generated alert", "ALT-2026-04182", "08:42:20", "Automated AML alert triggered on rapid cross-border movement."),
        ]
        for analyst, action, resource, t_str, desc in audit_events:
            entry = AuditLog(
                analyst=analyst,
                action=action,
                resource=resource,
                time=t_str,
                description=desc,
            )
            db.add(entry)
        db.commit()

        print("[✓] AML_System database seeding completed successfully!")
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()

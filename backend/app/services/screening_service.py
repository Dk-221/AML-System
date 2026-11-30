from datetime import datetime, timezone
import re
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.screening import ScreeningRecord
from app.schemas.screening import ScreeningMatchOut, ScreeningRequest
from app.services.audit_service import audit_service

def normalize_name(name: str) -> str:
    cleaned = name.lower()
    # Strip common corporate suffixes & prefixes
    suffixes = [
        "llc", "inc", "corp", "corporation", "ltd", "limited", "gmbh", "oü", "sarl", "fze",
        "bv", "sa", "plc", "co", "company", "holdings", "group", "partners", "trading"
    ]
    for s in suffixes:
        cleaned = re.sub(rf"\b{s}\b", "", cleaned)
    # Remove non-alphanumeric chars
    cleaned = re.sub(r"[^a-z0-9\s]", "", cleaned)
    return " ".join(cleaned.split())

def calculate_similarity(s1: str, s2: str) -> int:
    norm1 = normalize_name(s1)
    norm2 = normalize_name(s2)
    if norm1 == norm2:
        return 100
    if not norm1 or not norm2:
        return 0

    # Token overlap
    tokens1 = set(norm1.split())
    tokens2 = set(norm2.split())
    if not tokens1 or not tokens2:
        return 0

    intersection = tokens1.intersection(tokens2)
    union = tokens1.union(tokens2)
    jaccard = len(intersection) / len(union)

    # Substring match bonus
    sub_bonus = 0.2 if (norm1 in norm2 or norm2 in norm1) else 0.0

    score = int(min(1.0, (jaccard * 0.8 + sub_bonus)) * 100)
    return max(0, min(99, score))

class ScreeningService:
    @staticmethod
    def search_screening(
        db: Session,
        query: Optional[str] = None,
        kind: Optional[str] = None,
        country: Optional[str] = None,
        limit: int = 50,
    ) -> List[ScreeningMatchOut]:
        q = db.query(ScreeningRecord)

        if country and country != "Any country":
            q = q.filter(ScreeningRecord.country == country)
        if kind and kind != "Any type":
            q = q.filter(ScreeningRecord.kind == kind)

        records = q.all()

        results = []
        q_norm = normalize_name(query or "") if query else ""

        for r in records:
            if not query:
                results.append(
                    ScreeningMatchOut(
                        name=r.name,
                        kind=r.kind,
                        country=r.country,
                        score=r.score,
                        source=r.source,
                        status=r.status,
                        customer=r.customer,
                    )
                )
                continue

            # Calculate on-the-fly similarity
            sim = calculate_similarity(query, r.name)
            searchable_text = f"{r.name} {r.country} {r.customer}".lower()

            if query.lower() in searchable_text or sim >= 40:
                final_score = max(r.score, sim)
                results.append(
                    ScreeningMatchOut(
                        name=r.name,
                        kind=r.kind,
                        country=r.country,
                        score=final_score,
                        source=r.source,
                        status=r.status,
                        customer=r.customer,
                    )
                )

        results.sort(key=lambda x: x.score, reverse=True)
        return results[:limit]

    @staticmethod
    def screen_entity(db: Session, req: ScreeningRequest, current_analyst: str = "Analyst") -> List[ScreeningMatchOut]:
        results = ScreeningService.search_screening(db, query=req.name, kind=req.kind, country=req.country)
        audit_service.log_event(
            db,
            analyst=current_analyst,
            action="Executed screening",
            resource=req.name,
            description=f"Screened subject '{req.name}' ({req.kind}) against synthetic watchlist database. Found {len(results)} potential matches.",
        )
        return results

screening_service = ScreeningService()

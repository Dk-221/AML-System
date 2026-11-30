from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from app.models.transaction import Transaction

@dataclass
class RuleEvaluationResult:
    triggered: bool
    rule_id: str
    rule_name: str
    description: str
    severity: str  # Critical, High, Medium, Low
    risk_score_contribution: int
    conditions_triggered: List[str] = field(default_factory=list)
    rationale: str = ""
    related_transaction_ids: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

class BaseDetectionRule(ABC):
    rule_id: str
    name: str
    category: str
    description: str
    default_severity: str = "Medium"
    default_weight: int = 20

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}

    @abstractmethod
    def evaluate(
        self,
        current_transaction: Transaction,
        customer_history: List[Transaction],
    ) -> RuleEvaluationResult:
        """Evaluates rule logic on current transaction and customer history."""
        pass

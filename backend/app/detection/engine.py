from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List, Optional
from app.detection.rules.base import BaseDetectionRule, RuleEvaluationResult
from app.detection.rules.behavioral import BehavioralAnomalyRule
from app.detection.rules.counterparty import CounterpartyRiskRule
from app.detection.rules.geographic import GeographicRiskRule
from app.detection.rules.smurfing import SmurfingRule
from app.detection.rules.structuring import StructuringRule
from app.detection.rules.unusual_amount import UnusualAmountRule
from app.detection.rules.velocity import VelocityRule
from app.models.transaction import Transaction

@dataclass
class RiskScoringResult:
    risk_score: int
    risk_level: str  # "Low", "Medium", "High", "Critical"
    primary_rule: str
    primary_severity: str
    triggered_rules: List[RuleEvaluationResult] = field(default_factory=list)
    explanation: str = ""
    should_alert: bool = False

class AMLDetectionEngine:
    """
    Deterministic, explainable AML monitoring & risk scoring engine.
    Applies configurable scenario rules across transaction parameters and historical customer baselines.
    """

    def __init__(self):
        self.rules: List[BaseDetectionRule] = [
            StructuringRule(),
            SmurfingRule(),
            VelocityRule(),
            UnusualAmountRule(),
            BehavioralAnomalyRule(),
            GeographicRiskRule(),
            CounterpartyRiskRule(),
        ]

    def evaluate_transaction(
        self,
        transaction: Transaction,
        customer_history: Optional[List[Transaction]] = None,
    ) -> RiskScoringResult:
        history = customer_history or []
        triggered: List[RuleEvaluationResult] = []

        # Base initial baseline risk score for standard transactions
        base_score = 15

        for rule in self.rules:
            result = rule.evaluate(transaction, history)
            if result.triggered:
                triggered.append(result)

        if not triggered:
            return RiskScoringResult(
                risk_score=base_score,
                risk_level="Low",
                primary_rule="None",
                primary_severity="Low",
                triggered_rules=[],
                explanation="Normal transaction profile. No scenario threshold indicators triggered.",
                should_alert=False,
            )

        # Calculate explainable score:
        # Sum of contributions capped at 98 (unless sanctions/critical, which hits 94-98)
        accumulated_score = base_score + sum(r.risk_score_contribution for r in triggered)
        
        # Severity ranking
        severity_order = {"Critical": 4, "High": 3, "Medium": 2, "Low": 1}
        sorted_by_severity = sorted(
            triggered,
            key=lambda r: (severity_order.get(r.severity, 0), r.risk_score_contribution),
            reverse=True,
        )

        primary = sorted_by_severity[0]
        
        # Determine risk level & score clamping
        if any(r.severity == "Critical" for r in triggered) or accumulated_score >= 80:
            risk_level = "Critical"
            risk_score = min(98, max(82, accumulated_score))
        elif any(r.severity == "High" for r in triggered) or accumulated_score >= 60:
            risk_level = "High"
            risk_score = min(79, max(60, accumulated_score))
        elif accumulated_score >= 30:
            risk_level = "Medium"
            risk_score = min(59, max(30, accumulated_score))
        else:
            risk_level = "Low"
            risk_score = min(29, accumulated_score)

        rule_names = [r.rule_name for r in triggered]
        explanation = (
            f"Flagged by {len(triggered)} monitoring rule(s): {', '.join(rule_names)}. "
            f"Primary trigger: '{primary.rule_name}' ({primary.severity} severity). "
            f"{primary.rationale}"
        )

        # Alert if High or Critical, or score >= 60
        should_alert = risk_level in ["Critical", "High"] or risk_score >= 60

        return RiskScoringResult(
            risk_score=risk_score,
            risk_level=risk_level,
            primary_rule=primary.rule_name,
            primary_severity=primary.severity,
            triggered_rules=triggered,
            explanation=explanation,
            should_alert=should_alert,
        )

# Global engine instance
aml_engine = AMLDetectionEngine()

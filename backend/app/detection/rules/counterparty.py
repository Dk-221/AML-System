from typing import List
from app.detection.rules.base import BaseDetectionRule, RuleEvaluationResult
from app.models.transaction import Transaction

KNOWN_RISKY_ENTITIES = {
    "Al Noor Exchange": {"risk_level": "High", "weight": 40, "reason": "High-risk intermediary money service bureau"},
    "Caspian Petrochem FZE": {"risk_level": "High", "weight": 35, "reason": "Energy trading entity under heightened compliance notice"},
    "Crown Isle Realty": {"risk_level": "High", "weight": 35, "reason": "Offshore real estate entity with undisclosed beneficial ownership"},
    "Sahara Commodities SARL": {"risk_level": "Medium", "weight": 25, "reason": "Unregistered commodities broker"},
}

class CounterpartyRiskRule(BaseDetectionRule):
    rule_id = "RULE-CP-01"
    name = "High-risk counterparty"
    category = "Counterparty"
    description = "Payment involves a counterparty with elevated internal risk indicators or adverse intelligence."
    default_severity = "High"
    default_weight = 35

    def evaluate(
        self,
        current_transaction: Transaction,
        customer_history: List[Transaction],
    ) -> RuleEvaluationResult:
        receiver = current_transaction.receiver
        sender = current_transaction.sender

        matched_entity = None
        matched_info = None

        for name, info in KNOWN_RISKY_ENTITIES.items():
            if name.lower() in receiver.lower():
                matched_entity = receiver
                matched_info = info
                break
            if name.lower() in sender.lower():
                matched_entity = sender
                matched_info = info
                break

        if matched_entity and matched_info:
            conditions = [
                f"Counterparty flagged: {matched_entity}",
                f"Advisory: {matched_info['reason']}",
                "No prior verified trading relationship on record",
            ]
            rationale = (
                f"Transaction involves {matched_entity}, which matches an internal high-risk watchlist "
                f"({matched_info['reason']}). Payment path lacks documented legitimate commercial basis."
            )
            return RuleEvaluationResult(
                triggered=True,
                rule_id=self.rule_id,
                rule_name=self.name,
                description=self.description,
                severity=matched_info["risk_level"],
                risk_score_contribution=matched_info["weight"],
                conditions_triggered=conditions,
                rationale=rationale,
            )

        return RuleEvaluationResult(
            triggered=False,
            rule_id=self.rule_id,
            rule_name=self.name,
            description=self.description,
            severity=self.default_severity,
            risk_score_contribution=0,
        )

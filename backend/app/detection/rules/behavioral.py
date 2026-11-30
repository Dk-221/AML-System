from datetime import datetime, timedelta, timezone
from typing import List
from app.detection.rules.base import BaseDetectionRule, RuleEvaluationResult
from app.models.transaction import Transaction

class BehavioralAnomalyRule(BaseDetectionRule):
    rule_id = "RULE-BEH-01"
    name = "Rapid cross-border movement"
    category = "Behavioral"
    description = "Funds move through newly active international beneficiaries at unusual speed or deviate from established profile."
    default_severity = "Critical"
    default_weight = 40

    def evaluate(
        self,
        current_transaction: Transaction,
        customer_history: List[Transaction],
    ) -> RuleEvaluationResult:
        is_international = current_transaction.type in ["International wire", "SWIFT transfer"] or (
            current_transaction.country and current_transaction.country not in ["United States", "US"]
        )

        now = current_transaction.timestamp or datetime.now(timezone.utc)
        if now.tzinfo is None:
            now = now.replace(tzinfo=timezone.utc)
        window_start = now - timedelta(hours=2)

        recent_outbound = [
            tx for tx in customer_history
            if tx.id != current_transaction.id
            and tx.timestamp
            and (tx.timestamp.replace(tzinfo=timezone.utc) if tx.timestamp.tzinfo is None else tx.timestamp) >= window_start
            and tx.type in ["International wire", "SWIFT transfer", "Wire transfer"]
        ]

        # Check if recipient country differs from historical profile
        historical_countries = {tx.country for tx in customer_history if tx.country}
        is_new_corridor = bool(current_transaction.country and current_transaction.country not in historical_countries and len(historical_countries) >= 2)

        if is_international and (len(recent_outbound) >= 2 or (is_new_corridor and current_transaction.amount > 30000)):
            total_sum = sum(tx.amount for tx in recent_outbound) + current_transaction.amount
            conditions = [
                f"{len(recent_outbound) + 1} outbound international transfers within 2 hours",
                f"Combined cross-border volume ${total_sum:,.2f}",
            ]
            if is_new_corridor:
                conditions.append(f"Destination corridor ({current_transaction.country}) differs from historical profile")

            rationale = (
                f"Rapid burst of international payments ({len(recent_outbound) + 1} transfers totaling "
                f"${total_sum:,.2f}) directed to cross-border counterparties in compressed timeframe. "
                f"Pattern is characteristic of layering or rapid fund flight."
            )
            return RuleEvaluationResult(
                triggered=True,
                rule_id=self.rule_id,
                rule_name=self.name,
                description=self.description,
                severity=self.default_severity,
                risk_score_contribution=self.default_weight,
                conditions_triggered=conditions,
                rationale=rationale,
                related_transaction_ids=[tx.id for tx in recent_outbound],
            )

        return RuleEvaluationResult(
            triggered=False,
            rule_id=self.rule_id,
            rule_name=self.name,
            description=self.description,
            severity=self.default_severity,
            risk_score_contribution=0,
        )

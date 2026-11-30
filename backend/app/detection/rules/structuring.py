from datetime import datetime, timedelta, timezone
from typing import List
from app.detection.rules.base import BaseDetectionRule, RuleEvaluationResult
from app.models.transaction import Transaction

class StructuringRule(BaseDetectionRule):
    rule_id = "RULE-STR-01"
    name = "Potential structuring"
    category = "Structuring"
    description = "Repeated transactions potentially designed to avoid cash transaction reporting thresholds ($10,000)."
    default_severity = "High"
    default_weight = 35

    def evaluate(
        self,
        current_transaction: Transaction,
        customer_history: List[Transaction],
    ) -> RuleEvaluationResult:
        threshold = self.config.get("reporting_threshold", 10000.0)
        lower_bound = self.config.get("lower_bound", 8000.0)
        window_hours = self.config.get("window_hours", 48)

        amount = current_transaction.amount
        is_sub_threshold = lower_bound <= amount < threshold

        # Check transactions within time window
        now = current_transaction.timestamp or datetime.now(timezone.utc)
        if now.tzinfo is None:
            now = now.replace(tzinfo=timezone.utc)

        window_start = now - timedelta(hours=window_hours)
        recent_txns = [
            tx for tx in customer_history
            if tx.id != current_transaction.id
            and tx.timestamp
            and (tx.timestamp.replace(tzinfo=timezone.utc) if tx.timestamp.tzinfo is None else tx.timestamp) >= window_start
            and lower_bound <= tx.amount < threshold
        ]

        conditions = []
        if is_sub_threshold:
            conditions.append(f"Current transfer of ${amount:,.2f} is just below the ${threshold:,.0f} reporting threshold")

        related_ids = [tx.id for tx in recent_txns]
        if recent_txns and is_sub_threshold:
            total_sum = amount + sum(tx.amount for tx in recent_txns)
            conditions.append(f"{len(recent_txns) + 1} deposits within {window_hours} hours totaling ${total_sum:,.2f}")
            conditions.append("Each transaction is below $10,000")
            if total_sum > 25000:
                conditions.append("Aggregate exceeds $25,000")

            rationale = (
                f"Multiple cash/wire deposits (count: {len(recent_txns) + 1}) fell just below the "
                f"${threshold:,.0f} reporting threshold within {window_hours} hours. Combined total is "
                f"${total_sum:,.2f}, indicating possible structuring to evade regulatory reporting."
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
                related_transaction_ids=related_ids,
            )
        elif is_sub_threshold:
            # Single sub-threshold transfer close to 10k
            conditions.append("Single transfer within 10% of reporting threshold")
            rationale = (
                f"Transfer of ${amount:,.2f} is suspiciously close to the ${threshold:,.0f} currency transaction "
                f"reporting limit. Requires review against customer profile."
            )
            return RuleEvaluationResult(
                triggered=True,
                rule_id=self.rule_id,
                rule_name=self.name,
                description=self.description,
                severity="Medium",
                risk_score_contribution=20,
                conditions_triggered=conditions,
                rationale=rationale,
                related_transaction_ids=related_ids,
            )

        return RuleEvaluationResult(
            triggered=False,
            rule_id=self.rule_id,
            rule_name=self.name,
            description=self.description,
            severity=self.default_severity,
            risk_score_contribution=0,
        )

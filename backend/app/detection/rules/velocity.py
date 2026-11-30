from datetime import datetime, timedelta, timezone
from typing import List
from app.detection.rules.base import BaseDetectionRule, RuleEvaluationResult
from app.models.transaction import Transaction

class VelocityRule(BaseDetectionRule):
    rule_id = "RULE-VEL-01"
    name = "Transaction velocity"
    category = "Velocity"
    description = "A sharp increase in transaction frequency over short time periods or customer baseline."
    default_severity = "Medium"
    default_weight = 25

    def evaluate(
        self,
        current_transaction: Transaction,
        customer_history: List[Transaction],
    ) -> RuleEvaluationResult:
        window_minutes = self.config.get("window_minutes", 60)
        burst_threshold = self.config.get("burst_threshold", 4)  # 4+ in window is high velocity

        now = current_transaction.timestamp or datetime.now(timezone.utc)
        if now.tzinfo is None:
            now = now.replace(tzinfo=timezone.utc)
        window_start = now - timedelta(minutes=window_minutes)

        recent_txns = [
            tx for tx in customer_history
            if tx.id != current_transaction.id
            and tx.timestamp
            and (tx.timestamp.replace(tzinfo=timezone.utc) if tx.timestamp.tzinfo is None else tx.timestamp) >= window_start
        ]

        count_in_window = len(recent_txns) + 1

        if count_in_window >= burst_threshold:
            severity = "High" if count_in_window >= 7 else "Medium"
            score_contribution = 35 if severity == "High" else 25
            conditions = [
                f"{count_in_window} payments initiated within {window_minutes} minutes",
                f"{round(count_in_window / 2, 1)}× normal frequency threshold",
            ]
            rationale = (
                f"Customer initiated {count_in_window} transactions within {window_minutes} minutes, "
                f"exceeding normal velocity baseline. Rapid burst activity may indicate automated "
                f"drain or account compromise."
            )
            return RuleEvaluationResult(
                triggered=True,
                rule_id=self.rule_id,
                rule_name=self.name,
                description=self.description,
                severity=severity,
                risk_score_contribution=score_contribution,
                conditions_triggered=conditions,
                rationale=rationale,
                related_transaction_ids=[tx.id for tx in recent_txns],
            )

        return RuleEvaluationResult(
            triggered=False,
            rule_id=self.rule_id,
            rule_name=self.name,
            description=self.description,
            severity=self.default_severity,
            risk_score_contribution=0,
        )

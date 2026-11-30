from datetime import datetime, timedelta, timezone
from typing import List
from app.detection.rules.base import BaseDetectionRule, RuleEvaluationResult
from app.models.transaction import Transaction

class SmurfingRule(BaseDetectionRule):
    rule_id = "RULE-SMF-01"
    name = "Smurfing / Multi-party layering"
    category = "Smurfing"
    description = "Detects multiple smaller transfers distributed across distinct counterparties or accounts within a rolling window."
    default_severity = "High"
    default_weight = 30

    def evaluate(
        self,
        current_transaction: Transaction,
        customer_history: List[Transaction],
    ) -> RuleEvaluationResult:
        window_hours = self.config.get("window_hours", 72)
        min_distinct_counterparties = self.config.get("min_counterparties", 3)
        max_single_amount = self.config.get("max_single_amount", 10000.0)

        now = current_transaction.timestamp or datetime.now(timezone.utc)
        if now.tzinfo is None:
            now = now.replace(tzinfo=timezone.utc)
        window_start = now - timedelta(hours=window_hours)

        recent_txns = [
            tx for tx in customer_history
            if tx.timestamp
            and (tx.timestamp.replace(tzinfo=timezone.utc) if tx.timestamp.tzinfo is None else tx.timestamp) >= window_start
            and tx.amount <= max_single_amount
        ]

        # Count distinct receivers/senders
        counterparties = set()
        for tx in recent_txns:
            if tx.receiver:
                counterparties.add(tx.receiver)
        if current_transaction.receiver:
            counterparties.add(current_transaction.receiver)

        if len(counterparties) >= min_distinct_counterparties and len(recent_txns) >= 3:
            total_sum = sum(tx.amount for tx in recent_txns) + current_transaction.amount
            conditions = [
                f"{len(recent_txns) + 1} transfers within {window_hours} hours",
                f"Distributed across {len(counterparties)} distinct counterparties",
                f"Aggregate volume ${total_sum:,.2f}",
            ]
            rationale = (
                f"Observed pattern of {len(recent_txns) + 1} relatively small payments flowing to/from "
                f"{len(counterparties)} distinct entities within {window_hours} hours. This resembles smurfing "
                f"or mule coordination to fragment funds."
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
                related_transaction_ids=[tx.id for tx in recent_txns if tx.id != current_transaction.id],
            )

        return RuleEvaluationResult(
            triggered=False,
            rule_id=self.rule_id,
            rule_name=self.name,
            description=self.description,
            severity=self.default_severity,
            risk_score_contribution=0,
        )

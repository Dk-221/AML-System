from statistics import median
from typing import List
from app.detection.rules.base import BaseDetectionRule, RuleEvaluationResult
from app.models.transaction import Transaction

class UnusualAmountRule(BaseDetectionRule):
    rule_id = "RULE-AMT-01"
    name = "Unusual transaction amount"
    category = "Amount"
    description = "Payment is materially different from the customer's historic transaction profile or exceeds large-value thresholds."
    default_severity = "Medium"
    default_weight = 25

    def evaluate(
        self,
        current_transaction: Transaction,
        customer_history: List[Transaction],
    ) -> RuleEvaluationResult:
        multiplier_threshold = self.config.get("multiplier_threshold", 4.0)
        absolute_high_threshold = self.config.get("absolute_high", 200000.0)

        amount = current_transaction.amount

        # Check historical amounts
        past_amounts = [tx.amount for tx in customer_history if tx.id != current_transaction.id and tx.amount > 0]

        if past_amounts:
            med_val = median(past_amounts)
            if med_val > 0 and amount >= (med_val * multiplier_threshold) and amount > 15000:
                mult = round(amount / med_val, 1)
                severity = "High" if mult >= 8.0 or amount >= absolute_high_threshold else "Medium"
                score_contrib = 35 if severity == "High" else 25
                conditions = [
                    f"{mult}× above customer's historical median (${med_val:,.2f})",
                    f"Transaction value ${amount:,.2f}",
                ]
                rationale = (
                    f"Transfer amount (${amount:,.2f}) is {mult}× above the customer's historical "
                    f"median payment (${med_val:,.2f}). Such substantial outliers warrant verification "
                    f"of economic rationale and source of wealth."
                )
                return RuleEvaluationResult(
                    triggered=True,
                    rule_id=self.rule_id,
                    rule_name=self.name,
                    description=self.description,
                    severity=severity,
                    risk_score_contribution=score_contrib,
                    conditions_triggered=conditions,
                    rationale=rationale,
                )

        if amount >= absolute_high_threshold:
            conditions = [
                f"Exceeds high-value transaction threshold of ${absolute_high_threshold:,.2f}",
                f"Current amount: ${amount:,.2f}",
            ]
            rationale = (
                f"Payment amount of ${amount:,.2f} exceeds the high-value transaction monitoring "
                f"threshold (${absolute_high_threshold:,.2f}), triggering mandatory compliance review."
            )
            return RuleEvaluationResult(
                triggered=True,
                rule_id=self.rule_id,
                rule_name=self.name,
                description=self.description,
                severity="High",
                risk_score_contribution=30,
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

from typing import List
from app.detection.rules.base import BaseDetectionRule, RuleEvaluationResult
from app.models.transaction import Transaction

HIGH_RISK_JURISDICTIONS = {
    "British Virgin Islands": {"risk_level": "High", "weight": 35, "tag": "Offshore secrecy jurisdiction"},
    "Cayman Islands": {"risk_level": "High", "weight": 30, "tag": "Offshore financial center"},
    "Azerbaijan": {"risk_level": "High", "weight": 35, "tag": "Elevated regional AML scrutiny"},
    "United Arab Emirates": {"risk_level": "Medium", "weight": 25, "tag": "High-risk trading corridor"},
    "Hong Kong": {"risk_level": "Medium", "weight": 25, "tag": "High-velocity financial hub"},
    "Panama": {"risk_level": "High", "weight": 35, "tag": "Secrecy & shell jurisdiction"},
    "Senegal": {"risk_level": "Medium", "weight": 20, "tag": "Geographic activity anomaly corridor"},
    "Iran": {"risk_level": "Critical", "weight": 50, "tag": "FATF blacklisted jurisdiction"},
    "North Korea": {"risk_level": "Critical", "weight": 50, "tag": "FATF blacklisted jurisdiction"},
    "Syria": {"risk_level": "Critical", "weight": 50, "tag": "FATF sanctioned jurisdiction"},
    "Russia": {"risk_level": "High", "weight": 40, "tag": "Extensive international sanctions"},
}

class GeographicRiskRule(BaseDetectionRule):
    rule_id = "RULE-GEO-01"
    name = "Geographic activity anomaly"
    category = "Geographic"
    description = "Flag activity involving configured high-risk jurisdictions, offshore havens, or elevated AML scrutiny regions."
    default_severity = "High"
    default_weight = 30

    def evaluate(
        self,
        current_transaction: Transaction,
        customer_history: List[Transaction],
    ) -> RuleEvaluationResult:
        country = current_transaction.country

        if country in HIGH_RISK_JURISDICTIONS:
            info = HIGH_RISK_JURISDICTIONS[country]
            severity = info["risk_level"]
            weight = info["weight"]
            tag = info["tag"]

            conditions = [
                f"Country of origin/destination: {country}",
                f"Jurisdiction classification: {tag}",
                f"Transaction amount: ${current_transaction.amount:,.2f}",
            ]
            rationale = (
                f"Transaction involves {country}, recognized as an {tag}. International standard setters "
                f"and risk policies require enhanced due diligence on counterparties and source of wealth."
            )
            return RuleEvaluationResult(
                triggered=True,
                rule_id=self.rule_id,
                rule_name=self.name if severity != "High" else "Unusual geographic activity",
                description=self.description,
                severity=severity,
                risk_score_contribution=weight,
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

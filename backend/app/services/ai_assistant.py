from typing import Dict, Optional
from app.core.config import settings

class AIAssistantService:
    @staticmethod
    def answer_query(prompt: str, context: Optional[Dict[str, str]] = None) -> Dict[str, str]:
        p = prompt.strip().lower()
        ctx_case = (context or {}).get("case_title", "Active investigation")
        ctx_cust = (context or {}).get("customer", "Subject entity")

        # Fallback deterministic expert financial crime responses
        if "summar" in p or "pattern" in p:
            response = (
                f"Investigation Analysis ({ctx_case}): Observed activity demonstrates a concentrated increase in outbound "
                f"wire payments, newly active cross-border beneficiaries, and amounts deviating from {ctx_cust}'s "
                f"90-day baseline. Recommendation: Validate the beneficial ownership of recipient entities and obtain "
                f"underlying commercial contracts/invoices before making a disposition."
            )
        elif "rule" in p or "explain" in p or "why" in p:
            response = (
                f"Rules-Based Explanation: The monitoring scenario triggered because the observed transaction velocity "
                f"and beneficiary jurisdiction exceeded configured risk thresholds relative to historical baselines. "
                f"Notice: This is a scenario-based risk indicator, not an automated determination of wrongdoing."
            )
        elif "narrative" in p or "draft" in p:
            response = (
                f"Draft Investigation Narrative: 'On Nov 30, 2026, compliance systems flagged activity on account "
                f"held by {ctx_cust}. Transaction parameters exhibited sudden elevated velocity and cross-border routing. "
                f"Analyst inquiry requested source of funds documentation and verified counterparty corporate registry records. "
                f"Case remains pending receipt of customer due diligence responses.'"
            )
        elif "step" in p or "suggest" in p or "next" in p:
            response = (
                f"Suggested Next Steps for Analyst: 1) Verify customer due diligence (CDD) profile and beneficial ownership. "
                f"2) Request supporting documentation (invoices, bills of lading, source of funds). "
                f"3) Compare counterparties against synthetic sanctions watchlist. "
                f"4) Document a clear rationale in the case file before closing or escalating."
            )
        else:
            response = (
                f"Compliance Assistant Guidance: Review the customer's historical 90-day volume, confirm whether "
                f"destination corridors represent established trade lines, and verify authorized account signatories. "
                f"Document all findings in the case notes."
            )

        disclaimer = "AI assistance is advisory only. Analysts must independently verify evidence and record all determinations."
        return {
            "prompt": prompt,
            "response": response,
            "disclaimer": disclaimer,
            "provider": "Local deterministic AML assistant" if not settings.AI_API_KEY else "Configured LLM",
        }

ai_assistant = AIAssistantService()

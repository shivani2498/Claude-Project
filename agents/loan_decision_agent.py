import json
import os

from agents.base_agent import BaseAgent
from shared.models import LoanDecisionResult


class LoanDecisionAgent(BaseAgent):
    @property
    def server_script_path(self) -> str:
        return os.path.join(
            os.path.dirname(__file__),
            "..",
            "mcp_servers",
            "decision_synthesis_server.py",
        )

    @property
    def system_prompt(self) -> str:
        return (
            "You are a Loan Decision Agent. Given profile and financial risk analysis, "
            "use get_decision_rules, calculate_composite_risk_score, and classify_application "
            "to produce a final classification. "
            "Respond ONLY with JSON:\n"
            '{"classification": "APPROVED"|"REJECTED"|"MANUAL_REVIEW", '
            '"risk_score": float, "confidence_level": float, '
            '"key_decision_factors": [str], "explanation": str}'
        )

    def parse_result(self, text: str) -> LoanDecisionResult:
        try:
            start = text.find('{')
            end = text.rfind('}') + 1
            if start >= 0 and end > start:
                json_str = text[start:end]
                data = json.loads(json_str)
                return LoanDecisionResult(**data)
            raise ValueError("No JSON object found")
        except Exception:
            return LoanDecisionResult(
                classification="MANUAL_REVIEW",
                risk_score=50.0,
                confidence_level=0.0,
                key_decision_factors=["PARSE_ERROR"],
                explanation=text[:500],
            )

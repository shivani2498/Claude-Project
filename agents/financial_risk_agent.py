import json
import os

from agents.base_agent import BaseAgent
from shared.models import FinancialRiskResult


class FinancialRiskAgent(BaseAgent):
    @property
    def server_script_path(self) -> str:
        return os.path.join(
            os.path.dirname(__file__),
            "..",
            "mcp_servers",
            "risk_rules_server.py",
        )

    @property
    def system_prompt(self) -> str:
        return (
            "You are a Financial Risk Analysis Agent. Analyze the loan application "
            "using DTI calculation, credit risk assessment, loan risk evaluation, "
            "and anomaly detection tools. "
            "Call calculate_dti_ratio, assess_credit_risk, evaluate_loan_risk, "
            "and detect_anomalies. "
            "Respond ONLY with JSON matching:\n"
            '{"dti_ratio": float, "credit_score_risk_level": str, '
            '"loan_amount_risk": str, "anomalies_detected": [str], "reasoning": str}'
        )

    def parse_result(self, text: str) -> FinancialRiskResult:
        try:
            start = text.find('{')
            end = text.rfind('}') + 1
            if start >= 0 and end > start:
                json_str = text[start:end]
                data = json.loads(json_str)
                return FinancialRiskResult(**data)
            raise ValueError("No JSON object found")
        except Exception:
            return FinancialRiskResult(
                dti_ratio=0.0,
                credit_score_risk_level="UNKNOWN",
                loan_amount_risk="UNKNOWN",
                anomalies_detected=["PARSE_ERROR"],
                reasoning=text[:500],
            )

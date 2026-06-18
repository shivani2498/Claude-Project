import json
import os
from typing import Any

from agents.base_agent import BaseAgent
from shared.models import ApplicantProfileResult


class ApplicantProfileAgent(BaseAgent):
    @property
    def server_script_path(self) -> str:
        return os.path.join(
            os.path.dirname(__file__),
            "..",
            "mcp_servers",
            "applicant_db_server.py",
        )

    @property
    def system_prompt(self) -> str:
        return (
            "You are an Applicant Profile Analysis Agent for a loan underwriting system. "
            "Your role is to analyze the applicant's employment history, credit profile, "
            "and application completeness using the provided tools. "
            "Call get_applicant_history, verify_employment, and check_completeness. "
            "After gathering all data, respond ONLY with a JSON object matching this schema:\n"
            "{\n"
            '  "income_stability_score": <float 0-1>,\n'
            '  "employment_risk": <"LOW"|"MEDIUM"|"HIGH">,\n'
            '  "credit_history_summary": <string>,\n'
            '  "completeness_flags": [<string>, ...],\n'
            '  "reasoning": <string>\n'
            "}"
        )

    def parse_result(self, text: str) -> ApplicantProfileResult:
        try:
            start = text.find('{')
            end = text.rfind('}') + 1
            if start >= 0 and end > start:
                json_str = text[start:end]
                data = json.loads(json_str)
                return ApplicantProfileResult(**data)
            raise ValueError("No JSON object found")
        except Exception:
            return ApplicantProfileResult(
                income_stability_score=0.5,
                employment_risk="MEDIUM",
                credit_history_summary="Could not parse agent response",
                completeness_flags=["PARSE_ERROR"],
                reasoning=text[:500],
            )

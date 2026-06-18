import json
import os
from datetime import datetime

from agents.base_agent import BaseAgent
from shared.models import ComplianceResult


class ComplianceAgent(BaseAgent):
    @property
    def server_script_path(self) -> str:
        return os.path.join(
            os.path.dirname(__file__),
            "..",
            "mcp_servers",
            "notification_server.py",
        )

    @property
    def system_prompt(self) -> str:
        return (
            "You are a Compliance Agent. Log the loan decision for regulatory compliance, "
            "send a notification, and generate a case audit trail. "
            "Call generate_case_id, get_regulatory_requirements, send_notification, "
            "and log_compliance_action. "
            "Respond ONLY with JSON:\n"
            '{"action_taken": str, "notification_sent": bool, '
            '"case_id": str, "timestamp": "ISO-8601 string", "summary": str}'
        )

    def parse_result(self, text: str) -> ComplianceResult:
        try:
            start = text.find('{')
            end = text.rfind('}') + 1
            if start >= 0 and end > start:
                json_str = text[start:end]
                data = json.loads(json_str)
                if isinstance(data.get("timestamp"), str):
                    data["timestamp"] = datetime.fromisoformat(
                        data["timestamp"].replace("Z", "+00:00")
                    )
                return ComplianceResult(**data)
            raise ValueError("No JSON object found")
        except Exception:
            return ComplianceResult(
                action_taken="ERROR",
                notification_sent=False,
                case_id="UNKNOWN",
                timestamp=datetime.utcnow(),
                summary=text[:500],
            )

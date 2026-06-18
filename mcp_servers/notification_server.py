import uuid
from datetime import datetime
from mcp.server.fastmcp import FastMCP

mcp = FastMCP(name="NotificationSystem")

CASE_REGISTRY = {}
NOTIFICATION_LOG = []
COMPLIANCE_LOG = []

REGULATORY_REQUIREMENTS = {
    "IN": {
        "disclosure_required": True,
        "reason_mandatory_on_reject": True,
        "max_processing_days": 30,
        "fair_lending_act": "FAIR_PRACTICES_CODE_2012",
    }
}


@mcp.tool(description="Generate a unique case ID and register it")
def generate_case_id(applicant_id: str, application_timestamp: str) -> dict:
    case_id = (
        f"LOAN-{datetime.utcnow().strftime('%Y%m%d')}"
        f"-{uuid.uuid4().hex[:8].upper()}"
    )
    CASE_REGISTRY[case_id] = {
        "applicant_id": applicant_id,
        "created_at": datetime.utcnow().isoformat(),
        "application_timestamp": application_timestamp,
        "status": "PROCESSING",
    }
    return {
        "case_id": case_id,
        "registered": True,
        "created_at": CASE_REGISTRY[case_id]["created_at"],
    }


@mcp.tool(description="Send notification for loan decision")
def send_notification(case_id: str, applicant_id: str, decision: str, message: str) -> dict:
    notification = {
        "case_id": case_id,
        "applicant_id": applicant_id,
        "decision": decision,
        "message": message,
        "sent_at": datetime.utcnow().isoformat(),
        "channel": "EMAIL",
    }
    NOTIFICATION_LOG.append(notification)
    if case_id in CASE_REGISTRY:
        CASE_REGISTRY[case_id]["status"] = decision
    return {
        "notification_sent": True,
        "notification_id": len(NOTIFICATION_LOG),
        "sent_at": notification["sent_at"],
    }


@mcp.tool(description="Log a compliance action for audit trail")
def log_compliance_action(case_id: str, action: str, actor: str, details: str) -> dict:
    entry = {
        "case_id": case_id,
        "action": action,
        "actor": actor,
        "details": details,
        "logged_at": datetime.utcnow().isoformat(),
        "sequence": len(COMPLIANCE_LOG) + 1,
    }
    COMPLIANCE_LOG.append(entry)
    return {
        "logged": True,
        "sequence": entry["sequence"],
        "logged_at": entry["logged_at"],
    }


@mcp.tool(description="Get regulatory requirements for a jurisdiction")
def get_regulatory_requirements(jurisdiction: str = "IN") -> dict:
    return REGULATORY_REQUIREMENTS.get(jurisdiction, REGULATORY_REQUIREMENTS["IN"])


if __name__ == "__main__":
    mcp.run(transport="stdio")

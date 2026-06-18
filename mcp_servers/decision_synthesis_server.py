from mcp.server.fastmcp import FastMCP

mcp = FastMCP(name="DecisionSynthesis")

WEIGHT_FACTORS = {
    "credit_score": 0.35,
    "dti_ratio": 0.30,
    "employment_stability": 0.20,
    "loan_to_income": 0.15,
}


@mcp.tool(description="Get decision rules and thresholds for loan classification")
def get_decision_rules() -> dict:
    return {
        "auto_reject": ["CRITICAL_DTI", "CRITICAL_CREDIT", "EXTREME_ANOMALY"],
        "manual_review": ["HIGH_DTI", "HIGH_CREDIT_RISK", "MULTIPLE_ANOMALIES"],
        "auto_approve": ["LOW_DTI", "LOW_CREDIT_RISK", "NO_ANOMALIES"],
        "weights": WEIGHT_FACTORS,
        "version": "1.0",
        "jurisdiction": "IN",
    }


@mcp.tool(description="Calculate composite risk score 0-100 from component scores")
def calculate_composite_risk_score(
    credit_risk_level: str,
    dti_ratio: float,
    employment_stability_score: float,
    loan_to_income_ratio: float,
    anomaly_count: int,
) -> dict:
    credit_map = {
        "LOW": 10, "MEDIUM": 40, "HIGH": 65, "CRITICAL": 90, "UNKNOWN": 75
    }
    credit_score_component = credit_map.get(credit_risk_level, 50)
    dti_component = min(100, dti_ratio * 150)
    employment_component = (1 - employment_stability_score) * 100
    lti_component = min(100, loan_to_income_ratio * 8)
    anomaly_component = min(100, anomaly_count * 25)

    composite = (
        credit_score_component * WEIGHT_FACTORS["credit_score"]
        + dti_component * WEIGHT_FACTORS["dti_ratio"]
        + employment_component * WEIGHT_FACTORS["employment_stability"]
        + lti_component * WEIGHT_FACTORS["loan_to_income"]
    ) + anomaly_component * 0.1

    return {
        "composite_risk_score": round(min(composite, 100), 2),
        "components": {
            "credit": round(credit_score_component, 2),
            "dti": round(dti_component, 2),
            "employment": round(employment_component, 2),
            "lti": round(lti_component, 2),
            "anomaly_penalty": round(anomaly_component, 2),
        },
    }


@mcp.tool(description="Classify application as APPROVED/REJECTED/MANUAL_REVIEW")
def classify_application(
    composite_risk_score: float,
    anomaly_count: int,
    credit_risk_level: str,
    dti_risk_level: str,
) -> dict:
    if (credit_risk_level == "CRITICAL" or
        dti_risk_level in ("REJECT", "CRITICAL") or
            anomaly_count >= 3):
        return {
            "classification": "REJECTED",
            "confidence": 0.95,
            "primary_reason": "Hard rejection rule triggered",
        }

    if composite_risk_score < 30 and anomaly_count == 0:
        return {
            "classification": "APPROVED",
            "confidence": 0.90,
            "primary_reason": "Low composite risk with no anomalies",
        }

    if composite_risk_score < 60:
        confidence = 0.7 if composite_risk_score < 45 else 0.55
        return {
            "classification": "MANUAL_REVIEW",
            "confidence": confidence,
            "primary_reason": "Moderate risk requiring human review",
        }

    confidence = min(0.95, 0.7 + (composite_risk_score - 60) / 200)
    return {
        "classification": "REJECTED",
        "confidence": round(confidence, 3),
        "primary_reason": "High composite risk score",
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")

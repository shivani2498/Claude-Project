from mcp.server.fastmcp import FastMCP

mcp = FastMCP(name="RiskRulesDB")

DTI_THRESHOLDS = {"green": 0.35, "warning": 0.50, "reject": 0.65}
CREDIT_SCORE_BANDS = {
    "CRITICAL": (300, 549),
    "HIGH": (550, 649),
    "MEDIUM": (650, 699),
    "LOW": (700, 900),
}


@mcp.tool(description="Calculate debt-to-income ratio and return risk assessment")
def calculate_dti_ratio(
    monthly_income: float, monthly_liabilities: float,
    requested_loan_amount: float, tenure_months: int
) -> dict:
    monthly_payment = requested_loan_amount / max(tenure_months, 1)
    total_obligations = monthly_liabilities + monthly_payment
    dti = total_obligations / max(monthly_income, 1)

    if dti < DTI_THRESHOLDS["green"]:
        level = "GREEN"
    elif dti < DTI_THRESHOLDS["warning"]:
        level = "WARNING"
    elif dti < DTI_THRESHOLDS["reject"]:
        level = "CAUTION"
    else:
        level = "REJECT"

    return {
        "dti_ratio": round(dti, 4),
        "risk_level": level,
        "monthly_obligation": round(total_obligations, 2),
        "disposable_income": round(monthly_income - total_obligations, 2),
    }


@mcp.tool(description="Assess credit risk from credit score")
def assess_credit_risk(credit_score: int) -> dict:
    for level, (low, high) in CREDIT_SCORE_BANDS.items():
        if low <= credit_score <= high:
            return {
                "credit_score": credit_score,
                "risk_level": level,
                "band": f"{low}-{high}",
            }
    return {"credit_score": credit_score, "risk_level": "UNKNOWN"}


@mcp.tool(description="Evaluate loan amount risk relative to income and market norms")
def evaluate_loan_risk(
    loan_amount: float, annual_income: float, tenure_months: int, location: str
) -> dict:
    lti = loan_amount / max(annual_income, 1)
    if lti < 3:
        risk = "LOW"
    elif lti < 6:
        risk = "MEDIUM"
    elif lti < 10:
        risk = "HIGH"
    else:
        risk = "CRITICAL"

    return {
        "loan_to_income_ratio": round(lti, 3),
        "risk": risk,
        "loan_amount": loan_amount,
        "location_factor": 1.0,
    }


@mcp.tool(description="Detect anomalous patterns in application data")
def detect_anomalies(
    income: float, loan_amount: float, credit_score: int,
    existing_liabilities: float, age: int
) -> dict:
    anomalies = []
    if loan_amount / max(income, 1) > 15:
        anomalies.append("EXTREME_LOAN_TO_INCOME")
    if existing_liabilities / max(income / 12, 1) > 0.8:
        anomalies.append("DEBT_OVERLOAD")
    if age < 22 and loan_amount > 500000:
        anomalies.append("YOUNG_HIGH_LOAN")
    if credit_score < 400 and loan_amount > 100000:
        anomalies.append("POOR_CREDIT_LARGE_LOAN")

    severity = "HIGH" if len(anomalies) > 1 else "MEDIUM" if anomalies else "NONE"
    return {
        "anomalies": anomalies,
        "anomaly_count": len(anomalies),
        "severity": severity,
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")

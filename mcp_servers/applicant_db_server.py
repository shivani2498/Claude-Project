from mcp.server.fastmcp import FastMCP

mcp = FastMCP(name="ApplicantDB")

APPLICANT_HISTORIES = {
    "APP001": {
        "credit_score": 720,
        "on_time_payments": 48,
        "defaults": 0,
        "accounts_open": 5,
        "inquiries_6m": 1,
        "history_months": 84,
        "status": "active",
    },
    "APP002": {
        "credit_score": 580,
        "on_time_payments": 20,
        "defaults": 2,
        "accounts_open": 2,
        "inquiries_6m": 4,
        "history_months": 24,
        "status": "recovering",
    },
    "APP003": {
        "credit_score": 800,
        "on_time_payments": 96,
        "defaults": 0,
        "accounts_open": 8,
        "inquiries_6m": 0,
        "history_months": 120,
        "status": "excellent",
    },
}

EMPLOYMENT_STABILITY = {
    "SALARIED": 0.9,
    "SELF_EMPLOYED": 0.65,
    "BUSINESS_OWNER": 0.7,
    "UNEMPLOYED": 0.1,
}


@mcp.tool(description="Retrieve credit and payment history for an applicant")
def get_applicant_history(applicant_id: str) -> dict:
    record = APPLICANT_HISTORIES.get(applicant_id)
    if record:
        return record
    return {
        "applicant_id": applicant_id,
        "status": "new_applicant",
        "credit_score": None,
        "history_months": 0,
    }


@mcp.tool(description="Verify employment type and return stability score 0-1")
def verify_employment(employment_type: str, income: float) -> dict:
    score = EMPLOYMENT_STABILITY.get(employment_type.upper(), 0.5)
    risk = _score_to_risk(score)
    return {
        "employment_type": employment_type,
        "stability_score": score,
        "income_verified": income > 0,
        "risk_category": risk,
    }


@mcp.tool(description="Check application completeness and return missing/warning flags")
def check_completeness(
    applicant_id: str, age: int, income: float, credit_score: int,
    loan_amount: float, tenure_months: int, location: str
) -> dict:
    flags = []
    if age < 21:
        flags.append("YOUNG_APPLICANT")
    if income < 150000:
        flags.append("LOW_INCOME")
    if credit_score < 600:
        flags.append("POOR_CREDIT")
    if loan_amount / max(income, 1) > 10:
        flags.append("HIGH_LOAN_TO_INCOME")
    if not location:
        flags.append("MISSING_LOCATION")
    return {
        "complete": len(flags) == 0,
        "flags": flags,
        "flag_count": len(flags),
    }


def _score_to_risk(score: float) -> str:
    if score >= 0.8:
        return "LOW"
    if score >= 0.6:
        return "MEDIUM"
    return "HIGH"


if __name__ == "__main__":
    mcp.run(transport="stdio")

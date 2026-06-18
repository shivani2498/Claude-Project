import streamlit as st
import httpx
from datetime import datetime

API_BASE = "http://127.0.0.1:8000/api/v1"

st.set_page_config(
    page_title="AI Loan Approval System",
    page_icon="🏦",
    layout="wide",
)

st.title("AI Loan Approval System")
st.caption("Multi-agent underwriting powered by Claude Sonnet 4.6")

with st.form("loan_application_form"):
    col1, col2 = st.columns(2)
    with col1:
        applicant_id = st.text_input("Applicant ID", value="APP001")
        age = st.number_input("Age", min_value=18, max_value=100, value=32)
        income = st.number_input(
            "Annual Income (INR)",
            min_value=0.0,
            value=750000.0,
            step=10000.0,
        )
        employment_type = st.selectbox(
            "Employment Type",
            ["SALARIED", "SELF_EMPLOYED", "BUSINESS_OWNER", "UNEMPLOYED"],
        )
        location = st.text_input("Location", value="Mumbai")
    with col2:
        credit_score = st.number_input(
            "Credit Score", min_value=300, max_value=900, value=720
        )
        loan_amount = st.number_input(
            "Loan Amount (INR)", min_value=0.0, value=2500000.0, step=100000.0
        )
        tenure_months = st.number_input(
            "Tenure (months)", min_value=6, max_value=360, value=240
        )
        existing_liabilities = st.number_input(
            "Monthly Existing Liabilities (INR)",
            min_value=0.0,
            value=5000.0,
            step=500.0,
        )

    submitted = st.form_submit_button("Analyze Application", use_container_width=True)

if submitted:
    payload = {
        "application": {
            "applicant_id": applicant_id,
            "age": age,
            "income": income,
            "employment_type": employment_type,
            "credit_score": credit_score,
            "loan_amount": loan_amount,
            "tenure_months": tenure_months,
            "existing_liabilities": existing_liabilities,
            "location": location,
            "timestamp": datetime.utcnow().isoformat(),
        }
    }

    with st.spinner("Running multi-agent analysis... This may take 30-90 seconds."):
        try:
            with httpx.Client(timeout=180.0) as client:
                resp = client.post(f"{API_BASE}/loan/apply", json=payload)
            resp.raise_for_status()
            data = resp.json()
        except httpx.TimeoutException:
            st.error("Request timed out. The analysis took too long.")
            st.stop()
        except Exception as exc:
            st.error(f"API error: {exc}")
            st.stop()

    if not data.get("success"):
        st.error(f"Analysis failed: {data.get('error', 'Unknown error')}")
        st.stop()

    result = data["result"]

    decision_data = result.get("decision_result") or {}
    classification = decision_data.get("classification", "UNKNOWN")
    risk_score = decision_data.get("risk_score", 0)
    confidence = decision_data.get("confidence_level", 0)

    color_map = {"APPROVED": "green", "REJECTED": "red", "MANUAL_REVIEW": "orange"}
    banner_color = color_map.get(classification, "gray")

    st.markdown(
        f"""
    <div style='background-color:{banner_color};padding:20px;border-radius:10px;text-align:center;'>
        <h1 style='color:white;margin:0;'>{classification}</h1>
    </div>
    """,
        unsafe_allow_html=True,
    )

    st.markdown("---")

    metric_col1, metric_col2, metric_col3 = st.columns(3)
    with metric_col1:
        st.metric("Risk Score", f"{risk_score:.1f}/100")
    with metric_col2:
        st.metric("Confidence", f"{confidence*100:.0f}%")
    with metric_col3:
        compliance = result.get("compliance_result") or {}
        st.metric("Case ID", compliance.get("case_id", "N/A"))

    st.progress(confidence, text=f"Decision confidence: {confidence*100:.0f}%")

    if decision_data.get("key_decision_factors"):
        st.subheader("Key Decision Factors")
        for factor in decision_data["key_decision_factors"]:
            st.markdown(f"- {factor}")

    with st.expander("Applicant Profile Analysis", expanded=False):
        profile = result.get("profile_result") or {}
        if profile:
            st.json(profile)
        else:
            st.warning("Profile analysis not available")

    with st.expander("Financial Risk Analysis", expanded=False):
        risk = result.get("risk_result") or {}
        if risk:
            st.json(risk)
        else:
            st.warning("Risk analysis not available")

    with st.expander("Loan Decision Reasoning", expanded=True):
        if decision_data.get("explanation"):
            st.write(decision_data["explanation"])
        st.json(decision_data)

    with st.expander("Compliance & Audit Trail", expanded=False):
        st.json(result.get("compliance_result") or {})

    with st.expander("Processing Log", expanded=False):
        for entry in result.get("processing_log", []):
            st.text(entry)

    elapsed = result.get("total_processing_time_ms")
    if elapsed:
        st.caption(f"Total processing time: {elapsed/1000:.1f}s")

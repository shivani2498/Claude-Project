from __future__ import annotations

import json

from orchestrator.state import LoanWorkflowState
from agents.applicant_profile_agent import ApplicantProfileAgent
from agents.financial_risk_agent import FinancialRiskAgent
from agents.loan_decision_agent import LoanDecisionAgent
from agents.compliance_agent import ComplianceAgent


async def profile_node(state: LoanWorkflowState) -> dict:
    agent = ApplicantProfileAgent()
    user_msg = (
        "Analyze this loan application and check the applicant's profile:\n"
        + json.dumps(state["application"], default=str)
    )
    try:
        result = await agent.run(user_msg)
        return {
            "profile_result": result.model_dump(),
            "processing_log": ["profile_agent: completed"],
        }
    except Exception as exc:
        return {
            "profile_result": None,
            "error": f"profile_agent failed: {exc}",
            "processing_log": [f"profile_agent: ERROR - {exc}"],
        }


async def risk_node(state: LoanWorkflowState) -> dict:
    agent = FinancialRiskAgent()
    context = {
        "application": state["application"],
        "profile_context": state.get("profile_result"),
    }
    user_msg = (
        "Perform financial risk analysis for this loan application:\n"
        + json.dumps(context, default=str)
    )
    try:
        result = await agent.run(user_msg)
        return {
            "risk_result": result.model_dump(),
            "processing_log": ["risk_agent: completed"],
        }
    except Exception as exc:
        return {
            "risk_result": None,
            "error": f"risk_agent failed: {exc}",
            "processing_log": [f"risk_agent: ERROR - {exc}"],
        }


async def decision_node(state: LoanWorkflowState) -> dict:
    agent = LoanDecisionAgent()
    context = {
        "application": state["application"],
        "profile_result": state.get("profile_result"),
        "risk_result": state.get("risk_result"),
    }
    user_msg = (
        "Make a final loan decision based on profile and risk analysis:\n"
        + json.dumps(context, default=str)
    )
    try:
        result = await agent.run(user_msg)
        return {
            "decision_result": result.model_dump(),
            "processing_log": ["decision_agent: completed"],
        }
    except Exception as exc:
        return {
            "decision_result": None,
            "error": f"decision_agent failed: {exc}",
            "processing_log": [f"decision_agent: ERROR - {exc}"],
        }


async def compliance_node(state: LoanWorkflowState) -> dict:
    agent = ComplianceAgent()
    context = {
        "application": state["application"],
        "decision_result": state.get("decision_result"),
        "profile_result": state.get("profile_result"),
    }
    user_msg = (
        "Complete compliance logging and notifications for this loan decision:\n"
        + json.dumps(context, default=str)
    )
    try:
        result = await agent.run(user_msg)
        return {
            "compliance_result": result.model_dump(mode="json"),
            "processing_log": ["compliance_agent: completed"],
        }
    except Exception as exc:
        return {
            "compliance_result": None,
            "error": f"compliance_agent failed: {exc}",
            "processing_log": [f"compliance_agent: ERROR - {exc}"],
        }

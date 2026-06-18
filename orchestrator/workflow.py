from langgraph.graph import StateGraph, START, END

from orchestrator.state import LoanWorkflowState
from orchestrator.nodes import profile_node, risk_node, decision_node, compliance_node


def build_workflow():
    sg = StateGraph(LoanWorkflowState)

    sg.add_node("profile_agent", profile_node)
    sg.add_node("risk_agent", risk_node)
    sg.add_node("decision_agent", decision_node)
    sg.add_node("compliance_agent", compliance_node)

    sg.add_edge(START, "profile_agent")
    sg.add_edge("profile_agent", "risk_agent")
    sg.add_edge("risk_agent", "decision_agent")
    sg.add_edge("decision_agent", "compliance_agent")
    sg.add_edge("compliance_agent", END)

    return sg.compile()


loan_workflow = build_workflow()

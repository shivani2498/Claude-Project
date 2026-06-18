import operator
from typing import Annotated, List, Optional
from typing_extensions import TypedDict


class LoanWorkflowState(TypedDict):
    application: dict
    profile_result: Optional[dict]
    risk_result: Optional[dict]
    decision_result: Optional[dict]
    compliance_result: Optional[dict]
    error: Optional[str]
    processing_log: Annotated[List[str], operator.add]

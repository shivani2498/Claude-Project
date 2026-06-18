from pydantic import BaseModel
from typing import Optional

from shared.models import LoanApplication, WorkflowResult


class LoanApplyRequest(BaseModel):
    application: LoanApplication


class LoanApplyResponse(BaseModel):
    success: bool
    result: Optional[WorkflowResult] = None
    error: Optional[str] = None


class HealthResponse(BaseModel):
    status: str
    model: str
    version: str = "1.0.0"

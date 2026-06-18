from __future__ import annotations
from datetime import datetime
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class EmploymentType(str, Enum):
    SALARIED = "SALARIED"
    SELF_EMPLOYED = "SELF_EMPLOYED"
    BUSINESS_OWNER = "BUSINESS_OWNER"
    UNEMPLOYED = "UNEMPLOYED"


class LoanApplication(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    applicant_id: str
    age: int = Field(ge=18, le=100)
    income: float = Field(gt=0)
    employment_type: EmploymentType
    credit_score: int = Field(ge=300, le=900)
    loan_amount: float = Field(gt=0)
    tenure_months: int = Field(ge=6, le=360)
    existing_liabilities: float = Field(ge=0)
    location: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ApplicantProfileResult(BaseModel):
    income_stability_score: float
    employment_risk: str
    credit_history_summary: str
    completeness_flags: List[str]
    reasoning: str


class FinancialRiskResult(BaseModel):
    dti_ratio: float
    credit_score_risk_level: str
    loan_amount_risk: str
    anomalies_detected: List[str]
    reasoning: str


class LoanDecisionResult(BaseModel):
    classification: str
    risk_score: float
    confidence_level: float
    key_decision_factors: List[str]
    explanation: str


class ComplianceResult(BaseModel):
    action_taken: str
    notification_sent: bool
    case_id: str
    timestamp: datetime
    summary: str


class WorkflowResult(BaseModel):
    application_id: str
    profile_result: Optional[ApplicantProfileResult] = None
    risk_result: Optional[FinancialRiskResult] = None
    decision_result: Optional[LoanDecisionResult] = None
    compliance_result: Optional[ComplianceResult] = None
    processing_log: List[str] = Field(default_factory=list)
    error: Optional[str] = None
    total_processing_time_ms: Optional[float] = None

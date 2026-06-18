from __future__ import annotations

import time
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from shared.models import (
    LoanApplication,
    WorkflowResult,
    ApplicantProfileResult,
    FinancialRiskResult,
    LoanDecisionResult,
    ComplianceResult,
)
from microservice.schemas import LoanApplyRequest, LoanApplyResponse, HealthResponse
from orchestrator.workflow import loan_workflow


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(
    title="Loan Approval API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/v1/health", response_model=HealthResponse)
async def health():
    return HealthResponse(status="ok", model=settings.model_name)


@app.get("/api/v1/loan/sample", response_model=LoanApplication)
async def sample_application():
    return LoanApplication(
        applicant_id="APP001",
        age=32,
        income=750000.0,
        employment_type="SALARIED",
        credit_score=720,
        loan_amount=2500000.0,
        tenure_months=240,
        existing_liabilities=5000.0,
        location="Mumbai",
    )


@app.post("/api/v1/loan/apply", response_model=LoanApplyResponse)
async def apply_for_loan(request: LoanApplyRequest):
    start_time = time.monotonic()
    try:
        initial_state = {
            "application": request.application.model_dump(mode="json"),
            "profile_result": None,
            "risk_result": None,
            "decision_result": None,
            "compliance_result": None,
            "error": None,
            "processing_log": [],
        }

        final_state = await loan_workflow.ainvoke(initial_state)
        elapsed_ms = (time.monotonic() - start_time) * 1000

        def safe_parse(model_class, data):
            if data is None:
                return None
            try:
                return model_class(**data)
            except Exception:
                return None

        compliance_data = final_state.get("compliance_result")
        if compliance_data and isinstance(compliance_data.get("timestamp"), str):
            compliance_data["timestamp"] = datetime.fromisoformat(
                compliance_data["timestamp"].replace("Z", "+00:00")
            )

        result = WorkflowResult(
            application_id=request.application.applicant_id,
            profile_result=safe_parse(
                ApplicantProfileResult, final_state.get("profile_result")
            ),
            risk_result=safe_parse(
                FinancialRiskResult, final_state.get("risk_result")
            ),
            decision_result=safe_parse(
                LoanDecisionResult, final_state.get("decision_result")
            ),
            compliance_result=safe_parse(ComplianceResult, compliance_data),
            processing_log=final_state.get("processing_log", []),
            error=final_state.get("error"),
            total_processing_time_ms=elapsed_ms,
        )
        return LoanApplyResponse(success=True, result=result)

    except Exception as exc:
        elapsed_ms = (time.monotonic() - start_time) * 1000
        return LoanApplyResponse(success=False, error=str(exc))

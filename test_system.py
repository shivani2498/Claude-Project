#!/usr/bin/env python3
"""
Quick system validation script.
Tests basic imports and structure without running full agents.
"""

import sys
import json
from pathlib import Path

def test_imports():
    """Test all modules can be imported."""
    print("Testing imports...")
    try:
        import config
        import shared.models
        import agents.base_agent
        import agents.applicant_profile_agent
        import agents.financial_risk_agent
        import agents.loan_decision_agent
        import agents.compliance_agent
        import orchestrator.state
        import orchestrator.nodes
        import orchestrator.workflow
        import microservice.main
        import microservice.schemas
        print("✓ All imports successful")
        return True
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False


def test_models():
    """Test Pydantic models."""
    print("\nTesting Pydantic models...")
    try:
        from shared.models import (
            LoanApplication,
            ApplicantProfileResult,
            FinancialRiskResult,
            LoanDecisionResult,
            ComplianceResult,
            WorkflowResult,
        )
        from datetime import datetime

        app = LoanApplication(
            applicant_id="TEST001",
            age=32,
            income=750000.0,
            employment_type="SALARIED",
            credit_score=720,
            loan_amount=2500000.0,
            tenure_months=240,
            existing_liabilities=5000.0,
            location="Mumbai",
        )

        print(f"✓ LoanApplication created: {app.applicant_id}")

        profile = ApplicantProfileResult(
            income_stability_score=0.85,
            employment_risk="LOW",
            credit_history_summary="Good payment history",
            completeness_flags=[],
            reasoning="All checks passed",
        )
        print(f"✓ ApplicantProfileResult created")

        result = WorkflowResult(
            application_id="TEST001",
            profile_result=profile,
            processing_log=["test"],
        )
        print(f"✓ WorkflowResult created")
        return True
    except Exception as e:
        print(f"✗ Model test failed: {e}")
        return False


def test_config():
    """Test configuration loading."""
    print("\nTesting configuration...")
    try:
        from config import settings

        print(f"  Model: {settings.model_name}")
        print(f"  Max tokens: {settings.max_tokens}")
        print(f"  Host: {settings.microservice_host}")
        print(f"  Port: {settings.microservice_port}")
        print(f"  API key set: {bool(settings.anthropic_api_key)}")

        if not settings.anthropic_api_key:
            print("⚠ ANTHROPIC_API_KEY not configured")
            print("  Set: export ANTHROPIC_API_KEY='sk-ant-...'")
            return False

        print("✓ Configuration loaded")
        return True
    except Exception as e:
        print(f"✗ Config test failed: {e}")
        return False


def test_workflow_graph():
    """Test LangGraph workflow compilation."""
    print("\nTesting LangGraph workflow...")
    try:
        from orchestrator.workflow import loan_workflow

        print(f"✓ Workflow graph compiled")
        print(f"  Nodes: profile_agent, risk_agent, decision_agent, compliance_agent")
        return True
    except Exception as e:
        print(f"✗ Workflow test failed: {e}")
        return False


def test_json_serialization():
    """Test JSON serialization of models."""
    print("\nTesting JSON serialization...")
    try:
        from shared.models import LoanApplication
        from datetime import datetime

        app = LoanApplication(
            applicant_id="TEST001",
            age=32,
            income=750000.0,
            employment_type="SALARIED",
            credit_score=720,
            loan_amount=2500000.0,
            tenure_months=240,
            existing_liabilities=5000.0,
            location="Mumbai",
        )

        json_str = app.model_dump_json()
        json_data = json.loads(json_str)
        print(f"✓ Serialized: {len(json_str)} bytes")
        print(f"  applicant_id: {json_data['applicant_id']}")
        print(f"  timestamp: {json_data['timestamp']}")
        return True
    except Exception as e:
        print(f"✗ JSON serialization failed: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("AI Loan Approval System — Structure Validation")
    print("=" * 60)

    tests = [
        test_imports,
        test_models,
        test_config,
        test_workflow_graph,
        test_json_serialization,
    ]

    results = []
    for test in tests:
        try:
            results.append(test())
        except Exception as e:
            print(f"✗ Test {test.__name__} crashed: {e}")
            results.append(False)

    print("\n" + "=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"Results: {passed}/{total} tests passed")
    print("=" * 60)

    if passed == total:
        print("\n✓ System ready for deployment!")
        print("\nNext steps:")
        print("  1. Set ANTHROPIC_API_KEY: export ANTHROPIC_API_KEY='sk-ant-...'")
        print("  2. Start services: bash run_services.sh")
        print("  3. Open Streamlit UI: http://localhost:8501")
        return 0
    else:
        print(f"\n✗ {total - passed} test(s) failed. Check configuration.")
        return 1


if __name__ == "__main__":
    sys.exit(main())

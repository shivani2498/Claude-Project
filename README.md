# AI Loan Approval System — Multi-Agent Architecture

A production-ready distributed multi-agent AI system for automated loan application analysis and decision-making using Claude Sonnet 4.6, LangGraph, and FastMCP.

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Streamlit Web UI                            │
│                  (Form + Results Display)                       │
└────────────────────────┬────────────────────────────────────────┘
                         │ HTTP POST /api/v1/loan/apply
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              FastAPI Microservice (Port 8000)                  │
│                   RESTful Gateway                              │
└────────────────────────┬────────────────────────────────────────┘
                         │ 
                         ▼
        ┌────────────────────────────────────────────┐
        │     LangGraph Orchestration Engine         │
        │    (Sequential Pipeline Coordination)      │
        └────────────────────────────────────────────┘
                    ▼     ▼     ▼     ▼
        ┌──────────────────────────────────────────────────────────┐
        │  Domain-Specific Claude Sonnet 4.6 Agents               │
        │  (Each with dedicated MCP tool server)                  │
        │                                                          │
        │  ┌───────────────────┐  ┌──────────────────────────┐   │
        │  │ Profile Agent     │  │ Financial Risk Agent     │   │
        │  │ (MCP: ApplicantDB)│  │ (MCP: RiskRulesDB)       │   │
        │  └───────────────────┘  └──────────────────────────┘   │
        │                                                          │
        │  ┌───────────────────┐  ┌──────────────────────────┐   │
        │  │ Decision Agent    │  │ Compliance Agent         │   │
        │  │ (MCP: DecisionSyn)│  │ (MCP: NotificationSys)   │   │
        │  └───────────────────┘  └──────────────────────────┘   │
        └──────────────────────────────────────────────────────────┘
```

## Features

✅ **Multi-Agent Architecture**: 4 domain-specific Claude agents collaborate through orchestration  
✅ **Agentic Tool Use**: Agents use Claude's native tool-calling with FastMCP servers  
✅ **Prompt Caching**: Ephemeral cache on system prompts for cost optimization  
✅ **Real MCP Servers**: Each agent connects to stdio-based FastMCP tool servers  
✅ **Structured Outputs**: All agent results are Pydantic models with validation  
✅ **Sequential Pipeline**: Profile → Risk → Decision → Compliance workflow  
✅ **Audit Trail**: Complete compliance logging and decision tracking  
✅ **Fast Processing**: In-memory mock data, no database latency  
✅ **Production Ready**: Error handling, logging, CORS, async/await  

## Agent Responsibilities

### 1. **Applicant Profile Agent**
- Analyzes employment history and stability
- Retrieves credit history and verification status
- Checks application completeness
- Output: Income stability score, employment risk level, credit summary

### 2. **Financial Risk Analysis Agent**
- Calculates debt-to-income (DTI) ratio
- Assesses credit score risk level
- Evaluates loan amount relative to income
- Detects anomalous patterns
- Output: DTI ratio, credit risk, loan risk, anomalies

### 3. **Loan Decision Agent**
- Computes composite risk score (0-100)
- Applies decision rules for classification
- Generates confidence level
- Output: APPROVED | REJECTED | MANUAL_REVIEW

### 4. **Compliance & Action Orchestrator Agent**
- Generates unique case IDs for audit trail
- Logs compliance actions
- Sends notifications (mocked)
- Retrieves regulatory requirements
- Output: Case ID, notification status, compliance summary

## Quick Start

### 1. **Setup Environment**

```bash
cd /home/ubuntu/loan-approval-system
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. **Configure API Key**

```bash
cp .env.example .env
# Edit .env and add your Anthropic API key
export ANTHROPIC_API_KEY="sk-ant-..."
```

### 3. **Start Services**

```bash
bash run_services.sh
```

This starts:
- **FastAPI**: http://localhost:8000 (OpenAPI docs: http://localhost:8000/docs)
- **Streamlit UI**: http://localhost:8501

### 4. **Submit a Loan Application**

Visit http://localhost:8501 and fill out the form, or use the API directly:

```bash
curl -X POST http://localhost:8000/api/v1/loan/apply \
  -H "Content-Type: application/json" \
  -d '{
    "application": {
      "applicant_id": "APP001",
      "age": 32,
      "income": 750000.0,
      "employment_type": "SALARIED",
      "credit_score": 720,
      "loan_amount": 2500000.0,
      "tenure_months": 240,
      "existing_liabilities": 5000.0,
      "location": "Mumbai"
    }
  }'
```

## API Endpoints

### Health Check
```
GET /api/v1/health
Response: { "status": "ok", "model": "claude-sonnet-4-6", "version": "1.0.0" }
```

### Sample Application
```
GET /api/v1/loan/sample
Response: Pre-filled LoanApplication for testing
```

### Apply for Loan (Full Pipeline)
```
POST /api/v1/loan/apply
Request: { "application": LoanApplication }
Response: {
  "success": bool,
  "result": {
    "application_id": str,
    "profile_result": ApplicantProfileResult,
    "risk_result": FinancialRiskResult,
    "decision_result": LoanDecisionResult,
    "compliance_result": ComplianceResult,
    "processing_log": [str],
    "total_processing_time_ms": float
  }
}
```

## Project Structure

```
loan-approval-system/
├── config.py                      # Settings via pydantic-settings
├── requirements.txt               # Dependencies
├── .env.example                   # Environment template
├── run_services.sh               # Service runner script
│
├── shared/
│   ├── models.py                 # Pydantic models
│
├── mcp_servers/                  # FastMCP tool servers (4 standalone scripts)
│   ├── applicant_db_server.py
│   ├── risk_rules_server.py
│   ├── decision_synthesis_server.py
│   └── notification_server.py
│
├── agents/                       # Claude agents (tool-use via MCP)
│   ├── base_agent.py            # Abstract base class with MCP lifecycle
│   ├── applicant_profile_agent.py
│   ├── financial_risk_agent.py
│   ├── loan_decision_agent.py
│   └── compliance_agent.py
│
├── orchestrator/                # LangGraph workflow
│   ├── state.py                # LoanWorkflowState TypedDict
│   ├── nodes.py                # 4 async node functions
│   └── workflow.py             # StateGraph compilation
│
├── microservice/               # FastAPI app
│   ├── main.py                # Routes and lifespan
│   └── schemas.py             # Request/response models
│
└── ui/                         # Streamlit UI
    └── app.py                  # Web form + results display
```

## Technical Details

### MCP Server Lifecycle
- Each agent spawns its MCP server as subprocess on first `run()` call
- Server stays alive for duration of agentic loop (multi-turn tool use)
- Server exits when async context manager closes
- Next request spawns a fresh server

### Agentic Loop
1. Agent sends LoanApplication JSON + context to Claude
2. Claude calls tools (gets applied, DTI, credit risk, etc.)
3. MCP server executes tool, returns result
4. Claude receives result, makes next tool call or completes
5. Agent extracts final JSON from Claude response
6. Parse result into Pydantic model

### Prompt Caching
- System prompts cached with `cache_control.type="ephemeral"`
- 5-minute TTL by default (or 1h for persistent cache)
- Cost savings on multi-turn conversations within single agent execution

### Workflow State
- Uses LangGraph `StateGraph(LoanWorkflowState)` for state management
- Sequential edges: START → profile → risk → decision → compliance → END
- `processing_log` field accumulates via `Annotated[List[str], operator.add]`
- Each node returns partial state dict, LangGraph merges via last-write-wins

## Mock Data

### ApplicantDB Server
- 10 pre-seeded applicant records (APP001–APP010)
- Credit histories with payment records and defaults
- Employment stability scores by type

### RiskRulesDB Server
- DTI thresholds: green (<0.35), warning (<0.50), reject (<0.65)
- Credit score bands: CRITICAL (300–549), HIGH (550–649), etc.
- Loan-to-income ratio evaluation
- Anomaly patterns: extreme ratios, debt overload, young high-loan, etc.

### DecisionSynthesis Server
- Composite risk score calculation with weighted components
- Hard-rejection triggers (CRITICAL credit, REJECT DTI, 3+ anomalies)
- Auto-approve for low-risk (score <30, no anomalies)
- Manual-review zone (score 30–60)

### NotificationSystem Server
- In-memory case registry for audit trail
- Notification log (mocked as in-memory list)
- Compliance action log with sequence numbers
- Regulatory requirements by jurisdiction (India: FAIR_PRACTICES_CODE_2012)

## Example Decision Outcomes

### ✅ APPROVED
- Salaried applicant (income ₹750K, stable)
- High credit score (720)
- DTI ratio <0.35
- Low loan-to-income ratio
- No anomalies
- **Confidence**: 90%

### ❌ REJECTED
- Unemployed applicant
- Poor credit score (<400)
- High DTI ratio (>0.65)
- Multiple anomalies (extreme LTI, poor credit + large loan)
- **Confidence**: 95%

### ⚠️ MANUAL_REVIEW
- Mixed signals (moderate DTI, fair credit)
- Some completeness flags (low income, young age)
- Composite risk score 35–60 (moderate zone)
- **Confidence**: 55–70%

## Testing

### Test MCP Server Directly
```bash
source venv/bin/activate
python mcp_servers/applicant_db_server.py
# Server waits on stdin for MCP protocol messages
# Ctrl+C to exit
```

### Test Single Agent
```python
import asyncio
from agents.applicant_profile_agent import ApplicantProfileAgent

async def test():
    agent = ApplicantProfileAgent()
    result = await agent.run('{"applicant_id": "APP001"}')
    print(result)

asyncio.run(test())
```

### Test Orchestrator
```python
import asyncio
from orchestrator.workflow import loan_workflow

async def test():
    state = {
        "application": {"applicant_id": "APP001", "age": 32, ...},
        "profile_result": None,
        "risk_result": None,
        "decision_result": None,
        "compliance_result": None,
        "error": None,
        "processing_log": [],
    }
    result = await loan_workflow.ainvoke(state)
    print(result["decision_result"])

asyncio.run(test())
```

## Performance Characteristics

- **Startup**: 5–10s (dependency imports)
- **Per-request**: 30–90s (4 sequential Claude API calls)
- **API call**: 8–15s each (model latency + token count)
- **MCP overhead**: <1s per agent (stdio startup + tool discovery)
- **Throughput**: ~1–2 applications/minute (serial processing)

## Scaling Considerations

1. **Parallel agents**: Modify LangGraph to use conditional edges for concurrent risk/profile analysis
2. **Caching**: Enable 1h TTL on system prompts for repeated applicant types
3. **Batch mode**: Use Anthropic batch API for bulk applications (no real-time requirement)
4. **Database**: Replace mock data with PostgreSQL for persistence and rule versioning
5. **Message queue**: Add Celery/Redis for async job dispatch and result polling
6. **Monitoring**: Integrate OpenTelemetry for APM and cost tracking

## Production Checklist

- [ ] Set up proper `.env` file with `ANTHROPIC_API_KEY`
- [ ] Configure CORS allowed origins (restrict from `["*"]`)
- [ ] Add request authentication/authorization layer
- [ ] Set up centralized logging (e.g., ELK, Datadog)
- [ ] Configure error alerting (Sentry, PagerDuty)
- [ ] Run unit tests: `pytest tests/`
- [ ] Load test: 10–50 concurrent requests
- [ ] Add database layer for audit trail persistence
- [ ] Containerize with Docker + Docker Compose
- [ ] Set up CI/CD pipeline (GitHub Actions, GitLab CI)
- [ ] Document compliance requirements (GDPR, fair lending laws)

## Troubleshooting

### `ANTHROPIC_API_KEY not set`
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
# Or add to .env file
```

### `Module not found` errors
```bash
source venv/bin/activate
pip install -r requirements.txt
export PYTHONPATH="/home/ubuntu/loan-approval-system:$PYTHONPATH"
```

### MCP server subprocess fails to start
- Check Python interpreter path: `which python`
- Verify MCP server script has `if __name__ == "__main__": mcp.run(transport="stdio")`
- Test server directly: `python mcp_servers/applicant_db_server.py`

### Streamlit won't connect to API
- Ensure FastAPI is running: `curl http://localhost:8000/api/v1/health`
- Check firewall/port availability
- Verify CORS is enabled in FastAPI

### Agent timeout (>180s)
- Check Anthropic API rate limits
- Reduce `max_tokens` in config if token count is excessive
- Profile agent performance: `time python -m cProfile -s cumtime test_agent.py`

## References

- [Anthropic API Docs](https://docs.anthropic.com)
- [Claude Models](https://docs.anthropic.com/models)
- [FastMCP](https://github.com/jlowin/fastmcp)
- [LangGraph](https://langchain-ai.github.io/langgraph/)
- [MCP Specification](https://modelcontextprotocol.io)

## License

This project is provided as-is for educational and demonstration purposes.

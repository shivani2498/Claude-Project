# Quick Start Guide

## 1. Activate Virtual Environment

```bash
cd /home/ubuntu/loan-approval-system
source venv/bin/activate
```

## 2. Set API Key

Get your API key from [console.anthropic.com](https://console.anthropic.com/keys)

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

Or add to `.env` file:

```bash
cp .env.example .env
# Edit .env and add: ANTHROPIC_API_KEY=sk-ant-...
```

## 3. Validate System

```bash
python test_system.py
```

Expected output:
```
Results: 5/5 tests passed
✓ System ready for deployment!
```

## 4. Start Services

```bash
bash run_services.sh
```

This will start:
- **FastAPI** on http://localhost:8000
- **Streamlit UI** on http://localhost:8501

## 5. Open Browser

Visit: **http://localhost:8501**

Fill out the loan application form and click "Analyze Application"

## Sample Data

Pre-filled forms use:
- **Applicant ID**: APP001
- **Age**: 32
- **Annual Income**: ₹750,000
- **Employment**: SALARIED
- **Credit Score**: 720
- **Loan Amount**: ₹2,500,000
- **Tenure**: 240 months
- **Location**: Mumbai

## API Examples

### Get Health Status
```bash
curl http://localhost:8000/api/v1/health
```

### Get Sample Application
```bash
curl http://localhost:8000/api/v1/loan/sample
```

### Submit Loan Application
```bash
curl -X POST http://localhost:8000/api/v1/loan/apply \
  -H "Content-Type: application/json" \
  -d '{
    "application": {
      "applicant_id": "APP001",
      "age": 32,
      "income": 750000,
      "employment_type": "SALARIED",
      "credit_score": 720,
      "loan_amount": 2500000,
      "tenure_months": 240,
      "existing_liabilities": 5000,
      "location": "Mumbai"
    }
  }'
```

## Decision Logic

### ✅ APPROVED (Confidence 90%+)
- Low DTI ratio (<35%)
- Good credit score (700+)
- Stable employment (SALARIED)
- No anomalies

### ⚠️ MANUAL_REVIEW (Confidence 55-70%)
- Moderate risk factors
- Mixed employment type or fair credit
- Some completeness flags

### ❌ REJECTED (Confidence 95%+)
- High DTI ratio (>65%)
- Poor credit score (<400)
- Multiple anomalies
- Unemployed status

## Stopping Services

```bash
# Press Ctrl+C in the terminal running run_services.sh
# Or from another terminal:
pkill -f uvicorn
pkill -f streamlit
```

## Troubleshooting

### Connection refused
Make sure both services started:
```bash
curl http://localhost:8000/api/v1/health
```

### Timeout on analysis
- First request may take 30-90 seconds (API latency)
- Subsequent requests: 15-30 seconds

### API key error
```
anthropic.AuthenticationError: Invalid API key
```
→ Check `export ANTHROPIC_API_KEY` is set correctly

### Port already in use
```
Address already in use
```
→ Kill existing processes:
```bash
lsof -i :8000
lsof -i :8501
kill -9 <PID>
```

## Files & Structure

```
📦 loan-approval-system/
├── 📄 README.md              # Full documentation
├── 📄 QUICKSTART.md          # This file
├── 📄 test_system.py         # Validation script
├── 📄 requirements.txt
├── 📄 .env.example
│
├── 🗂️  mcp_servers/          # Tool servers (auto-spawned by agents)
│   ├── applicant_db_server.py
│   ├── risk_rules_server.py
│   ├── decision_synthesis_server.py
│   └── notification_server.py
│
├── 🗂️  agents/               # Claude agents (tool-calling)
│   ├── base_agent.py
│   ├── applicant_profile_agent.py
│   ├── financial_risk_agent.py
│   ├── loan_decision_agent.py
│   └── compliance_agent.py
│
├── 🗂️  orchestrator/         # LangGraph workflow
│   ├── state.py
│   ├── nodes.py
│   └── workflow.py
│
├── 🗂️  microservice/         # FastAPI
│   ├── main.py
│   └── schemas.py
│
├── 🗂️  ui/                   # Streamlit
│   └── app.py
│
└── 🗂️  shared/               # Models & config
    ├── models.py
    └── config.py
```

## Next Steps

1. ✅ System structure validated
2. ✅ Dependencies installed
3. ✅ API key configured
4. ▶️ Services running
5. ▶️ UI accessible
6. ▶️ Submit first application

Then explore:
- API documentation: http://localhost:8000/docs
- FastAPI ReDoc: http://localhost:8000/redoc
- Check orchestrator logs for agent reasoning
- Try different applicant profiles (UNEMPLOYED, low credit, etc.)

Enjoy! 🚀

# 🚀 QUICK START GUIDE - TaxSmart India MVP

## Prerequisites

Make sure you have installed:
1. **Ollama** - Download from https://ollama.ai
2. **Python 3.8+** - Check with `python3 --version`
3. **Git** (optional)

## Step 1: Setup Ollama & Gemma4

```bash
# Open a terminal and start Ollama service
ollama serve

# In another terminal, pull Gemma4 model (first time only)
ollama pull gemma:7b

# Verify it's working
curl http://localhost:11434/api/tags
```

**Keep the `ollama serve` terminal open!**

## Step 2: Setup Backend

```bash
# Navigate to project
cd /Users/ashivam/Documents/tax_calculator_and-saver/backend

# Install Python dependencies
pip3 install -r requirements.txt

# Start the backend API
python3 -m uvicorn app.main:app --reload --port 8000
```

You should see:
```
✅ Database initialized
Uvicorn running on http://0.0.0.0:8000
```

**Keep this terminal open too!**

## Step 3: Test the System

In a new terminal:

```bash
# Navigate to backend folder
cd /Users/ashivam/Documents/tax_calculator_and-saver/backend

# Option A: Quick calculation test
curl -X POST "http://localhost:8000/api/test/quick-calculate?gross_salary=1200000&hra=300000&deduction_80c=150000&deduction_80d=50000&tds_deducted=80000"

# Option B: Test calculator directly
python3 test_calculator.py

# Option C: Full API test (after changing port to 8000 or 8001)
python3 test_final.py
```

## Step 4: Use the API

### Create a Tax Session

```bash
curl -X POST "http://localhost:8000/api/session/create?username=ashivam"
```

Response:
```json
{
  "session_id": 1,
  "user_id": 1
}
```

### Upload a Document

```bash
curl -X POST "http://localhost:8000/api/documents/upload?session_id=1" \
  -F "file=@/path/to/form16.pdf"
```

### Calculate Tax

```bash
curl -X POST "http://localhost:8000/api/calculate-tax?session_id=1"
```

### Generate PDF Report

```bash
curl -X POST "http://localhost:8000/api/generate-report?session_id=1" > tax_report.pdf
open tax_report.pdf
```

## Useful Endpoints

| Endpoint | Purpose |
|----------|---------|
| `GET /api/health` | Check if API & Ollama are working |
| `GET /docs` | View interactive API documentation |
| `POST /api/session/create` | Start a new tax calculation session |
| `POST /api/documents/upload` | Upload & extract documents |
| `POST /api/calculate-tax` | Calculate tax liability |
| `POST /api/generate-report` | Get PDF report |

## Troubleshooting

### "Ollama not running"
```bash
# Make sure Ollama service is started
ollama serve

# Check if working
curl http://localhost:11434/api/tags
```

### "Port 8000 already in use"
```bash
# Use a different port
python3 -m uvicorn app.main:app --reload --port 8001
```

### "Module not found errors"
```bash
# Reinstall dependencies
pip3 install -r requirements.txt

# Or use a virtual environment
python3 -m venv venv
source venv/bin/activate
pip3 install -r requirements.txt
```

### "Cannot extract text from document"
- Ensure your PDF/image is clear and readable
- PDF should not be scanned-only (needs embedded text)
- Try a high-quality image if using photos

## Example Workflows

### Workflow 1: Quick Tax Calculation (No Documents)

```bash
# Just calculate tax for given numbers
curl -X POST "http://localhost:8000/api/test/quick-calculate" \
  -G \
  --data-urlencode "gross_salary=1500000" \
  --data-urlencode "hra=400000" \
  --data-urlencode "deduction_80c=150000" \
  --data-urlencode "deduction_80d=25000" \
  --data-urlencode "tds_deducted=100000"
```

### Workflow 2: Full Document-Based Calculation

```bash
# 1. Create session
SESSION_ID=$(curl -s -X POST "http://localhost:8000/api/session/create?username=user1" | python3 -c "import sys, json; print(json.load(sys.stdin)['session_id'])")
echo "Session: $SESSION_ID"

# 2. Upload Form 16
curl -X POST "http://localhost:8000/api/documents/upload?session_id=$SESSION_ID" \
  -F "file=@form16.pdf"

# 3. Upload Salary Slip
curl -X POST "http://localhost:8000/api/documents/upload?session_id=$SESSION_ID" \
  -F "file=@salary_slip.pdf"

# 4. Calculate Tax
curl -X POST "http://localhost:8000/api/calculate-tax?session_id=$SESSION_ID"

# 5. Generate Report
curl -X POST "http://localhost:8000/api/generate-report?session_id=$SESSION_ID" > tax_report.pdf
```

## Next Steps

1. **Build Frontend** - React with Vite for UI
2. **Add Investment Recommendations** - Based on tax savings
3. **Implement Chatbot** - Q&A using Gemma4
4. **Add Multi-Year History** - Track tax over years
5. **Deploy** - Docker + AWS/Cloud

## Files Reference

```
backend/
├── app/main.py                 # FastAPI app & routes
├── app/tax_calculator.py       # Tax calculation logic
├── app/document_processor.py   # PDF/Image extraction
├── app/ollama_service.py       # Gemma4 integration
├── app/pdf_generator.py        # PDF report generation
├── requirements.txt            # Python dependencies
├── test_calculator.py          # Test calculator
└── test_final.py              # Test API
```

## Documentation

- `README.md` - Full technical documentation
- `IMPLEMENTATION_SUMMARY.md` - What was built
- `TaxSmart_India_Solution_Design.docx` - Original requirements

---

**Questions?** Check the logs or run `curl http://localhost:8000/docs` for API documentation.

**Ready to build the frontend?** Let's add React next!

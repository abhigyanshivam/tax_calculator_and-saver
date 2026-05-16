# TaxSmart India - Simple MVP

An AI-powered tax calculator MVP for Indian salaried employees. Calculate your tax liability, compare Old vs New regime, and get a PDF report.

## 🎯 Features (MVP v0.1)

- **Document Upload**: Upload Form 16, salary slips, and investment proofs (PDF/Images)
- **AI Extraction**: Extract financial data using Gemma4 via Ollama (local LLM)
- **Tax Calculation**: Calculate tax under both Old Regime (with deductions) and New Regime (FY 2025-26)
- **Regime Comparison**: Side-by-side comparison with savings recommendation
- **PDF Report**: Generate professional PDF report with all calculations
- **Local & Private**: All processing done locally, no cloud APIs (except optional web search)

## 📋 Prerequisites

### 1. Install Ollama & Gemma4

```bash
# Install Ollama from https://ollama.ai

# Pull Gemma model
ollama pull gemma:7b

# Start Ollama service
ollama serve
```

Keep the Ollama service running in a separate terminal.

### 2. Python 3.8+

```bash
python3 --version
```

## 🚀 Quick Start

### Step 1: Install Dependencies

```bash
cd backend
pip3 install -r requirements.txt
```

### Step 2: Start Backend API

```bash
cd backend
python3 -m uvicorn app.main:app --reload --port 8000
```

You should see:
```
✅ Database initialized
Uvicorn running on http://127.0.0.1:8000
```

### Step 3: Test the API

In a new terminal:

```bash
cd backend
python3 test_api.py
```

Or manually test with curl:

```bash
# Health check
curl http://localhost:8000/api/health

# Quick calculation
curl -X POST "http://localhost:8000/api/test/quick-calculate?gross_salary=1200000&hra=300000&deduction_80c=150000&tds_deducted=80000"
```

### Step 4: Full Workflow

```bash
# 1. Create a session
curl -X POST "http://localhost:8000/api/session/create?username=test_user"
# Returns: {"session_id": 1, "user_id": 1}

# 2. Upload a document
curl -X POST "http://localhost:8000/api/documents/upload?session_id=1" \
  -F "file=@/path/to/form16.pdf"

# 3. Calculate tax
curl -X POST "http://localhost:8000/api/calculate-tax?session_id=1"

# 4. Generate PDF report
curl -X POST "http://localhost:8000/api/generate-report?session_id=1" > tax_report.pdf
```

## 📁 Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app & routes
│   ├── database.py             # SQLite setup
│   ├── ollama_service.py       # Gemma4 integration
│   ├── document_processor.py   # PDF/Image extraction
│   ├── tax_calculator.py       # Core tax logic
│   └── pdf_generator.py        # PDF report generation
├── requirements.txt
├── test_api.py                 # API test script
├── test_calculator.py          # Calculator test script
└── tax_calculator.db           # SQLite database (auto-created)
```

## 💡 Tax Calculation Details

### Old Regime (FY 2025-26)
- **Slabs**: 0% up to ₹2.5L, 5% (₹2.5-5L), 20% (₹5-10L), 30% (above ₹10L)
- **Deductions**: 80C (₹1.5L), 80CCD(1B) (₹50K), 80D, 80E, 80G, 80TTA, HRA, LTA, Home Loan Interest
- **Standard Deduction**: ₹50,000

### New Regime (FY 2025-26)
- **Slabs**: 0% (up to ₹3L), 5% (₹3-7L), 10% (₹7-10L), 15% (₹10-12L), 20% (₹12-15L), 30% (above ₹15L)
- **Rebate u/s 87A**: Zero tax for income up to ₹7L
- **Deductions**: Only standard deduction (₹75K) + Employer NPS
- **No HRA/Other deductions**: These are taxable in new regime

### Both Regimes
- **Surcharge**: Applied based on income slabs
- **Health & Education Cess**: 4% on total tax
- **TDS Deduction**: Automatically subtracted to show net tax payable or refund due

## 🔧 API Endpoints

### Health & Info
```
GET  /api/health                          - Check API & Ollama status
```

### Sessions
```
POST /api/session/create?username=X       - Create new tax session
GET  /api/session/{session_id}            - Get session details
```

### Documents
```
POST /api/documents/upload?session_id=X   - Upload & extract document
```

### Calculations
```
POST /api/calculate-tax?session_id=X      - Calculate tax for session
POST /api/generate-report?session_id=X    - Generate PDF report
```

### Testing
```
POST /api/test/quick-calculate?...        - Quick tax calculation (no DB)
```

## 🤖 How Document Extraction Works

1. **Upload**: PDF or image uploaded
2. **Text Extraction**: PyPDF2 for PDFs, Tesseract OCR for images
3. **Classification**: Gemma4 identifies document type (Form 16, salary slip, etc.)
4. **Extraction**: Gemma4 extracts structured JSON with financial data
5. **Storage**: Data stored in SQLite with document reference
6. **Tax Calculation**: Data used to calculate tax liability

## 📊 Sample Output

```
======================================================================
💰 TAX CALCULATION TEST
======================================================================

📊 OLD REGIME:
  Gross Income:     ₹    1,000,000.00
  Deductions:       ₹      300,000.00
  Taxable Income:   ₹      700,000.00
  Income Tax:       ₹       52,500.00
  Total Tax:        ₹       54,600.00
  Tax Payable:      ₹            0.00
  Effective Rate:              5.46%

📊 NEW REGIME:
  Gross Income:     ₹    1,400,000.00
  Taxable Income:   ₹    1,325,000.00
  Income Tax:       ₹      105,000.00
  Total Tax:        ₹      109,200.00
  Tax Payable:      ₹       29,200.00
  Effective Rate:              7.80%

💡 RECOMMENDATION: OLD REGIME
   Potential Savings: ₹54,600.00
======================================================================
```

## 🔒 Privacy & Security

- **Local Processing**: All files processed locally, no upload to cloud
- **Encrypted Storage**: Documents stored in `/backend/uploads/`
- **SQLite Database**: Local database, no cloud sync
- **No Training Data**: Ollama/Gemma4 runs locally, no data sent to external services

## ⚠️ Limitations & Known Issues

1. **Ollama Required**: Must have Ollama running locally
2. **Internet-Dependent**: First model download requires internet
3. **Extraction Accuracy**: Depends on Gemma4 model quality and document clarity
4. **Limited Documents**: MVP supports Form 16, salary slips, investment proofs
5. **No OCR Fallback**: Tesseract not included by default (brew install tesseract)

## 🧪 Testing

### Test Tax Calculator
```bash
cd backend
python3 test_calculator.py
```

### Test API Endpoints
```bash
cd backend
python3 test_api.py
```

## 🛠️ Future Enhancements

- [ ] React frontend with upload UI
- [ ] Investment recommendations engine
- [ ] Multi-year tax history
- [ ] AI chatbot for tax Q&A
- [ ] Support for freelance/business income
- [ ] Regional language support
- [ ] Mobile app

## 📝 License

MIT - Feel free to use and modify

## 🤝 Support

For issues or questions:
1. Check if Ollama is running: `ollama serve`
2. Verify database: `ls backend/tax_calculator.db`
3. Test calculator: `python3 backend/test_calculator.py`
4. Check API logs for errors

---

**Built with Python + FastAPI + Ollama + Gemma4**

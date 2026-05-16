from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import json
import os
import tempfile
from pathlib import Path
from typing import List

# Import our modules
from app.database import init_db, DATABASE_PATH, UPLOAD_DIR
from app.ollama_service import extract_from_text, check_ollama_connection, get_available_models
from app.document_processor import extract_text_from_document, classify_document
from app.tax_calculator import TaxCalculator
from app.pdf_generator import generate_tax_report

# Initialize app
app = FastAPI(title="TaxSmart India API", version="0.1.0")

# Add CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_db()
    print("✅ Database initialized")

# ============ Health Check ============

@app.get("/api/health")
async def health_check():
    """Check API and Ollama health."""
    ollama_status = check_ollama_connection()
    return {
        "status": "ok",
        "ollama_connected": ollama_status,
        "available_models": get_available_models() if ollama_status else [],
    }

# ============ Session Management ============

@app.post("/api/session/create")
async def create_session(username: str = "default_user"):
    """Create a new tax calculation session."""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Get or create user
        cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        
        if not user:
            cursor.execute("INSERT INTO users (username) VALUES (?)", (username,))
            user_id = cursor.lastrowid
        else:
            user_id = user[0]
        
        # Create session
        cursor.execute("INSERT INTO sessions (user_id, status) VALUES (?, ?)", (user_id, "active"))
        session_id = cursor.lastrowid
        
        # Create financial data row
        cursor.execute("INSERT INTO financial_data (session_id) VALUES (?)", (session_id,))
        
        conn.commit()
        conn.close()
        
        return {"session_id": session_id, "user_id": user_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/session/{session_id}")
async def get_session(session_id: int):
    """Get session details and financial data."""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Get session
        cursor.execute("SELECT * FROM sessions WHERE id = ?", (session_id,))
        session = cursor.fetchone()
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Get financial data
        cursor.execute("SELECT * FROM financial_data WHERE session_id = ?", (session_id,))
        fin_data_row = cursor.fetchone()
        
        # Get documents
        cursor.execute("SELECT id, filename, doc_type, created_at FROM documents WHERE session_id = ?", (session_id,))
        documents = cursor.fetchall()
        
        conn.close()
        
        return {
            "session_id": session_id,
            "status": session[3],
            "documents_count": len(documents),
            "documents": [{"id": d[0], "filename": d[1], "type": d[2]} for d in documents],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ Document Upload & Extraction ============

@app.post("/api/documents/upload")
async def upload_document(session_id: int, file: UploadFile = File(...)):
    """Upload a document and extract financial data using Gemma4."""
    try:
        # Check Ollama
        if not check_ollama_connection():
            raise HTTPException(status_code=503, detail="Ollama not running. Start with: ollama serve")
        
        # Save file
        file_path = UPLOAD_DIR / f"session_{session_id}_{file.filename}"
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Extract text from document
        text, is_pdf = extract_text_from_document(str(file_path))
        
        if not text or len(text.strip()) < 50:
            raise HTTPException(status_code=400, detail="Could not extract text from document")
        
        # Classify document
        doc_type = classify_document(text)
        
        print(f"📄 {file.filename} → Type: {doc_type}")
        
        # Extract data using Gemma4
        extracted_data = extract_from_text(text, doc_type)
        
        if "error" in extracted_data:
            print(f"⚠️  Extraction warning: {extracted_data['error']}")
            # Continue anyway with empty data
            extracted_data = {}
        
        # Store in database
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute(
            """INSERT INTO documents 
               (session_id, filename, doc_type, file_path, extracted_data)
               VALUES (?, ?, ?, ?, ?)""",
            (session_id, file.filename, doc_type, str(file_path), json.dumps(extracted_data))
        )
        doc_id = cursor.lastrowid
        
        # Update financial data from extraction
        if extracted_data and not extracted_data.get("error"):
            update_financial_data(cursor, session_id, extracted_data)
        
        conn.commit()
        conn.close()
        
        return {
            "document_id": doc_id,
            "filename": file.filename,
            "doc_type": doc_type,
            "extracted_data": extracted_data,
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload error: {str(e)}")

def update_financial_data(cursor, session_id: int, extracted_data: dict):
    """Update financial data based on extracted document data."""
    updates = {}
    
    # Map extracted fields to database columns
    field_mapping = {
        "gross_salary": "gross_salary",
        "basic_pay": "gross_salary",
        "hra": "hra",
        "special_allowance": "special_allowance",
        "lta": "lta",
        "tds_deducted": "tds_deducted",
        "income_tax": "tds_deducted",
        "amount": "deduction_80c",  # Placeholder
    }
    
    for extracted_key, db_column in field_mapping.items():
        if extracted_key in extracted_data and extracted_data[extracted_key]:
            try:
                value = float(extracted_data[extracted_key])
                updates[db_column] = value
            except (ValueError, TypeError):
                pass
    
    if updates:
        # Build UPDATE query
        set_clause = ", ".join([f"{col} = ?" for col in updates.keys()])
        values = list(updates.values()) + [session_id]
        
        cursor.execute(
            f"UPDATE financial_data SET {set_clause} WHERE session_id = ?",
            values
        )

# ============ Tax Calculation ============

@app.post("/api/calculate-tax")
async def calculate_tax(session_id: int):
    """Calculate tax for the session."""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Get financial data
        cursor.execute("SELECT * FROM financial_data WHERE session_id = ?", (session_id,))
        row = cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="No financial data found")
        
        # Convert to dictionary
        columns = [
            "id", "session_id", "gross_salary", "hra", "special_allowance", "lta",
            "other_allowance", "tds_deducted", "deduction_80c", "deduction_80ccd_1b",
            "deduction_80d", "deduction_80e", "deduction_80g", "deduction_80tta",
            "home_loan_interest", "hra_exemption", "lta_exemption", "stcg", "ltcg", "updated_at"
        ]
        financial_data = {columns[i]: row[i] for i in range(len(columns))}
        
        # Calculate tax
        calculator = TaxCalculator()
        tax_comparison = calculator.compare_regimes(financial_data)
        
        # Store calculation
        old_tax = tax_comparison["old_regime"]["total_tax"]
        new_tax = tax_comparison["new_regime"]["total_tax"]
        recommended = tax_comparison["recommended_regime"]
        savings = tax_comparison["potential_savings"]
        
        cursor.execute(
            """INSERT INTO tax_calculations 
               (session_id, old_regime_tax, new_regime_tax, recommended_regime, savings)
               VALUES (?, ?, ?, ?, ?)""",
            (session_id, old_tax, new_tax, recommended, savings)
        )
        
        conn.commit()
        conn.close()
        
        return tax_comparison
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ PDF Report Generation ============

@app.post("/api/generate-report")
async def generate_report(session_id: int):
    """Generate PDF report for the session."""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Get financial data
        cursor.execute("SELECT * FROM financial_data WHERE session_id = ?", (session_id,))
        fin_row = cursor.fetchone()
        
        if not fin_row:
            raise HTTPException(status_code=404, detail="No financial data found")
        
        # Get latest calculation
        cursor.execute(
            "SELECT * FROM tax_calculations WHERE session_id = ? ORDER BY calculated_at DESC LIMIT 1",
            (session_id,)
        )
        calc_row = cursor.fetchone()
        
        if not calc_row:
            # Calculate if not done yet
            cursor.execute("SELECT * FROM financial_data WHERE session_id = ?", (session_id,))
            row = cursor.fetchone()
            columns = [
                "id", "session_id", "gross_salary", "hra", "special_allowance", "lta",
                "other_allowance", "tds_deducted", "deduction_80c", "deduction_80ccd_1b",
                "deduction_80d", "deduction_80e", "deduction_80g", "deduction_80tta",
                "home_loan_interest", "hra_exemption", "lta_exemption", "stcg", "ltcg", "updated_at"
            ]
            financial_data = {columns[i]: row[i] for i in range(len(columns))}
            
            calculator = TaxCalculator()
            tax_comparison = calculator.compare_regimes(financial_data)
        else:
            # Reconstruct tax_comparison from database
            columns = [
                "id", "session_id", "old_regime_tax", "new_regime_tax", "recommended_regime",
                "savings", "calculated_at"
            ]
            calc_data = {columns[i]: calc_row[i] for i in range(len(columns))}
            
            # Reconstruct financial data
            fin_columns = [
                "id", "session_id", "gross_salary", "hra", "special_allowance", "lta",
                "other_allowance", "tds_deducted", "deduction_80c", "deduction_80ccd_1b",
                "deduction_80d", "deduction_80e", "deduction_80g", "deduction_80tta",
                "home_loan_interest", "hra_exemption", "lta_exemption", "stcg", "ltcg", "updated_at"
            ]
            financial_data = {fin_columns[i]: fin_row[i] for i in range(len(fin_columns))}
            
            # Recalculate for detailed breakdown
            calculator = TaxCalculator()
            tax_comparison = calculator.compare_regimes(financial_data)
        
        conn.close()
        
        # Generate PDF
        pdf_bytes = generate_tax_report(financial_data, tax_comparison, session_id)
        
        # Save to file
        report_path = UPLOAD_DIR / f"report_session_{session_id}.pdf"
        with open(report_path, "wb") as f:
            f.write(pdf_bytes)
        
        return FileResponse(report_path, media_type="application/pdf", filename=f"tax_report_{session_id}.pdf")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ Test Endpoint ============

@app.post("/api/test/quick-calculate")
async def quick_calculate(
    gross_salary: float,
    hra: float = 0,
    deduction_80c: float = 0,
    deduction_80d: float = 0,
    tds_deducted: float = 0,
):
    """Quick tax calculation without document upload (for testing)."""
    try:
        financial_data = {
            "gross_salary": gross_salary,
            "hra": hra,
            "special_allowance": 0,
            "lta": 0,
            "other_allowance": 0,
            "tds_deducted": tds_deducted,
            "deduction_80c": deduction_80c,
            "deduction_80ccd_1b": 0,
            "deduction_80d": deduction_80d,
            "deduction_80e": 0,
            "deduction_80g": 0,
            "deduction_80tta": 0,
            "home_loan_interest": 0,
            "hra_exemption": 0,
            "lta_exemption": 0,
            "stcg": 0,
            "ltcg": 0,
        }
        
        calculator = TaxCalculator()
        result = calculator.compare_regimes(financial_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ Run ============

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

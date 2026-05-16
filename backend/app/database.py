import os
import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).parent / "tax_calculator.db"
UPLOAD_DIR = Path(__file__).parent / "uploads"

# Create uploads directory if not exists
UPLOAD_DIR.mkdir(exist_ok=True)

def init_db():
    """Initialize SQLite database with required tables."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Sessions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            session_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'active',
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Documents table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            filename TEXT NOT NULL,
            doc_type TEXT,
            file_path TEXT NOT NULL,
            extracted_data TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (session_id) REFERENCES sessions(id)
        )
    ''')
    
    # Financial data table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS financial_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            gross_salary REAL DEFAULT 0,
            hra REAL DEFAULT 0,
            special_allowance REAL DEFAULT 0,
            lta REAL DEFAULT 0,
            other_allowance REAL DEFAULT 0,
            tds_deducted REAL DEFAULT 0,
            deduction_80c REAL DEFAULT 0,
            deduction_80ccd_1b REAL DEFAULT 0,
            deduction_80d REAL DEFAULT 0,
            deduction_80e REAL DEFAULT 0,
            deduction_80g REAL DEFAULT 0,
            deduction_80tta REAL DEFAULT 0,
            home_loan_interest REAL DEFAULT 0,
            hra_exemption REAL DEFAULT 0,
            lta_exemption REAL DEFAULT 0,
            stcg REAL DEFAULT 0,
            ltcg REAL DEFAULT 0,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (session_id) REFERENCES sessions(id)
        )
    ''')
    
    # Tax calculations table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tax_calculations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            old_regime_tax REAL DEFAULT 0,
            new_regime_tax REAL DEFAULT 0,
            recommended_regime TEXT,
            savings REAL DEFAULT 0,
            calculated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (session_id) REFERENCES sessions(id)
        )
    ''')
    
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print(f"Database initialized at {DATABASE_PATH}")

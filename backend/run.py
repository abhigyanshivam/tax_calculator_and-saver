#!/usr/bin/env python3
"""
Start the TaxSmart backend API
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

try:
    from app.main import app
    print("✅ App module loaded successfully")
except Exception as e:
    print(f"❌ Failed to import app: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting TaxSmart API on http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)

"""
Simple test script to verify the backend works
"""
import requests
import json

BASE_URL = "http://localhost:8000/api"

def test_health():
    """Test health check."""
    print("\n🔍 Testing health check...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.json()

def test_quick_calculate():
    """Test quick tax calculation."""
    print("\n🔍 Testing quick tax calculation...")
    
    params = {
        "gross_salary": 1200000,
        "hra": 300000,
        "deduction_80c": 150000,
        "deduction_80d": 50000,
        "tds_deducted": 80000,
    }
    
    response = requests.post(f"{BASE_URL}/test/quick-calculate", params=params)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print("\n📊 OLD REGIME:")
        print(f"  Gross Income: ₹{result['old_regime']['gross_income']:,.2f}")
        print(f"  Deductions: ₹{result['old_regime']['deductions']:,.2f}")
        print(f"  Taxable Income: ₹{result['old_regime']['taxable_income']:,.2f}")
        print(f"  Income Tax: ₹{result['old_regime']['income_tax']:,.2f}")
        print(f"  Total Tax: ₹{result['old_regime']['total_tax']:,.2f}")
        print(f"  Tax Payable: ₹{result['old_regime']['tax_payable']:,.2f}")
        
        print("\n📊 NEW REGIME:")
        print(f"  Gross Income: ₹{result['new_regime']['gross_income']:,.2f}")
        print(f"  Deductions: ₹{result['new_regime']['deductions']:,.2f}")
        print(f"  Taxable Income: ₹{result['new_regime']['taxable_income']:,.2f}")
        print(f"  Income Tax: ₹{result['new_regime']['income_tax']:,.2f}")
        print(f"  Total Tax: ₹{result['new_regime']['total_tax']:,.2f}")
        print(f"  Tax Payable: ₹{result['new_regime']['tax_payable']:,.2f}")
        
        print(f"\n💡 RECOMMENDATION: {result['recommended_regime'].upper()} Regime")
        print(f"   Potential Savings: ₹{result['potential_savings']:,.2f}")
    else:
        print(f"Error: {response.text}")

def test_session_flow():
    """Test complete session flow."""
    print("\n🔍 Testing session flow...")
    
    # Create session
    print("  1. Creating session...")
    response = requests.post(f"{BASE_URL}/session/create", params={"username": "test_user"})
    if response.status_code != 200:
        print(f"  ❌ Failed: {response.text}")
        return
    
    session_data = response.json()
    session_id = session_data["session_id"]
    print(f"  ✅ Session created: #{session_id}")
    
    # Get session
    print("  2. Getting session details...")
    response = requests.get(f"{BASE_URL}/session/{session_id}")
    if response.status_code == 200:
        print(f"  ✅ Session fetched")
    else:
        print(f"  ❌ Failed: {response.text}")

if __name__ == "__main__":
    print("=" * 60)
    print("🧪 TaxSmart India API - Backend Tests")
    print("=" * 60)
    
    try:
        health = test_health()
        
        if health.get("ollama_connected"):
            print("✅ Ollama connected!")
        else:
            print("⚠️  Ollama not connected. Document extraction will not work.")
            print("   Run: ollama serve")
        
        test_quick_calculate()
        test_session_flow()
        
        print("\n" + "=" * 60)
        print("✅ Basic tests completed!")
        print("=" * 60)
    
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API. Make sure the backend is running:")
        print("   cd backend && python3 -m uvicorn app.main:app --reload --port 8000")
    except Exception as e:
        print(f"❌ Test error: {e}")

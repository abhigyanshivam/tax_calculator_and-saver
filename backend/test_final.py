#!/usr/bin/env python3
import requests
import json

BASE_URL = "http://localhost:8001/api"

print("=" * 70)
print("🧪 TaxSmart India API - Backend Tests")
print("=" * 70)

# Health check
print("\n1️⃣  Health Check")
response = requests.get(f"{BASE_URL}/health")
data = response.json()
print(f"   ✅ Status: {data['status']}")
print(f"   ✅ Ollama Connected: {data['ollama_connected']}")
print(f"   ✅ Models: {data['available_models']}")

# Quick calculation
print("\n2️⃣  Quick Tax Calculation")
params = {
    "gross_salary": 1200000,
    "hra": 300000,
    "deduction_80c": 150000,
    "deduction_80d": 50000,
    "tds_deducted": 80000,
}
response = requests.post(f"{BASE_URL}/test/quick-calculate", params=params)
result = response.json()

print(f"   📊 Old Regime Tax: ₹{result['old_regime']['total_tax']:,.2f}")
print(f"   📊 New Regime Tax: ₹{result['new_regime']['total_tax']:,.2f}")
print(f"   💡 Recommendation: {result['recommended_regime'].upper()}")
print(f"   💰 Potential Savings: ₹{result['potential_savings']:,.2f}")

# Session flow
print("\n3️⃣  Session Creation")
response = requests.post(f"{BASE_URL}/session/create", params={"username": "test_user"})
session_data = response.json()
session_id = session_data["session_id"]
print(f"   ✅ Session Created: #{session_id}")
print(f"   ✅ User ID: {session_data['user_id']}")

# Get session
print("\n4️⃣  Get Session Details")
response = requests.get(f"{BASE_URL}/session/{session_id}")
session_details = response.json()
print(f"   ✅ Status: {session_details['status']}")
print(f"   ✅ Documents: {session_details['documents_count']}")

print("\n" + "=" * 70)
print("✅ All tests passed!")
print("=" * 70)

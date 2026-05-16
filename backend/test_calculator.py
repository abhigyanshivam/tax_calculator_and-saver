#!/usr/bin/env python3
"""
Simple test of the tax calculator
"""
from app.tax_calculator import TaxCalculator

# Test with sample data
financial_data = {
    "gross_salary": 1200000,
    "basic_pay": 600000,
    "hra": 300000,
    "special_allowance": 200000,
    "lta": 100000,
    "other_allowance": 0,
    "tds_deducted": 80000,
    "deduction_80c": 150000,
    "deduction_80ccd_1b": 50000,
    "deduction_80d": 50000,
    "deduction_80e": 0,
    "deduction_80g": 0,
    "deduction_80tta": 0,
    "home_loan_interest": 0,
    "hra_exemption": 0,
    "lta_exemption": 0,
    "stcg": 0,
    "ltcg": 0,
    "city_tier": "metro",
}

calculator = TaxCalculator()
result = calculator.compare_regimes(financial_data)

print("=" * 70)
print("💰 TAX CALCULATION TEST")
print("=" * 70)

print("\n📊 OLD REGIME:")
old = result["old_regime"]
print(f"  Gross Income:     ₹{old['gross_income']:>12,.2f}")
print(f"  Deductions:       ₹{old['deductions']:>12,.2f}")
print(f"  Taxable Income:   ₹{old['taxable_income']:>12,.2f}")
print(f"  Income Tax:       ₹{old['income_tax']:>12,.2f}")
print(f"  Surcharge:        ₹{old['surcharge']:>12,.2f}")
print(f"  Cess (4%):        ₹{old['cess']:>12,.2f}")
print(f"  Total Tax:        ₹{old['total_tax']:>12,.2f}")
print(f"  TDS Deducted:     ₹{old['tds_deducted']:>12,.2f}")
print(f"  Tax Payable:      ₹{old['tax_payable']:>12,.2f}")
print(f"  Effective Rate:   {(old['total_tax']/old['gross_income']*100):>11.2f}%")

print("\n📊 NEW REGIME:")
new = result["new_regime"]
print(f"  Gross Income:     ₹{new['gross_income']:>12,.2f}")
print(f"  Deductions:       ₹{new['deductions']:>12,.2f}")
print(f"  Taxable Income:   ₹{new['taxable_income']:>12,.2f}")
print(f"  Income Tax:       ₹{new['income_tax']:>12,.2f}")
print(f"  Surcharge:        ₹{new['surcharge']:>12,.2f}")
print(f"  Cess (4%):        ₹{new['cess']:>12,.2f}")
print(f"  Total Tax:        ₹{new['total_tax']:>12,.2f}")
print(f"  TDS Deducted:     ₹{new['tds_deducted']:>12,.2f}")
print(f"  Tax Payable:      ₹{new['tax_payable']:>12,.2f}")
print(f"  Effective Rate:   {(new['total_tax']/new['gross_income']*100):>11.2f}%")

print("\n" + "=" * 70)
print(f"💡 RECOMMENDATION: {result['recommended_regime'].upper()} REGIME")
print(f"   Potential Savings: ₹{result['potential_savings']:,.2f}")
print("=" * 70)

#!/usr/bin/env python3
import sys
sys.path.insert(0, '/Users/ashivam/Documents/tax_calculator_and-saver/backend')

from app.tax_calculator import TaxCalculator
print("✅ Tax calculator imports OK")

from app.document_processor import extract_text_from_document
print("✅ Document processor imports OK")

from app.database import init_db
print("✅ Database imports OK")

# Test a quick calculation
calc = TaxCalculator()
result = calc.compare_regimes({
    "gross_salary": 1000000,
    "hra": 0,
    "special_allowance": 0,
    "lta": 0,
    "other_allowance": 0,
    "tds_deducted": 50000,
    "deduction_80c": 100000,
    "deduction_80ccd_1b": 0,
    "deduction_80d": 0,
    "deduction_80e": 0,
    "deduction_80g": 0,
    "deduction_80tta": 0,
    "home_loan_interest": 0,
    "hra_exemption": 0,
    "lta_exemption": 0,
    "stcg": 0,
    "ltcg": 0,
})

print("\n✅ Old Regime Tax: ₹{:,.2f}".format(result["old_regime"]["total_tax"]))
print("✅ New Regime Tax: ₹{:,.2f}".format(result["new_regime"]["total_tax"]))
print("✅ Recommendation: {}".format(result["recommended_regime"].upper()))

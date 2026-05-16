"""
Tax calculation engine for India income tax (FY 2025-26)
Implements both Old Regime and New Regime calculations
"""

class TaxCalculator:
    """Calculate income tax for Indian salaried employees."""
    
    # FY 2025-26 tax slabs
    OLD_REGIME_SLABS = [
        (250000, 0.0),
        (500000, 0.05),
        (1000000, 0.20),
        (1200000, 0.30),
        (1500000, 0.30),
        (float('inf'), 0.30)
    ]
    
    NEW_REGIME_SLABS = [
        (300000, 0.0),
        (700000, 0.05),
        (1000000, 0.10),
        (1200000, 0.15),
        (1500000, 0.20),
        (float('inf'), 0.30)
    ]
    
    STANDARD_DEDUCTION_OLD = 50000
    STANDARD_DEDUCTION_NEW = 75000
    
    # Deduction limits
    LIMITS = {
        "80c": 150000,
        "80ccd_1b": 50000,
        "80d": 100000,  # 50000 self + 50000 parents
        "80e": float('inf'),  # No limit (8 years)
        "80g": float('inf'),
        "80tta": 10000,
    }
    
    HEALTH_EDUCATION_CESS = 0.04
    
    # Surcharge rates (simplified)
    SURCHARGE_SLABS = [
        (5000000, 0.0),
        (10000000, 0.10),
        (20000000, 0.15),
        (50000000, 0.25),
        (float('inf'), 0.37)
    ]
    
    def __init__(self):
        pass
    
    def calculate_hra_exemption(self, hra_received: float, basic_pay: float, city_tier: str = "metro") -> float:
        """
        Calculate HRA exemption under Section 10(13A).
        Exemption = Minimum of:
        1. HRA received
        2. 50% of salary (metro) / 40% (non-metro)
        3. Rent paid - 10% of salary
        """
        salary = basic_pay
        
        # Metro: 50%, Non-metro: 40%
        percentage = 0.50 if city_tier.lower() == "metro" else 0.40
        percentage_limit = percentage * salary
        
        # For simplicity, exemption = min(HRA received, percentage limit)
        exemption = min(hra_received, percentage_limit)
        return exemption
    
    def calculate_lta_exemption(self, lta_received: float) -> float:
        """LTA exemption - simplified (actual calculation complex)."""
        # Typically: 2 trips in 4 years, economy class
        # For MVP, assume entire LTA is exempted if justified
        return min(lta_received, lta_received)  # Placeholder
    
    def calculate_taxable_income_old_regime(self, financial_data: dict) -> tuple:
        """
        Calculate taxable income under Old Regime.
        Returns: (gross_income, total_deductions, taxable_income)
        """
        # Salary components
        gross_salary = (
            financial_data.get("gross_salary", 0) or
            financial_data.get("basic_pay", 0)
        )
        
        # Calculate HRA exemption
        hra_received = financial_data.get("hra", 0)
        hra_exemption = self.calculate_hra_exemption(
            hra_received, 
            financial_data.get("basic_pay", gross_salary * 0.4),
            financial_data.get("city_tier", "metro")
        )
        
        # LTA exemption
        lta_received = financial_data.get("lta", 0)
        lta_exemption = self.calculate_lta_exemption(lta_received)
        
        # Other allowances (usually taxable)
        taxable_allowances = financial_data.get("special_allowance", 0) + financial_data.get("other_allowance", 0)
        
        # Gross total income
        gross_total_income = gross_salary - hra_exemption - lta_exemption + taxable_allowances
        
        # Add capital gains
        stcg = financial_data.get("stcg", 0)
        ltcg = financial_data.get("ltcg", 0)
        gross_total_income += stcg + ltcg
        
        # Deductions
        deductions = (
            min(financial_data.get("deduction_80c", 0), self.LIMITS["80c"]) +
            min(financial_data.get("deduction_80ccd_1b", 0), self.LIMITS["80ccd_1b"]) +
            min(financial_data.get("deduction_80d", 0), self.LIMITS["80d"]) +
            min(financial_data.get("deduction_80e", 0), self.LIMITS["80e"]) +
            min(financial_data.get("deduction_80g", 0), self.LIMITS["80g"]) +
            min(financial_data.get("deduction_80tta", 0), self.LIMITS["80tta"]) +
            min(financial_data.get("home_loan_interest", 0), 200000)  # Section 24(b)
        )
        
        deductions += self.STANDARD_DEDUCTION_OLD
        
        taxable_income = max(0, gross_total_income - deductions)
        
        return gross_total_income, deductions, taxable_income
    
    def calculate_taxable_income_new_regime(self, financial_data: dict) -> tuple:
        """
        Calculate taxable income under New Regime.
        Returns: (gross_income, total_deductions, taxable_income)
        """
        # Gross salary
        gross_salary = (
            financial_data.get("gross_salary", 0) or
            financial_data.get("basic_pay", 0)
        )
        
        # In new regime, HRA is NOT exempted (it's already salary)
        # So gross income is straightforward
        gross_total_income = gross_salary + financial_data.get("special_allowance", 0) + financial_data.get("other_allowance", 0)
        
        # Add capital gains (they apply same in new regime)
        stcg = financial_data.get("stcg", 0)
        ltcg = financial_data.get("ltcg", 0)
        gross_total_income += stcg + ltcg
        
        # New regime: Only standard deduction (₹75,000) + Employer NPS (80CCD(2))
        employer_nps = financial_data.get("employer_nps_contribution", 0)
        deductions = self.STANDARD_DEDUCTION_NEW + employer_nps
        
        taxable_income = max(0, gross_total_income - deductions)
        
        return gross_total_income, deductions, taxable_income
    
    def calculate_income_tax_on_slab(self, taxable_income: float, slabs: list) -> float:
        """Calculate tax based on income slabs."""
        tax = 0
        previous_limit = 0
        
        for limit, rate in slabs:
            if taxable_income <= previous_limit:
                break
            
            taxable_in_bracket = min(taxable_income, limit) - previous_limit
            tax += taxable_in_bracket * rate
            previous_limit = limit
        
        return tax
    
    def calculate_surcharge(self, tax: float, taxable_income: float) -> float:
        """Calculate surcharge based on income level."""
        surcharge_rate = 0
        
        for limit, rate in self.SURCHARGE_SLABS:
            if taxable_income <= limit:
                surcharge_rate = rate
                break
        
        # Surcharge applied only if tax > certain threshold (simplified)
        if taxable_income > 5000000 and tax > 0:
            surcharge = tax * surcharge_rate
        else:
            surcharge = 0
        
        return surcharge
    
    def calculate_total_tax_old_regime(self, financial_data: dict) -> dict:
        """Calculate total tax liability under Old Regime."""
        gross_income, deductions, taxable_income = self.calculate_taxable_income_old_regime(financial_data)
        
        # Income tax on slab
        income_tax = self.calculate_income_tax_on_slab(taxable_income, self.OLD_REGIME_SLABS)
        
        # Surcharge
        surcharge = self.calculate_surcharge(income_tax, taxable_income)
        
        # Health & Education Cess
        total_before_cess = income_tax + surcharge
        cess = total_before_cess * self.HEALTH_EDUCATION_CESS
        
        total_tax = total_before_cess + cess
        
        # Subtract TDS already deducted
        tds_deducted = financial_data.get("tds_deducted", 0)
        tax_payable = max(0, total_tax - tds_deducted)
        refund_due = max(0, tds_deducted - total_tax)
        
        return {
            "gross_income": gross_income,
            "deductions": deductions,
            "taxable_income": taxable_income,
            "income_tax": income_tax,
            "surcharge": surcharge,
            "cess": cess,
            "total_tax": total_tax,
            "tds_deducted": tds_deducted,
            "tax_payable": tax_payable,
            "refund_due": refund_due,
        }
    
    def calculate_total_tax_new_regime(self, financial_data: dict) -> dict:
        """Calculate total tax liability under New Regime."""
        gross_income, deductions, taxable_income = self.calculate_taxable_income_new_regime(financial_data)
        
        # Income tax on slab
        income_tax = self.calculate_income_tax_on_slab(taxable_income, self.NEW_REGIME_SLABS)
        
        # Rebate u/s 87A: Zero tax if income up to ₹7L
        if taxable_income <= 700000:
            income_tax = 0
        
        # Surcharge
        surcharge = self.calculate_surcharge(income_tax, taxable_income)
        
        # Health & Education Cess
        total_before_cess = income_tax + surcharge
        cess = total_before_cess * self.HEALTH_EDUCATION_CESS
        
        total_tax = total_before_cess + cess
        
        # Subtract TDS
        tds_deducted = financial_data.get("tds_deducted", 0)
        tax_payable = max(0, total_tax - tds_deducted)
        refund_due = max(0, tds_deducted - total_tax)
        
        return {
            "gross_income": gross_income,
            "deductions": deductions,
            "taxable_income": taxable_income,
            "income_tax": income_tax,
            "surcharge": surcharge,
            "cess": cess,
            "total_tax": total_tax,
            "tds_deducted": tds_deducted,
            "tax_payable": tax_payable,
            "refund_due": refund_due,
        }
    
    def compare_regimes(self, financial_data: dict) -> dict:
        """Compare Old vs New regime and recommend."""
        old_regime = self.calculate_total_tax_old_regime(financial_data)
        new_regime = self.calculate_total_tax_new_regime(financial_data)
        
        # Determine recommendation
        if old_regime["total_tax"] < new_regime["total_tax"]:
            recommended = "old"
            savings = new_regime["total_tax"] - old_regime["total_tax"]
        else:
            recommended = "new"
            savings = old_regime["total_tax"] - new_regime["total_tax"]
        
        return {
            "old_regime": old_regime,
            "new_regime": new_regime,
            "recommended_regime": recommended,
            "potential_savings": savings,
            "effective_tax_rate_old": (old_regime["total_tax"] / old_regime["gross_income"] * 100) if old_regime["gross_income"] > 0 else 0,
            "effective_tax_rate_new": (new_regime["total_tax"] / new_regime["gross_income"] * 100) if new_regime["gross_income"] > 0 else 0,
        }

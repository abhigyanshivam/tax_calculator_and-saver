"""
PDF Report generation
"""
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image as RLImage
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from datetime import datetime
import io

def format_currency(value: float) -> str:
    """Format value as Indian currency."""
    return f"₹{value:,.2f}"

def generate_tax_report(financial_data: dict, tax_comparison: dict, session_id: int) -> bytes:
    """
    Generate a comprehensive PDF report.
    
    Args:
        financial_data: Dictionary with extracted financial info
        tax_comparison: Result from TaxCalculator.compare_regimes()
        session_id: Session ID for reference
    
    Returns:
        PDF bytes
    """
    
    # Create PDF in memory
    pdf_buffer = io.BytesIO()
    doc = SimpleDocTemplate(pdf_buffer, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a472a'),
        spaceAfter=12,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#2d5a3d'),
        spaceAfter=8,
        spaceBefore=8,
        fontName='Helvetica-Bold'
    )
    
    normal_style = styles['Normal']
    normal_style.fontSize = 10
    
    # Build document
    elements = []
    
    # Header
    elements.append(Paragraph("🇮🇳 TaxSmart India", title_style))
    elements.append(Paragraph("Tax Calculation Report", styles['Heading2']))
    elements.append(Spacer(1, 0.2*inch))
    
    # Report info
    info_data = [
        ["Report Generated:", datetime.now().strftime("%d-%b-%Y %H:%M")],
        ["Session ID:", f"#{session_id}"],
        ["FY:", "2025-26 (Old & New Regime)"],
    ]
    info_table = Table(info_data, colWidths=[2*inch, 4*inch])
    info_table.setStyle(TableStyle([
        ('FONT', (0, 0), (-1, -1), 'Helvetica', 9),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#666666')),
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
    ]))
    elements.append(info_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Financial Summary
    elements.append(Paragraph("1. Financial Summary", heading_style))
    
    old_regime = tax_comparison.get("old_regime", {})
    gross = old_regime.get("gross_income", 0)
    
    summary_data = [
        ["Gross Income:", format_currency(gross)],
        ["TDS Deducted:", format_currency(financial_data.get("tds_deducted", 0))],
        ["Total Deductions (Old Regime):", format_currency(old_regime.get("deductions", 0))],
        ["Taxable Income (Old Regime):", format_currency(old_regime.get("taxable_income", 0))],
    ]
    summary_table = Table(summary_data, colWidths=[3*inch, 3*inch])
    summary_table.setStyle(TableStyle([
        ('FONT', (0, 0), (-1, -1), 'Helvetica', 10),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')]),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # Tax Comparison
    elements.append(Paragraph("2. Old Regime vs New Regime", heading_style))
    
    comparison_data = [
        ["Metric", "Old Regime", "New Regime"],
        ["Taxable Income", format_currency(old_regime.get("taxable_income", 0)), 
         format_currency(tax_comparison.get("new_regime", {}).get("taxable_income", 0))],
        ["Income Tax", format_currency(old_regime.get("income_tax", 0)), 
         format_currency(tax_comparison.get("new_regime", {}).get("income_tax", 0))],
        ["Surcharge", format_currency(old_regime.get("surcharge", 0)), 
         format_currency(tax_comparison.get("new_regime", {}).get("surcharge", 0))],
        ["Cess (4%)", format_currency(old_regime.get("cess", 0)), 
         format_currency(tax_comparison.get("new_regime", {}).get("cess", 0))],
        ["Total Tax", format_currency(old_regime.get("total_tax", 0)), 
         format_currency(tax_comparison.get("new_regime", {}).get("total_tax", 0))],
        ["Tax Payable/(Refund)", format_currency(old_regime.get("tax_payable", 0)), 
         format_currency(tax_comparison.get("new_regime", {}).get("tax_payable", 0))],
        ["Effective Tax Rate", f"{tax_comparison.get('effective_tax_rate_old', 0):.2f}%", 
         f"{tax_comparison.get('effective_tax_rate_new', 0):.2f}%"],
    ]
    
    comparison_table = Table(comparison_data, colWidths=[2.2*inch, 1.9*inch, 1.9*inch])
    comparison_table.setStyle(TableStyle([
        ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 10),
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2d5a3d')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('FONT', (0, 1), (-1, -1), 'Helvetica', 9),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')]),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(comparison_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # Recommendation
    recommended = tax_comparison.get("recommended_regime", "old").upper()
    savings = tax_comparison.get("potential_savings", 0)
    
    rec_text = f"""
    <b>RECOMMENDATION: {recommended} REGIME</b><br/>
    <br/>
    By choosing the <b>{recommended} Regime</b>, you can save <b>{format_currency(savings)}</b> in taxes 
    compared to the other regime. This recommendation is based on your income, deductions, and tax profile 
    for FY 2025-26.
    """
    
    rec_style = ParagraphStyle(
        'Recommendation',
        parent=normal_style,
        fontSize=10,
        textColor=colors.HexColor('#2d5a3d'),
        backColor=colors.HexColor('#e8f5e9'),
        borderPadding=10,
        spaceAfter=10,
    )
    elements.append(Paragraph(rec_text, rec_style))
    elements.append(Spacer(1, 0.2*inch))
    
    # Deduction Utilization
    elements.append(Paragraph("3. Deduction Utilization (Old Regime)", heading_style))
    
    deduction_data = [
        ["Section", "Utilized", "Limit", "Status"],
        ["80C", format_currency(financial_data.get("deduction_80c", 0)), format_currency(150000), "✓"],
        ["80CCD(1B)", format_currency(financial_data.get("deduction_80ccd_1b", 0)), format_currency(50000), "✓"],
        ["80D", format_currency(financial_data.get("deduction_80d", 0)), format_currency(100000), "✓"],
        ["80E", format_currency(financial_data.get("deduction_80e", 0)), "No Limit", "✓"],
    ]
    
    ded_table = Table(deduction_data, colWidths=[1.5*inch, 1.5*inch, 1.5*inch, 1*inch])
    ded_table.setStyle(TableStyle([
        ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 9),
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2d5a3d')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONT', (0, 1), (-1, -1), 'Helvetica', 9),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('ALIGN', (3, 0), (3, -1), 'CENTER'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')]),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    elements.append(ded_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Disclaimer
    disclaimer_style = ParagraphStyle(
        'Disclaimer',
        parent=normal_style,
        fontSize=8,
        textColor=colors.grey,
        alignment=TA_LEFT,
    )
    disclaimer = """
    <b>Disclaimer:</b> This report is generated for informational purposes only. It is not a substitute for 
    professional tax advice. Please consult with a Chartered Accountant (CA) before making any tax planning decisions. 
    TaxSmart India assumes no liability for the accuracy of calculations or recommendations.
    """
    elements.append(Paragraph(disclaimer, disclaimer_style))
    
    # Build PDF
    doc.build(elements)
    pdf_buffer.seek(0)
    return pdf_buffer.getvalue()

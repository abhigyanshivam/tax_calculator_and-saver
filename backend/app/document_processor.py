"""
Document processing: PDF/Image extraction
"""
import PyPDF2
from pathlib import Path
from PIL import Image
import io

try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False

def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from PDF file."""
    text = ""
    try:
        with open(file_path, 'rb') as pdf_file:
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
    except Exception as e:
        print(f"Error extracting text from PDF: {e}")
    return text

def extract_text_from_image(file_path: str) -> str:
    """Extract text from image using OCR."""
    text = ""
    try:
        image = Image.open(file_path)
        # Check if tesseract is installed, fallback to basic extraction
        if TESSERACT_AVAILABLE:
            text = pytesseract.image_to_string(image)
        else:
            text = "(OCR not available - install Tesseract with: brew install tesseract)"
    except Exception as e:
        print(f"Error extracting text from image: {e}")
    return text

def extract_text_from_document(file_path: str) -> tuple:
    """
    Extract text from document (PDF or image).
    Returns: (text, is_text_only)
    """
    file_path = Path(file_path)
    suffix = file_path.suffix.lower()
    
    if suffix == ".pdf":
        text = extract_text_from_pdf(file_path)
        return text, True
    elif suffix in [".png", ".jpg", ".jpeg", ".bmp", ".tiff"]:
        text = extract_text_from_image(file_path)
        return text, False
    else:
        return "", True

def classify_document(text: str) -> str:
    """
    Classify document type based on content.
    Returns: document_type (form16, salary_slip, investment_proof, bank_statement, capital_gains, other)
    """
    text_lower = text.lower()
    
    # Form 16 indicators
    if "form 16" in text_lower or "part a" in text_lower or "part b" in text_lower:
        if "income tax" in text_lower and ("employer" in text_lower or "tds" in text_lower):
            return "form16"
    
    # Salary slip indicators
    if any(keyword in text_lower for keyword in ["salary", "payslip", "pay slip", "basic pay", "hra", "net pay"]):
        if any(keyword in text_lower for keyword in ["month", "period", "deduction"]):
            return "salary_slip"
    
    # Investment proof indicators
    if any(keyword in text_lower for keyword in ["elss", "ppf", "lic", "nps", "mutual fund", "investment"]):
        if any(keyword in text_lower for keyword in ["certificate", "proof", "receipt"]):
            return "investment_proof"
    
    # Bank statement indicators
    if any(keyword in text_lower for keyword in ["bank statement", "account statement", "transaction"]):
        return "bank_statement"
    
    # Capital gains indicators
    if any(keyword in text_lower for keyword in ["capital gains", "stcg", "ltcg", "stock", "equity", "gains"]):
        return "capital_gains"
    
    return "other"

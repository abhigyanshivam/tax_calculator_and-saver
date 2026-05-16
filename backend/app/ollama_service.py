import requests
import json
from typing import Dict, Any
import time

OLLAMA_API_URL = "http://localhost:11434/api"
GEMMA_MODEL = "gemma4:e4b"

def check_ollama_connection() -> bool:
    """Check if Ollama is running and accessible."""
    try:
        response = requests.get(f"{OLLAMA_API_URL}/tags", timeout=5)
        return response.status_code == 200
    except Exception as e:
        print(f"Ollama connection error: {e}")
        return False

def extract_from_text(text: str, doc_type: str) -> Dict[str, Any]:
    """
    Use Gemma4 via Ollama to extract financial data from text.
    
    Args:
        text: Extracted text from document
        doc_type: Type of document (form16, salary_slip, investment_proof, etc.)
    
    Returns:
        Dictionary with extracted financial data
    """
    
    if not check_ollama_connection():
        return {"error": "Ollama not running. Please start Ollama: ollama serve"}
    
    # Tailored prompts for different document types
    prompts = {
        "form16": """Extract financial information from this Form 16 document. 
        Return ONLY a JSON object with these fields (use 0 if not found):
        {
            "gross_salary": number,
            "hra": number,
            "special_allowance": number,
            "lta": number,
            "tds_deducted": number,
            "employer_pan": string,
            "financial_year": string
        }
        
        Document text:
        """ + text,
        
        "salary_slip": """Extract financial information from this salary slip.
        Return ONLY a JSON object with these fields (use 0 if not found):
        {
            "basic_pay": number,
            "hra": number,
            "special_allowance": number,
            "lta": number,
            "pf_deduction": number,
            "income_tax": number,
            "net_pay": number,
            "month_year": string
        }
        
        Document text:
        """ + text,
        
        "investment_proof": """Extract investment proof information.
        Return ONLY a JSON object with these fields (use 0 if not found):
        {
            "investment_type": string,
            "amount": number,
            "date": string,
            "institution": string
        }
        
        Document text:
        """ + text,
    }
    
    prompt = prompts.get(doc_type, f"Extract all financial data from this document:\n{text}")
    
    try:
        print(f"[Gemma] Extracting from {doc_type}...")
        response = requests.post(
            f"{OLLAMA_API_URL}/generate",
            json={
                "model": GEMMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "temperature": 0.3,
            },
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            response_text = result.get("response", "").strip()
            
            # Try to parse JSON from response
            try:
                # Find JSON in response (sometimes model adds text before/after)
                start_idx = response_text.find("{")
                end_idx = response_text.rfind("}") + 1
                if start_idx >= 0 and end_idx > start_idx:
                    json_str = response_text[start_idx:end_idx]
                    extracted = json.loads(json_str)
                    return extracted
                else:
                    return {"error": "No JSON found in response", "raw_response": response_text}
            except json.JSONDecodeError as e:
                return {"error": f"JSON parse error: {str(e)}", "raw_response": response_text}
        else:
            return {"error": f"Ollama API error: {response.status_code}"}
    
    except requests.exceptions.Timeout:
        return {"error": "Ollama request timeout. Try again or use a smaller document."}
    except Exception as e:
        return {"error": f"Extraction error: {str(e)}"}

def get_available_models() -> list:
    """Get list of available models in Ollama."""
    try:
        response = requests.get(f"{OLLAMA_API_URL}/tags", timeout=5)
        if response.status_code == 200:
            data = response.json()
            return [model["name"] for model in data.get("models", [])]
    except Exception as e:
        print(f"Error fetching models: {e}")
    return []

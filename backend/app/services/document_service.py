import re
from pathlib import Path
from pypdf import PdfReader

def extract_text(path: str) -> str:
    p = Path(path)
    if p.suffix.lower() == ".pdf":
        try:
            import pdfplumber
            with pdfplumber.open(path) as pdf:
                return "\n".join(page.extract_text() or "" for page in pdf.pages)
        except Exception:
            try:
                reader = PdfReader(path)
                return "\n".join(page.extract_text() or "" for page in reader.pages)
            except Exception:
                return ""
    if p.suffix.lower() in {".txt", ".md", ".csv"}:
        return p.read_text(encoding="utf-8", errors="ignore")
    return ""

def extract_fields(text: str, existing: dict | None = None) -> dict:
    data = dict(existing or {})
    patterns = {
        "policy_number": r"(?:policy\s*(?:no|number|#)?)\s*[:#-]?\s*([A-Z0-9/-]{5,})",
        "patient_name": r"(?:patient\s*name|name of patient)\s*[:\-]\s*([A-Za-z .]{3,})",
        "diagnosis": r"(?:diagnosis|provisional diagnosis)\s*[:\-]\s*([A-Za-z ,()/-]{3,})",
        "total_bill": r"(?:grand total|total bill|net amount|total amount)\s*[:₹ ]*([0-9,]+(?:\.\d{1,2})?)",
    }
    for key, pattern in patterns.items():
        match = re.search(pattern, text, re.I)
        if match and key not in data:
            value = match.group(1).strip().rstrip(".,")
            data[key] = float(value.replace(",", "")) if key == "total_bill" else value
    # Capture common line-item patterns: description followed by amount.
    items = []
    for line in text.splitlines():
        m = re.match(r"\s*([A-Za-z][A-Za-z /()-]{2,40})\s+(?:₹\s*)?([0-9,]+(?:\.\d{1,2})?)\s*$", line)
        if m:
            items.append({"description": m.group(1).strip(), "amount": float(m.group(2).replace(",", ""))})
    if items: data["line_items"] = items
    return data

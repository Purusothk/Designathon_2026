from collections import Counter

REFERENCE_PRICES = {"cbc": 500, "ecg": 700, "xray": 1200, "ultrasound": 1800, "room rent": 5000, "consultation": 800}

def audit_billing(extracted, documents):
    findings = []
    items = extracted.get("line_items", []) or []
    seen = Counter()
    for item in items:
        desc = str(item.get("description","")).strip().lower()
        amount = float(item.get("amount",0) or 0)
        key = (desc, amount)
        seen[key] += 1
        ref = next((v for k,v in REFERENCE_PRICES.items() if k in desc), None)
        if ref and amount > ref * 2.5:
            findings.append({"category":"billing","severity":"warning","code":"PRICE_OUTLIER","message":f"{item.get('description')} charge ₹{amount:,.0f} is above the demo reference threshold (₹{ref*2.5:,.0f})."})
    for (desc, amount), count in seen.items():
        if count > 1:
            findings.append({"category":"billing","severity":"warning","code":"POSSIBLE_DUPLICATE_LINE","message":f"Repeated line item '{desc}' with amount ₹{amount:,.0f} appears {count} times."})
    names = [d.document_type for d in documents]
    if not any(x in names for x in ("bill","hospital_bill")):
        findings.append({"category":"documents","severity":"critical","code":"MISSING_BILL","message":"Hospital bill is missing."})
    if not any(x in names for x in ("discharge_summary","discharge")):
        findings.append({"category":"documents","severity":"critical","code":"MISSING_DISCHARGE_SUMMARY","message":"Discharge summary is missing."})
    if not any(x in names for x in ("policy","policy_document")):
        findings.append({"category":"documents","severity":"warning","code":"MISSING_POLICY_COPY","message":"Policy copy is missing; coverage evidence may be incomplete."})
    if not findings:
        findings.append({"category":"billing","severity":"info","code":"NO_BILLING_ANOMALY","message":"No configured billing anomaly detected."})
    return findings

import json
from app.services.llm import json_completion
from app.core.config import settings

def generate_claim_insights(claim, extracted: dict, findings: list, route: str):
    payload={"claim":{"patient":claim.patient_name,"diagnosis":claim.diagnosis,"procedure":claim.procedure,"sum_insured":claim.sum_insured,"total_bill":claim.total_bill},"extracted_fields":extracted,"rule_engine_findings":findings,"routing":route}
    result=json_completion("You are a health insurance claims operations copilot. Explain only supplied facts. The deterministic rule engine is authoritative. Return JSON keys executive_summary, key_insights, reviewer_checks, patient_explanation, limitations.",json.dumps(payload,default=str),1000)
    if result:
        result.update({"ai_provider":settings.llm_provider,"ai_model":settings.llm_model if settings.llm_provider=="anthropic" else settings.openai_model,"ai_used":True})
        return result
    critical=[f["message"] for f in findings if f.get("severity")=="critical"]
    warnings=[f["message"] for f in findings if f.get("severity")=="warning"]
    return {"executive_summary":"The claim needs human review before a final disposition." if route=="human_review" else "No configured exception was found; reviewer confirmation is still required.","key_insights":critical+warnings or ["No configured exception was detected by demo rules."],"reviewer_checks":["Verify source documents and policy schedule.","Confirm applicable endorsements and clinical evidence."],"patient_explanation":f"Your claim is being assessed. {len(critical)} critical and {len(warnings)} warning finding(s) were identified.","limitations":["LLM fallback is active; configure an API key for generated explanations.","Policy outcomes require authorized insurer review."],"ai_provider":"Rule-based fallback","ai_model":None,"ai_used":False}

def extract_claim_fields_with_ai(text: str, existing: dict):
    if not text.strip(): return existing,{"ai_used":False,"method":"No extractable text"}
    prompt="Extract only facts in this claim packet. Return JSON with patient_name, policy_number, diagnosis, procedure, admission_date, discharge_date, total_bill, room_rent_per_day, line_items. Unknown values must be null."
    result=json_completion("You extract insurance claim data. Never infer missing values. "+prompt,text[:18000],900)
    if result:
        merged=dict(existing)
        for k,v in result.items():
            if v is not None and v!="": merged[k]=v
        return merged,{"ai_used":True,"method":settings.llm_provider+" structured extraction","model":settings.llm_model}
    return existing,{"ai_used":False,"method":"Heuristic extraction fallback"}

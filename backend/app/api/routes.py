import os, uuid, shutil
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Header
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Claim, ClaimDocument
from app.schemas import ClaimCreate, ReviewRequest
from app.repositories import ClaimRepository
from app.services.document_service import extract_text, extract_fields
from app.services.coverage_service import evaluate_coverage
from app.services.billing_service import audit_billing
from app.services.decision_service import calculate_decision
from app.services.workflow_service import apply_analysis_state, apply_review
from app.services.ai_service import generate_claim_insights, extract_claim_fields_with_ai
from app.core.config import settings

router = APIRouter(prefix="/api/v1", tags=["Claims"])

def serialize(c):
    return {"id":c.id,"patient_name":c.patient_name,"policy_number":c.policy_number,"hospital":c.hospital,
    "diagnosis":c.diagnosis,"procedure":c.procedure,"admission_date":c.admission_date,"discharge_date":c.discharge_date,
    "sum_insured":c.sum_insured,"total_bill":c.total_bill,"status":c.status,"owner":c.owner,
    "pending_action":c.pending_action,"delay_reason":c.delay_reason,"confidence":c.confidence,
    "findings":c.findings or [],"extracted":c.extracted or {},"ai_insights":c.ai_insights or {},
    "documents":[{"id":d.id,"filename":d.filename,"document_type":d.document_type} for d in c.documents],
    "workflow":(c.extracted or {}).get("workflow", {})}

def get_claim(repo, claim_id):
    c = repo.get(claim_id)
    if not c: raise HTTPException(404, "Claim not found")
    return c

@router.get("/claims")
def list_claims(db: Session = Depends(get_db)):
    return [serialize(c) for c in ClaimRepository(db).list()]

@router.post("/claims")
def create_claim(payload: ClaimCreate, db: Session = Depends(get_db), x_role: str = Header(default="")):
    if x_role.lower() not in ("hospital", "admin"):
        raise HTTPException(403, "Only Hospital Coordinator or Administrator can create claims.")
    repo = ClaimRepository(db)
    c = Claim(id=str(uuid.uuid4()), **payload.model_dump())
    repo.add(c)
    repo.audit(c.id, "Hospital User", "CLAIM_CREATED", {"patient":c.patient_name})
    return serialize(c)

@router.get("/claims/{claim_id}")
def claim_detail(claim_id: str, db: Session = Depends(get_db)):
    return serialize(get_claim(ClaimRepository(db), claim_id))

@router.post("/claims/{claim_id}/documents")
async def upload_document(claim_id: str, file: UploadFile = File(...), document_type: str = "other",
                          db: Session = Depends(get_db), x_role: str = Header(default="")):
    if x_role.lower() not in ("hospital", "admin"):
        raise HTTPException(403, "Only Hospital Coordinator or Administrator can upload documents.")
    repo = ClaimRepository(db); c = get_claim(repo, claim_id)
    allowed = {".pdf",".txt",".md",".csv"}
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in allowed: raise HTTPException(400, "Only PDF, TXT, MD and CSV files are supported in this demo.")
    content = await file.read()
    if len(content) > settings.max_upload_mb * 1024 * 1024: raise HTTPException(413, "File exceeds upload limit.")
    folder = Path(settings.upload_dir) / claim_id
    folder.mkdir(parents=True, exist_ok=True)
    safe_name = f"{uuid.uuid4().hex}_{Path(file.filename).name}"
    dest = folder / safe_name
    dest.write_bytes(content)
    text = extract_text(str(dest))
    doc = ClaimDocument(claim_id=claim_id, filename=file.filename, document_type=document_type,
                        storage_path=str(dest), extracted_text=text)
    repo.add_document(doc)
    repo.audit(c.id, "Hospital User", "DOCUMENT_UPLOADED", {"filename":file.filename,"type":document_type})
    return {"message":"Document uploaded","document":{"filename":file.filename,"document_type":document_type,"characters_extracted":len(text)}}

@router.post("/claims/{claim_id}/analyze")
def analyze_claim(claim_id: str, db: Session = Depends(get_db), x_role: str = Header(default="")):
    if x_role.lower() not in ("hospital", "admin"):
        raise HTTPException(403, "Only Hospital Coordinator or Administrator can initiate analysis.")
    repo = ClaimRepository(db); c = get_claim(repo, claim_id)
    combined = "\\n".join(d.extracted_text for d in c.documents)
    extracted = extract_fields(combined, c.extracted or {})
    extracted, extraction_meta = extract_claim_fields_with_ai(combined, extracted)
    c.patient_name = extracted.get("patient_name", c.patient_name)
    c.policy_number = extracted.get("policy_number", c.policy_number)
    c.diagnosis = extracted.get("diagnosis", c.diagnosis)
    if "total_bill" in extracted: c.total_bill = float(extracted["total_bill"])
    coverage = evaluate_coverage(c, extracted)
    billing = audit_billing(extracted, c.documents)
    findings = coverage + billing
    confidence, route = calculate_decision(findings, extracted)
    c.extracted, c.findings, c.confidence = extracted, findings, confidence
    c.ai_insights = generate_claim_insights(c, extracted, findings, route)
    c.ai_insights["extraction"] = extraction_meta
    apply_analysis_state(c, route, findings)
    repo.save(c)
    repo.audit(c.id, "AI Claims Copilot", "CLAIM_ANALYZED", {"confidence":confidence,"route":route,"finding_count":len(findings)})
    return serialize(c)

@router.get("/claims/{claim_id}/ai-insights")
def ai_insights(claim_id: str, db: Session = Depends(get_db)):
    c = get_claim(ClaimRepository(db), claim_id)
    return c.ai_insights or {"message": "Run claim analysis to generate AI insights."}

@router.get("/claims/{claim_id}/tracker")
def tracker(claim_id: str, db: Session = Depends(get_db)):
    c = get_claim(ClaimRepository(db), claim_id)
    return {"claim_id":c.id,"status":c.status,"current_owner":c.owner,"pending_action":c.pending_action,
            "delay_reason":c.delay_reason,"last_updated":c.updated_at}

@router.get("/claims/{claim_id}/patient-summary")
def patient_summary(claim_id: str, db: Session = Depends(get_db)):
    c = get_claim(ClaimRepository(db), claim_id)
    messages = []
    for f in c.findings or []:
        if f["severity"] in ("critical","warning"): messages.append(f["message"])
    return {"claim_id":c.id,"status":c.status,"message":f"Your claim is currently '{c.status}'. {c.pending_action}.",
            "items_to_resolve":messages,"current_owner":c.owner}

@router.get("/claims/{claim_id}/audit")
def audit(claim_id: str, db: Session = Depends(get_db)):
    c = get_claim(ClaimRepository(db), claim_id)
    return [{"actor":a.actor,"action":a.action,"details":a.details,"created_at":a.created_at} for a in sorted(c.audits,key=lambda x:x.created_at)]

@router.post("/claims/{claim_id}/review")
def review(claim_id: str, payload: ReviewRequest, db: Session = Depends(get_db), x_role: str = Header(default="")):
    if x_role.lower() not in ("reviewer","admin"): raise HTTPException(403, "Reviewer role required.")
    repo = ClaimRepository(db); c = get_claim(repo, claim_id)
    try: apply_review(c, payload.action, payload.comment)
    except ValueError as e: raise HTTPException(400, str(e))
    repo.save(c)
    repo.audit(c.id, "Insurance Reviewer", f"REVIEW_{payload.action.upper()}", {"comment":payload.comment,"new_status":c.status})
    return serialize(c)


# Cashless workflow state is stored in Claim.extracted JSON to avoid destructive schema migration.
def _workflow(claim):
    extracted = dict(claim.extracted or {})
    wf = dict(extracted.get("workflow") or {})
    wf.setdefault("preauthorization", {"status":"Not submitted","requested_amount":0,"approved_amount":0,"comment":""})
    wf.setdefault("discharge", {"status":"Not submitted","final_bill_amount":0,"comment":""})
    wf.setdefault("final_authorization", {"status":"Not started","authorized_amount":0,"comment":""})
    extracted["workflow"] = wf
    return extracted, wf

def _require_role(x_role, allowed):
    if (x_role or "").lower() not in allowed:
        raise HTTPException(403, "This action is not permitted for the selected demo role.")

@router.post("/claims/{claim_id}/preauthorization")
def submit_preauthorization(claim_id: str, payload: dict, db: Session = Depends(get_db), x_role: str = Header(default="")):
    _require_role(x_role, {"hospital","admin"})
    repo=ClaimRepository(db); c=get_claim(repo,claim_id)
    try: amount=float(payload.get("requested_amount",0))
    except (TypeError,ValueError): raise HTTPException(400,"requested_amount must be a number.")
    if amount<=0: raise HTTPException(400,"Enter a pre-authorization amount greater than zero.")
    extracted,wf=_workflow(c)
    wf["preauthorization"]={"status":"Submitted","requested_amount":amount,"approved_amount":0,"comment":str(payload.get("comment",""))}
    extracted["workflow"]=wf; c.extracted=extracted
    c.status="Pre-authorization Submitted"; c.owner="Insurance Reviewer"
    c.pending_action="Assess pre-authorization request"; c.delay_reason="Awaiting insurer / TPA initial assessment"
    repo.save(c); repo.audit(c.id,"Hospital Coordinator","PREAUTH_SUBMITTED",{"requested_amount":amount,"comment":payload.get("comment","")})
    return serialize(c)

@router.post("/claims/{claim_id}/preauthorization-decision")
def preauthorization_decision(claim_id: str, payload: dict, db: Session = Depends(get_db), x_role: str = Header(default="")):
    _require_role(x_role, {"reviewer","admin"})
    repo=ClaimRepository(db); c=get_claim(repo,claim_id); extracted,wf=_workflow(c); pre=wf["preauthorization"]
    if pre["status"]!="Submitted": raise HTTPException(409,"A submitted pre-authorization request is required.")
    action=str(payload.get("action","")).lower(); comment=str(payload.get("comment",""))
    if action not in {"approve","partial","query","deny"}: raise HTTPException(400,"Action must be approve, partial, query or deny.")
    try: approved=float(payload.get("approved_amount",pre["requested_amount"]) or 0)
    except (TypeError,ValueError): raise HTTPException(400,"approved_amount must be numeric.")
    requested=float(pre["requested_amount"])
    if action=="approve": approved=requested; state="Approved"; status="Pre-authorization Approved"; owner="Hospital"; pending="Proceed with treatment and submit discharge request when ready"
    elif action=="partial":
        if not 0<approved<requested: raise HTTPException(400,"Partial approval must be between zero and requested amount.")
        state="Partially approved"; status="Pre-authorization Partially Approved"; owner="Hospital"; pending="Review approved amount and proceed according to insurer instructions"
    elif action=="query": approved=0; state="Query raised"; status="Pre-authorization Query Raised"; owner="Hospital"; pending="Provide requested clarification or documents"
    else: approved=0; state="Denied"; status="Pre-authorization Denied"; owner="Hospital"; pending="Review insurer communication and next steps"
    pre.update({"status":state,"approved_amount":approved,"comment":comment}); extracted["workflow"]=wf; c.extracted=extracted
    c.status=status; c.owner=owner; c.pending_action=pending; c.delay_reason=comment or "Reviewer decision recorded"
    repo.save(c); repo.audit(c.id,"Insurance Reviewer","PREAUTH_"+action.upper(),{"approved_amount":approved,"comment":comment})
    return serialize(c)

@router.post("/claims/{claim_id}/discharge-request")
def submit_discharge_request(claim_id: str, payload: dict, db: Session = Depends(get_db), x_role: str = Header(default="")):
    _require_role(x_role, {"hospital","admin"})
    repo=ClaimRepository(db); c=get_claim(repo,claim_id); extracted,wf=_workflow(c)
    if wf["preauthorization"]["status"] not in {"Approved","Partially approved"}:
        raise HTTPException(409,"Submit discharge request only after pre-authorization is approved or partially approved.")
    try: amount=float(payload.get("final_bill_amount",0))
    except (TypeError,ValueError): raise HTTPException(400,"final_bill_amount must be numeric.")
    if amount<=0: raise HTTPException(400,"Enter a final bill amount greater than zero.")
    wf["discharge"]={"status":"Submitted","final_bill_amount":amount,"comment":str(payload.get("comment",""))}
    extracted["workflow"]=wf; c.extracted=extracted; c.total_bill=amount
    c.status="Discharge Request Submitted"; c.owner="Insurance Reviewer"; c.pending_action="Review final bill and discharge documents"; c.delay_reason="Awaiting final authorization"
    repo.save(c); repo.audit(c.id,"Hospital Coordinator","DISCHARGE_REQUEST_SUBMITTED",{"final_bill_amount":amount,"comment":payload.get("comment","")})
    return serialize(c)

@router.post("/claims/{claim_id}/final-authorization")
def final_authorization(claim_id: str, payload: dict, db: Session = Depends(get_db), x_role: str = Header(default="")):
    _require_role(x_role, {"reviewer","admin"})
    repo=ClaimRepository(db); c=get_claim(repo,claim_id); extracted,wf=_workflow(c)
    if wf["discharge"]["status"]!="Submitted": raise HTTPException(409,"Submit a discharge request before final authorization.")
    action=str(payload.get("action","")).lower(); comment=str(payload.get("comment",""))
    if action not in {"approve","partial","query","deny"}: raise HTTPException(400,"Action must be approve, partial, query or deny.")
    bill=float(wf["discharge"]["final_bill_amount"])
    try: amount=float(payload.get("authorized_amount",bill) or 0)
    except (TypeError,ValueError): raise HTTPException(400,"authorized_amount must be numeric.")
    if action=="approve": amount=bill; state="Authorized"; status="Final Authorization Approved"; pending="Complete discharge and communicate patient payable amount"
    elif action=="partial":
        if not 0<amount<bill: raise HTTPException(400,"Partial authorization must be between zero and final bill.")
        state="Partially authorized"; status="Final Authorization Partially Approved"; pending="Explain uncovered amount to patient before discharge"
    elif action=="query": amount=0; state="Query raised"; status="Final Authorization Query Raised"; pending="Provide requested final bill clarification or documents"
    else: amount=0; state="Not authorized"; status="Final Authorization Denied"; pending="Review insurer decision and advise patient on next steps"
    wf["final_authorization"]={"status":state,"authorized_amount":amount,"comment":comment}
    if action in {"approve","partial"}: wf["discharge"]["status"]="Authorized"
    elif action=="query": wf["discharge"]["status"]="Query raised"
    extracted["workflow"]=wf; c.extracted=extracted
    c.status=status; c.owner="Hospital"; c.pending_action=pending; c.delay_reason=comment or "Final authorization decision recorded"
    repo.save(c); repo.audit(c.id,"Insurance Reviewer","FINAL_AUTHORIZATION_"+action.upper(),{"authorized_amount":amount,"comment":comment})
    return serialize(c)

@router.get("/claims/{claim_id}/workflow")
def get_claim_workflow(claim_id: str, db: Session = Depends(get_db)):
    c=get_claim(ClaimRepository(db),claim_id)
    return _workflow(c)[1]

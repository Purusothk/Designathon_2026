from pydantic import BaseModel, Field
from typing import Any, Optional

class ClaimCreate(BaseModel):
    patient_name: str = "Demo Patient"
    policy_number: str = "POL-DEMO-1001"
    hospital: str = "City Care Hospital"
    diagnosis: str = "Appendicitis"
    procedure: str = "Appendectomy"
    sum_insured: float = Field(default=500000, gt=0)

class ReviewRequest(BaseModel):
    action: str
    comment: str = ""

class ClaimOut(BaseModel):
    id: str
    patient_name: str
    policy_number: str
    hospital: str
    diagnosis: str
    procedure: str
    total_bill: float
    status: str
    owner: str
    pending_action: str
    delay_reason: str
    confidence: float
    findings: list[Any]
    extracted: dict[str, Any]
    class Config:
        from_attributes = True

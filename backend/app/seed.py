import uuid
from pathlib import Path
from app.models import Claim, ClaimDocument
from app.repositories import ClaimRepository

def seed(db):
    if db.query(Claim).count(): return
    repo = ClaimRepository(db)
    examples = [
      dict(patient_name="Ravi Kumar",policy_number="POL-DEMO-1001",hospital="City Care Hospital",diagnosis="Acute appendicitis",procedure="Appendectomy",sum_insured=500000,total_bill=86500,status="Submitted"),
      dict(patient_name="Anita Sharma",policy_number="POL-DEMO-1002",hospital="Metro Hospital",diagnosis="Gallstones",procedure="Laparoscopic cholecystectomy",sum_insured=300000,total_bill=142000,status="Submitted")
    ]
    for item in examples:
        c=Claim(id=str(uuid.uuid4()),**item)
        repo.add(c)
        repo.audit(c.id,"System","DEMO_CLAIM_SEEDED",{"demo":True})

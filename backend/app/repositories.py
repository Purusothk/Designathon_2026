from sqlalchemy.orm import Session
from app.models import Claim, ClaimDocument, AuditEvent

class ClaimRepository:
    def __init__(self, db: Session): self.db = db
    def get(self, claim_id): return self.db.get(Claim, claim_id)
    def list(self): return self.db.query(Claim).order_by(Claim.created_at.desc()).all()
    def add(self, item): self.db.add(item); self.db.commit(); self.db.refresh(item); return item
    def save(self, item): self.db.add(item); self.db.commit(); self.db.refresh(item); return item
    def add_document(self, item): self.db.add(item); self.db.commit(); self.db.refresh(item); return item
    def audit(self, claim_id, actor, action, details):
        self.db.add(AuditEvent(claim_id=claim_id, actor=actor, action=action, details=details))
        self.db.commit()

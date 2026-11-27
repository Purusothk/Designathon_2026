from datetime import datetime, timezone

def apply_analysis_state(claim, route, findings):
    if route == "human_review":
        claim.status = "Under Review"
        claim.owner = "Insurance Reviewer"
        claim.pending_action = "Review findings and supporting evidence"
        claim.delay_reason = f"{len(findings)} finding(s) require human assessment"
    else:
        claim.status = "Assessment Complete"
        claim.owner = "Claims Operations"
        claim.pending_action = "Reviewer confirmation before submission"
        claim.delay_reason = "Awaiting final human confirmation"

def apply_review(claim, action, comment):
    action = action.lower()
    if action == "approve":
        claim.status, claim.owner = "Approved", "Settlement Team"
        claim.pending_action, claim.delay_reason = "Initiate settlement", "Awaiting settlement processing"
    elif action == "query":
        claim.status, claim.owner = "Query Raised", "Hospital"
        claim.pending_action, claim.delay_reason = "Provide requested clarification/documents", comment or "Additional information requested"
    elif action == "reject":
        claim.status, claim.owner = "Rejected", "Claims Operations"
        claim.pending_action, claim.delay_reason = "Share decision and appeal information", comment or "Rejected by authorized reviewer"
    else:
        raise ValueError("Action must be approve, query, or reject")

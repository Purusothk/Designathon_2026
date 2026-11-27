from app.services.rag_service import retrieve_clauses

def evaluate_coverage(claim, extracted):
    findings = []
    clauses = retrieve_clauses(f"{claim.diagnosis} {claim.procedure} room rent waiting period exclusion sublimit")
    # Illustrative policy rules. Replace with insurer-approved, versioned policy configuration.
    bill = float(extracted.get("total_bill", claim.total_bill or 0) or 0)
    room_rent = float(extracted.get("room_rent_per_day", 0) or 0)
    daily_limit = claim.sum_insured * 0.01
    if room_rent and room_rent > daily_limit:
        clause = next((c for c in clauses if "4.2" in c["clause_id"]), None)
        findings.append({"category":"coverage","severity":"warning","code":"ROOM_RENT_LIMIT","message":f"Room rent ₹{room_rent:,.0f}/day exceeds illustrative limit ₹{daily_limit:,.0f}/day.","policy_citation":clause or {"clause_id":"Clause 4.2","text":"Room rent is limited to 1% of sum insured per day (demo policy)."}})
    if extracted.get("waiting_period_applicable") is True:
        findings.append({"category":"coverage","severity":"critical","code":"WAITING_PERIOD","message":"A waiting-period rule may apply. Verify policy inception date and condition history.","policy_citation":next((c for c in clauses if "2.1" in c["clause_id"]), None)})
    if extracted.get("excluded_condition") is True:
        findings.append({"category":"coverage","severity":"critical","code":"EXCLUSION_REVIEW","message":"The submitted condition is marked for exclusion review.","policy_citation":next((c for c in clauses if "3.1" in c["clause_id"]), None)})
    if bill > claim.sum_insured:
        findings.append({"category":"coverage","severity":"warning","code":"SUM_INSURED_EXCEEDED","message":"Bill exceeds the stated sum insured; payable amount requires policy-level review."})
    if not findings:
        findings.append({"category":"coverage","severity":"info","code":"NO_RULE_EXCEPTION","message":"No configured coverage exception detected. This is not a final coverage guarantee.","policy_citation":clauses[0] if clauses else None})
    return findings

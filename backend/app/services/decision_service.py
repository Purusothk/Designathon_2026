def calculate_decision(findings, extracted):
    critical = sum(1 for f in findings if f.get("severity") == "critical")
    warnings = sum(1 for f in findings if f.get("severity") == "warning")
    completeness = 1.0 if extracted else 0.4
    confidence = max(0.25, min(0.99, 0.96 - critical*0.17 - warnings*0.07)) * completeness
    route = "human_review" if critical or warnings or confidence < 0.80 else "straight_through_candidate"
    return round(confidence, 2), route

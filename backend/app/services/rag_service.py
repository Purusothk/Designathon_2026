from pathlib import Path
import re

def load_policy_clauses():
    path = Path("/app/data/policy.md")
    if not path.exists(): path = Path("data/policy.md")
    if not path.exists(): return []
    text = path.read_text(encoding="utf-8")
    chunks = re.split(r"(?=^## Clause )", text, flags=re.M)
    clauses = []
    for chunk in chunks:
        if chunk.strip():
            first = chunk.strip().splitlines()[0]
            clauses.append({"clause_id": first.replace("## ", "").strip(), "text": chunk.strip()})
    return clauses

def retrieve_clauses(query: str, limit: int = 4):
    terms = {t.lower() for t in re.findall(r"[a-zA-Z0-9]+", query) if len(t) > 2}
    ranked = []
    for c in load_policy_clauses():
        words = set(re.findall(r"[a-zA-Z0-9]+", c["text"].lower()))
        score = len(terms & words) / max(len(terms), 1)
        if score > 0: ranked.append((score, c))
    ranked.sort(key=lambda x: x[0], reverse=True)
    return [{"clause_id": c["clause_id"], "text": c["text"], "relevance": round(s, 3)} for s,c in ranked[:limit]]

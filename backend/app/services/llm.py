"""Provider-swappable JSON LLM wrapper. Deterministic business rules never call this module."""
import hashlib, json
from pathlib import Path
from app.core.config import settings

def _cache_path(prompt: str):
    p=Path("../data/cache"); p.mkdir(parents=True,exist_ok=True)
    return p/(hashlib.sha256(prompt.encode()).hexdigest()+".json")

def json_completion(system_prompt: str, user_prompt: str, max_tokens: int=900):
    prompt=system_prompt+"\n"+user_prompt; cp=_cache_path(prompt)
    if settings.use_cache and cp.exists():
        try: return json.loads(cp.read_text(encoding="utf-8"))
        except Exception: pass
    if not settings.ai_enabled: return None
    for attempt in range(2):
        try:
            repair = " Return valid JSON only. No markdown fences." if attempt else " Return valid JSON only."
            if settings.llm_provider.lower()=="anthropic" and settings.anthropic_api_key:
                from anthropic import Anthropic
                client=Anthropic(api_key=settings.anthropic_api_key)
                msg=client.messages.create(model=settings.llm_model,max_tokens=max_tokens,temperature=0,system=system_prompt+repair,messages=[{"role":"user","content":user_prompt}])
                raw="".join(getattr(x,"text","") for x in msg.content)
            elif settings.openai_api_key:
                from openai import OpenAI
                client=OpenAI(api_key=settings.openai_api_key)
                res=client.chat.completions.create(model=settings.openai_model,temperature=0,max_tokens=max_tokens,messages=[{"role":"system","content":system_prompt+repair},{"role":"user","content":user_prompt}])
                raw=res.choices[0].message.content or "{}"
            else: return None
            raw=raw.strip().removeprefix("```json").removesuffix("```").strip()
            parsed=json.loads(raw)
            if settings.use_cache: cp.write_text(json.dumps(parsed,ensure_ascii=False),encoding="utf-8")
            return parsed
        except Exception:
            if attempt: return None
    return None

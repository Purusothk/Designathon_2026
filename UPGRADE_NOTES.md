# Claims Copilot – Updated package notes

This package upgrades the supplied no-Docker project while preserving its React/Vite UI and PostgreSQL workflow. It fixes the literal `\n` JSX syntax error in `frontend/src/App.jsx`, adds a provider-swappable LLM wrapper (`backend/app/services/llm.py`) with JSON parsing retry and prompt-hash cache, supports Anthropic as the requested provider and OpenAI as an optional compatible provider, switches PDF text extraction to pdfplumber-first, adds normalized PostgreSQL tables (`bill_items`, `findings`, `policy_clauses`, `audit_log`), and adds machine-readable illustrative policy rules plus a 15-row synthetic LOS/cost guideline CSV.

## Setup
1. Extract the ZIP.
2. Create the `cashless_claims` database in PostgreSQL.
3. Edit `.env` and set your PostgreSQL password. Add `ANTHROPIC_API_KEY` for the provider specified in the prompt, or set `LLM_PROVIDER=openai` and add `OPENAI_API_KEY`.
4. Run `run_backend.bat` from the extracted project root.
5. In a second terminal run `run_frontend.bat` from the project root.
6. Open http://localhost:5173 and API docs http://localhost:8000/docs.

## Important implementation boundary
This is an upgraded hackathon prototype, not a claim that every item in the long specification is complete. Existing claim analysis still contains the original simplified deterministic rules and legacy JSON fields. The new normalized tables and policy rules file are scaffolding for completing the full insurer-grade pipeline; they are not yet all populated or wired into every API path. pgvector/semantic embeddings, OCR/vision fallback for scanned PDFs, full 15-claim packet generation/processing, complete payable calculation, all requested API routes, and the full acceptance-test suite remain follow-on implementation work. The `policy_rules.json` and `guidelines.csv` contain synthetic demo values and must not be used for real insurance decisions.

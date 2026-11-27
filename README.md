# AI Cashless Claims, Discharge & Claim-Status Copilot

A no-Docker full-stack hackathon application using React, FastAPI, PostgreSQL and optional OpenAI-powered insights.

## 1. Prerequisites

Install these on your Windows machine:
- Python 3.11 or 3.12
- Node.js 20 LTS (includes npm)
- PostgreSQL 15/16 and pgAdmin 4
- VS Code (recommended)

No Docker is required.

## 2. Configure PostgreSQL

Follow `DATABASE_SETUP.md` to create a PostgreSQL user and database. Then copy `.env.example` to `.env` in the project root and set your actual PostgreSQL connection string:

```env
DATABASE_URL=postgresql+psycopg://claims_user:StrongPassword@localhost:5432/cashless_claims
```

The backend connects to PostgreSQL. The frontend must never connect directly to the database. Tables and demo seed records are created on backend startup.

## 3. Configure AI insights

Read `AI_USAGE.md`. Set `OPENAI_API_KEY` in `.env` to enable model-based document extraction and claim insights. Without a key, the app runs in fallback mode and labels insights accordingly.

## 4. Start the application on Windows

Open two terminals in the extracted project root.

Terminal 1:
```bat
run_backend.bat
```

Terminal 2:
```bat
run_frontend.bat
```

Or manually start the backend:
```bat
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
set PYTHONPATH=.
uvicorn app.main:app --reload --port 8000
```

Start frontend:
```bat
cd frontend
npm install
npm run dev
```

Open:
- Frontend: http://localhost:5173
- API Swagger: http://localhost:8000/docs
- Health check: http://localhost:8000/health

## 5. Demo

1. Select a seeded claim or create a new claim.
2. Upload the sample documents from `data/sample_claims/`.
3. Run Analyze claim.
4. Review extracted data, policy findings, billing flags and AI insights.
5. Use Reviewer tab to approve, raise query or reject.
6. Open Tracker, Patient view and Audit trail.

## 6. What is AI-powered?

- LLM-assisted extraction of candidate fields from document text.
- LLM-generated executive summary, key insights, reviewer checks and patient-friendly explanation.
- Policy clause retrieval is currently lexical RAG and can be upgraded to embeddings/pgvector.

Coverage rules, billing checks, confidence routing and final reviewer actions are deliberately deterministic/human-controlled. See `AI_USAGE.md`.

## 7. Important

This is a hackathon prototype with fictional policy wording, synthetic records and illustrative billing thresholds. It is not suitable for real claim adjudication without security, privacy, clinical, legal, actuarial and insurer-policy validation. OCR for scanned documents, production authentication, calibrated confidence, vector RAG and comprehensive automated tests are future work.


See `UPGRADE_NOTES.md` for updated setup instructions and an explicit implementation boundary.

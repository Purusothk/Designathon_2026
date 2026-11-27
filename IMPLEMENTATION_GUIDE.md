# CareFlow AI – Cashless Workflow Upgrade

## What changed

This upgrade extends the existing FastAPI + React + PostgreSQL + OpenAI application. It does not replace the technology stack.

### Workflow now supported
1. Hospital Coordinator creates a claim, uploads documents and submits a pre-authorization request.
2. Insurance Reviewer records one of: approve, partial approval, query, or deny.
3. If approved or partially approved, the Hospital Coordinator submits the final bill and discharge request.
4. Insurance Reviewer records final authorization: full, partial, query, or deny.
5. Patient can view the workflow stages and claim tracker.
6. Administrator can use all demo views.

### Persistence
Workflow stage data is stored in the existing `claims.extracted` PostgreSQL JSON column. This avoids adding columns and avoids a manual schema migration for this prototype. Existing claim records receive default workflow-stage values when read.

### API endpoints added
- `POST /api/v1/claims/{claim_id}/preauthorization`
- `POST /api/v1/claims/{claim_id}/preauthorization-decision`
- `POST /api/v1/claims/{claim_id}/discharge-request`
- `POST /api/v1/claims/{claim_id}/final-authorization`
- `GET /api/v1/claims/{claim_id}/workflow`

The upload, create and analyze endpoints now check the selected demo role. Existing audit events are recorded for the new workflow actions.

## Apply / run in VS Code on Windows

1. Extract this updated project ZIP to a new folder, for example:
   `C:\Users\Administrator\Downloads\CareFlow_AI_Updated`
2. Open that folder in VS Code.
3. Copy `.env.example` to `.env`.
4. Edit `.env`:
   - Set `DATABASE_URL` with your actual PostgreSQL password.
   - Set `OPENAI_API_KEY` with your current valid OpenAI key.
   - Keep `LLM_PROVIDER=openai`.
   - Do not share or commit `.env`.
5. Ensure PostgreSQL is running and the `cashless_claims` database exists.
6. Run `run_backend.bat` from the project root.
7. Open a second terminal and run `run_frontend.bat` from the project root.
8. Open the Vite URL shown in the frontend terminal (usually `http://localhost:5173` or `http://localhost:5174`).
9. Backend API documentation is at `http://localhost:8000/docs`.

## Demo steps

### A. Hospital Coordinator
1. Select Hospital Coordinator in the Demo Role dropdown.
2. Create a new claim or select a demo claim.
3. Upload hospital bill, discharge summary and policy copy.
4. Run document analysis.
5. Open Cashless workflow.
6. Enter the estimated treatment amount and submit pre-authorization.

### B. Insurance Reviewer
1. Switch to Insurance Reviewer.
2. Open Cashless workflow.
3. Record full approval, partial approval, query or denial.
4. Add reviewer rationale in the comment field.

### C. Hospital Coordinator – discharge
1. Switch back to Hospital Coordinator.
2. Open Cashless workflow.
3. If pre-authorization is approved or partially approved, enter final bill amount and submit discharge request.

### D. Insurance Reviewer – final authorization
1. Switch to Insurance Reviewer.
2. Open Cashless workflow.
3. Record final full authorization, partial authorization, query or denial.

### E. Patient and Administrator
1. Switch to Patient to view workflow stages, tracker and patient summary.
2. Switch to Administrator to access the combined demo workspace and audit history.

## Sample values for Ravi Kumar
- Patient: Ravi Kumar
- Policy: POL-DEMO-1001
- Hospital: City Care Hospital
- Diagnosis: Acute Appendicitis
- Estimated treatment / final bill: INR 78,000
- Sum insured: INR 5,00,000

Use the previously supplied synthetic PDF packet for document upload.

## Important limitations
- The role selector is a **demo role simulation**. The browser sends an `X-Role` header; a user can alter it. This is not authentication or production-grade authorization.
- The current claim list is not isolated by patient/hospital/reviewer identity.
- The application is a hackathon prototype, not a deployed insurer/TPA platform.
- Insurer-specific policy wording, waiting periods, exclusions, medical necessity, network eligibility, room-rent limits, co-pay, non-payables and regulatory rules must be validated against the actual policy and configured before any real decision.
- AI output is decision support only. An authorized reviewer must make the actual decision.
- The demo's "final authorization" is not proof of payment or settlement.
- Do not use real patient information or production insurance data in this demo.

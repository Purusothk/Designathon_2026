# Manual workflow test checklist

Use synthetic test data only.

| ID | Role | Action | Expected result |
|---|---|---|---|
| WF-01 | Hospital Coordinator | Create a claim | Claim appears in queue |
| WF-02 | Hospital Coordinator | Upload bill, discharge summary and policy PDFs | Documents appear in claim document list |
| WF-03 | Hospital Coordinator | Run Analyze | Extracted details and findings appear |
| WF-04 | Hospital Coordinator | Submit pre-authorization for INR 78,000 | Status becomes Pre-authorization Submitted |
| WF-05 | Insurance Reviewer | Approve pre-authorization | Status becomes Pre-authorization Approved; approved amount is INR 78,000 |
| WF-06 | Hospital Coordinator | Submit final bill for INR 78,000 | Status becomes Discharge Request Submitted |
| WF-07 | Insurance Reviewer | Authorize final bill | Status becomes Final Authorization Approved; authorized amount is INR 78,000 |
| WF-08 | Patient | Open workflow and tracker | Pre-auth, discharge and final authorization stages are visible |
| WF-09 | Reviewer/Admin | Open audit trail | New pre-auth, discharge and final authorization events are present |
| WF-10 | Reviewer | Try pre-auth decision before a request exists | API returns HTTP 409 |
| WF-11 | Hospital | Try discharge request before pre-auth approval | API returns HTTP 409 |
| WF-12 | Patient | Attempt document upload | API returns HTTP 403 |

For partial approval, use a requested amount of INR 78,000 and an approved amount such as INR 60,000. For partial final authorization, use a final bill of INR 78,000 and an authorized amount such as INR 65,000.

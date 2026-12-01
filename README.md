# Agentic Bid/No-Bid Desk — prototype

**Fictional course prototype** for Sahyadri Infraprojects Ltd. No real contractor data, users, approvals or procurement decisions are represented.

## Three-command setup

```bash
pip install -r requirements.txt
export OPENAI_API_KEY="your-key"   # or set GEMINI_API_KEY; do not commit it
streamlit run app.py
```

On Windows PowerShell, use `$env:OPENAI_API_KEY="your-key"` before the third command. In GitHub Codespaces, open the forwarded Streamlit port (8501).

## How to use

1. Start the app and select an LLM provider, model and API key in the sidebar. Keys remain in process memory only.
2. Click **Test connection**, then upload a public tender PDF or load the clearly labelled synthetic test tender.
3. Click **Run agents**. Review page-cited extraction, deterministic checks, route, memo and trace.
4. Open **Approvals** and act only as a fictional user whose role has the required decision right. Provide a reason when overriding the agent's route/recommendation.
5. Review **Dashboard** and verify the hash-chained **Audit trail**.

## Architecture

```mermaid
flowchart TD
  A[PDF or page-marked TXT] --> B[Code ingestion]
  B --> C{Scanned pages >60%?}
  C -- Yes --> H[Human review]
  C -- No --> D[Keyword page retrieval]
  D --> E[PQ extraction agent]
  E --> F[Evidence verifier + eligibility rules]
  F --> G{Verified PQ failure?}
  G -- Yes --> J[Router: AUTO_NO_BID]
  G -- No --> K[Contract risk agent]
  K --> L[Evidence verifier + risk scoring]
  L --> M[Deterministic router]
  J --> N[Memo writer]
  M --> N
  N --> O[Case storage + hash-chained ledger]
  O --> P[Human approval UI + dashboard]
```

## Agents

| Agent | Mandate | Authority |
|---|---|---|
| PQ Extraction Agent | Extract PQ facts and page quotes | Evidence extraction only |
| Contract Risk Agent | Extract risk clauses and page quotes | Evidence extraction only |
| Memo Writer Agent | Explain the router decision with citations | Cannot change route |

## Decision-rights matrix

| Queue / action | Bid Analyst (Asha Rao) | Bid Manager (Vikram Shah) | Director (Meera Iyer) |
|---|---:|---:|---:|
| Committee review, EC ≤ ₹100 cr | No | Yes | Yes |
| Committee review, EC > ₹100 cr | No | No | Yes |
| Human review, non-RED risk | No | Yes | Yes |
| Human review, RED risk | No | No | Yes |
| Audit sample confirm / override | No | Yes | Yes |
| Comment | Yes | Yes | Yes |

A bid analyst cannot approve or decide. The app checks role permissions in code and appends DENIED events for unauthorised attempts. The audit ledger is tamper-evident, not cryptographically signed by an external trusted authority.

## Guardrails

- Agent extraction is never replaced by mock output in the app. Any failed AI step results in **DEFERRED**.
- Six-call maximum per case (including retries); each call is capped at 45,000 tender-context characters.
- PDF text extraction is performed with pypdf. If more than 60% of pages contain fewer than 200 extracted characters, the case is routed to human review; OCR is not performed.
- PQ eligibility, risk scoring, routing and decision rights are deterministic Python rules.
- A verified PQ failure may be routed to AUTO_NO_BID. One quarter of case IDs are selected for an audit sample by a deterministic SHA-256 rule.
- API keys are never written to case files, logs, or disk by the application. Use environment variables or the password field.
- Local JSON/JSONL storage is intended for a classroom prototype, not production multi-user deployment.

## Limitations

- Company profile, risk policy, fictional users and sample tender are synthetic.
- The prototype does not authenticate individual users; the “Acting as” selector is a classroom role-play control, not identity assurance.
- PDF extraction cannot read scanned image-only pages. OCR, digital signatures, access controls, cloud database, concurrency protection and production monitoring are out of scope.
- LLM extraction can be wrong; users must inspect quotes and page references. The verifier is a consistency check, not a guarantee of legal interpretation.
- This is not legal, financial, engineering or procurement advice. A qualified human committee must make the actual bid decision.

## AI-use disclosure

This prototype uses an LLM to extract tender clauses and draft a decision memo. All eligibility calculations, risk thresholds, routing and decision rights are deterministic code. The fictional company and synthetic test tender are used for demonstration and testing only.

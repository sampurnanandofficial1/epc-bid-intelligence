# Agentic Bid / No-Bid Desk — GitHub Pages Edition

A static, browser-only demonstration of an EPC tender qualification and bid governance workflow for the fictional Sahyadri Infraprojects Ltd.

## Live deployment
The GitHub Actions workflow in `.github/workflows/pages.yml` deploys the repository root to GitHub Pages on pushes to `main`.

## Included
- Tender opportunity register and browser-local persistence
- Deterministic turnover, net-worth, similar-work and bid-capacity checks
- Configurable illustrative contract-risk screening
- Bid / no-bid routing and role-gated decision simulation
- Decision memo and local activity ledger exports

## Important limitations
GitHub Pages is static hosting. This edition does not execute the original Python/Streamlit app, call LLMs, extract evidence from uploaded tender PDFs, provide real authentication, share data between users, or provide a server-enforced append-only audit ledger. Data is stored in the browser's localStorage and can be cleared or modified by the user. Role selection is a demonstration only, not access control.

All company, people, policy thresholds and tender examples are fictional. This is a decision-support prototype, not legal, financial, engineering or procurement advice. Validate source tender documents and obtain authorised human review before any bid decision.

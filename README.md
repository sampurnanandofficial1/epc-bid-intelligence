# Tender Check — Sahyadri Infraprojects (fictional)

Course-project prototype for a fictional Indian infrastructure contractor. The website is static HTML, CSS and JavaScript; its optional Gemini reader uses a separate Cloud Run proxy.

## What it does
- Captures tender details and reads text-based tender PDFs.
- Checks turnover, net worth, similar work, bid capacity and contract terms.
- Routes decisions to human roles, records a local event log, creates a memo and exports CSV.
- Supports a reason-recorded management override to approve a bid despite a failed automated qualification check; the original findings remain visible. Individual tender records can be deleted, with the deletion event retained in the local log.

## AI, rules and people
**AI reader:** PDF.js extracts page text. Google Gemini proposes values, page references and quotes. The default model is gemini-3.5-flash-lite on Gemini's free tier. The app normalises values and checks quotes against source pages. AI never decides whether to bid.

**Rules:** `rules.js` applies qualification, contract-risk, spot-check and authority checks.

**People:** Analysts add notes. Bid Managers and Directors make decisions under fictional demo rules. The role selector is not authentication.

## Secure Gemini connection
See `cloud-run/DEPLOY.md` to deploy the proxy in Google Cloud Run and store the replacement Gemini key in Secret Manager. After deployment, replace `YOUR-CLOUD-RUN-URL` in `ai.js` with the Cloud Run service URL. Do not commit API keys.

## How to use
1. Open the GitHub Pages site and choose Check a tender or one of the examples.
2. Use Google Gemini through the secure Cloud Run proxy; the key is not stored in the website.
3. Upload a text-based PDF, review extracted values and page references, then check the tender.
4. Review the result and record a human decision.
5. Use Waiting and Log to review pending actions, verify the event chain or export CSV. Print the memo to PDF.

## AI-use disclosure and limitations
Tender text is sent to Google Gemini. The Gemini API key is held in Google Secret Manager and accessed only by the Cloud Run proxy. The browser sends tender text to that proxy; no API key is sent to the browser. PDF.js loads from a CDN only when a PDF is uploaded. Scanned PDFs are not OCR processed.

GitHub Pages is static. Data is stored in localStorage and is not shared between users or devices. Role selection is not secure authentication. The hash chain can reveal edits but is not tamper-proof. Company, people, works and limits are fictional. Verify real tenders against original documents and obtain authorised professional review.

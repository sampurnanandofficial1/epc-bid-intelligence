# Tender Check — Sahyadri Infraprojects (fictional)

Static course-project prototype for a fictional Indian infrastructure contractor. Plain HTML, CSS and JavaScript; no build step or server.

## What it does
- Captures tender details and reads text-based tender PDFs.
- Checks turnover, net worth, similar work, bid capacity and contract terms.
- Routes decisions to human roles, records a local event log, creates a memo and exports CSV.

## AI, rules and people
**AI reader:** PDF.js extracts page text. Google Gemini proposes values, page references and quotes. The default model is gemini-2.5-flash on Gemini's free tier. The app normalises values and checks quotes against source pages. AI never decides whether to bid.

**Rules:** `rules.js` applies qualification, contract-risk, spot-check and authority checks.

**People:** Analysts add notes. Bid Managers and Directors make decisions under fictional demo rules. The role selector is not authentication.

## How to use
1. Open the GitHub Pages site and choose Check a tender or one of the examples.
2. Optionally configure Google Gemini under Rules → AI settings.
3. Upload a text-based PDF, review extracted values and page references, then check the tender.
4. Review the result and record a human decision.
5. Use Waiting and Log to review pending actions, verify the event chain or export CSV. Print the memo to PDF.

## AI-use disclosure and limitations
Tender text is sent to Google Gemini. The API key is stored in sessionStorage for this tab, never in localStorage or the event log, but is visible to the browser and provider. Use a temporary key and remove it after the demo. PDF.js loads from a CDN only when a PDF is uploaded. Scanned PDFs are not OCR processed.

GitHub Pages is static. Data is stored in localStorage and is not shared between users or devices. Role selection is not secure authentication. The hash chain can reveal edits but is not tamper-proof. Company, people, works and limits are fictional. Verify real tenders against original documents and obtain authorised professional review.

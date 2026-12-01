# Tender Check — Sahyadri Infraprojects (fictional)

A static course-project prototype for an AI-assisted bid/no-bid desk for a fictional Indian infrastructure contractor. Plain HTML, CSS and JavaScript; no build step or server.

## What it does
- Captures tender details in three steps and reads text-based tender PDFs.
- Checks turnover, net worth, similar completed work and optional bid capacity.
- Reviews contract terms against stated limits and routes the result to human decision-makers.
- Records local actions in a SHA-256 linked event chain, prints a decision memo and exports a CSV log.

## AI, rules and people
**AI reader:** PDF.js extracts page text. The configured AI provider returns values, page numbers and exact quotes. The app checks quotes against source page text and flags unconfirmed evidence. AI never decides whether to bid.

**Rules:** `rules.js` applies consistent qualification and contract checks. Missing information is not silently guessed.

**People:** Analysts can add notes. Bid Managers and Directors make decisions under fictional demo authority rules. The role selector is not authentication.

## How to use
1. Open the GitHub Pages site and choose **Check a tender** or **Try an example**.
2. Optionally configure OpenAI or Gemini under **Rules → AI settings**.
3. Upload a text-based PDF, review all extracted values and quotes, then check the tender.
4. Review the result and record a human decision with a reason when required.
5. Use **Log** to verify the local event chain or download CSV. Print the memo to PDF.

## AI-use disclosure and limitations
Extracted tender text is sent to the selected AI provider. The API key is stored in sessionStorage for the current tab, but is visible to the browser and sent to the provider. Use a temporary key and remove it after the demo. PDF.js loads from a CDN only when a PDF is uploaded. Scanned image-only PDFs are not OCR processed.

GitHub Pages is static. Data is stored in localStorage and is not shared between users or devices. The role selector is simulated, not secure authentication. The hash chain may reveal accidental edits but is not tamper-proof or a server-enforced audit trail. Company, people, works and limits are fictional. Validate real tenders against original documents and obtain authorised professional review.

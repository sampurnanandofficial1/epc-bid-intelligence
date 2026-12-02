# Prompts

## Prompt used to build this version (ChatGPT)

You are a senior front-end developer and a plain-language UX writer. You have access to my GitHub account. Work directly in my repo sampurnanandofficial1/epc-bid-intelligence and commit the changes yourself — no zip files. I may paste this same prompt more than once: each time, first read the repo as it is now, compare it with the spec below, keep whatever already meets the spec, and fix everything that doesn't. Plain HTML, CSS and JavaScript only — no frameworks, no build step, no libraries except PDF.js from a CDN. Keep the code readable with short comments. It must work first time.

EXTRA REQUEST FOR THIS RUN (optional): none

== CONTEXT ==
Course: Managing Autonomous & Agentic Organizations (IIM Lucknow). Project: an AI-assisted bid/no-bid desk for a FICTIONAL Indian infrastructure contractor, "Sahyadri Infraprojects Ltd". Live at https://sampurnanandofficial1.github.io/epc-bid-intelligence/ — static GitHub Pages; the existing workflow in .github/ redeploys the repo root on every push to main.
Problems the first version had — make sure none of them exist: (1) no AI at all — a manual form with if-statements that called itself "agentic"; (2) placeholder .py files pointing to a chat attachment; (3) on phones the page rendered 964 px wide and content was cut off; (4) users re-typed the company's own figures every time and the form came pre-filled with sample numbers; (5) contract risk was a "within policy / above threshold" dropdown, so the user supplied the answer; (6) jargon and internal codes on screen (COMMITTEE_REVIEW, PQ, "deterministic", "ld: ok"); (7) six sections for a three-step job, no starting point, and the back button didn't work; (8) dashboard counts disagreed with the queue, and "potential value" included tenders we wouldn't bid on; (9) truncated dropdowns; (10) pop-up alerts; (11) the disclaimer appeared three times; (12) no form field had a linked label; (13) most text was under 13 px; (14) Unicode symbols used as icons; (15) the log could be edited silently; (16) some user text wasn't HTML-escaped.

== GOAL ==
A first-time visitor understands it in 10 seconds. It should look hand-made by a careful human designer — like a clean printed worksheet — not like an AI-generated SaaS dashboard.

== LOOK (follow exactly) ==
- Light, paper-like page: background #FAF8F3, text #1F1F1F, secondary text #555555, lines #D9D4C7. One accent: ink blue #1D4E89 (links, primary button, focus outline). Result colours only as small text with words: green #2E6B3A, amber #8A5A00, red #A12C2C.
- Fonts: headings Georgia, "Times New Roman", serif; everything else system-ui, -apple-system, "Segoe UI", Roboto, sans-serif. Base 17 px, line-height 1.6, nothing smaller than 14 px.
- One centred column, max-width 860 px, generous white space. A simple top bar: site name on the left, text links on the right. No sidebar.
- BANNED: dark mode, gradients, glows, glass effects, drop shadows, rounded "cards", pill badges, KPI tiles, emoji, Unicode or icon-font icons, uppercase letter-spaced labels, animations, Google Fonts, Tailwind/Bootstrap; and in the interface text the words "intelligence", "workspace", "seamless", "leverage", "unlock", "empower", "agentic".
- Buttons: rectangles, 4 px radius, at least 44 px tall. Primary = solid ink blue with white text. Secondary = white with a 1 px #1F1F1F border.
- Tables: thin bottom borders only, text left-aligned, numbers right-aligned. Under 640 px wide, show each table row as a stacked block (label: value). No sideways scrolling anywhere at 360 px (set min-width:0 on grid/flex children).
- Write like a helpful colleague: short sentences, plain English, "₹ crore". Explain a term the first time: "pre-qualification (the minimum conditions to be allowed to bid)". Never show internal codes. Statuses in plain words: "Waiting for the bid committee", "Waiting for a closer look", "Approved to bid", "Decided not to bid", "Don't bid (automatic)", "More information requested", "Spot check due".

== STRUCTURE (hash routing so the back button works) ==
Top bar: "Tender Check — Sahyadri Infraprojects (fictional)". Links: Tenders · Check a tender · Waiting (n) · Rules · Log. On the right: "Acting as: [dropdown]" with a small note "demo login — no password".
Footer (the ONLY place for the disclaimer): "Prototype for a course project. Company, people and limits are fictional. Not legal or financial advice."

1. #/ Tenders (home)
- Heading: "Should we bid for this tender?"
- Three numbered lines: "1. Add a tender — upload the PDF or type the key numbers. 2. The tool checks it against our company and our contract limits, and shows why. 3. The right person approves or rejects. Everything is recorded."
- Buttons: "Check a tender" (primary) and "Try an example" (secondary — loads a clearly labelled "Example — not a real tender" with values typed in, no AI).
- Table: Tender · Value · Result · Status · Open. Empty state: "No tenders yet. Start with 'Check a tender'."
- One line of totals in words, e.g. "3 tenders checked · 1 waiting for a decision · 1 automatic 'don't bid'".

2. #/new Check a tender — one page with three numbered sections, NO prefilled numbers
- Step 1 "The tender": optional PDF upload with the line "Let the AI reader fill in the details for you (needs an AI key — see AI settings). You can still type everything yourself." Fields: Tender name, Client, Reference, Estimated cost (₹ crore), Completion period (months), Type of work (road / bridge / building / water supply / other).
- Step 2 "What the tender asks for": Average yearly turnover required (₹ crore) and over how many years (default 3); Net worth required (₹ crore — "leave blank if the tender doesn't ask"); Similar work: up to 3 options, each "[count] work(s) of at least ₹[x] crore in the last [7] years", with an "Add another option" link; "Does the tender use the bid-capacity rule?" (Yes/No) and multiplier M (default 2.5).
- Step 3 "Contract terms": LD cap (% of contract value), Performance security (%), Retention (%), Payment within (days), Price variation clause (Yes/No/Not stated), Mobilisation advance (Yes/No/Not stated), Defect liability (months), Arbitration (Fair / Unfair or unclear / Not stated).
- Every field gets a <label for>, one line of help text and an optional "Page no." box. When the AI fills a field, show under it "Filled by AI from page 14 — confirmed on the page" or "Filled by AI from page 14 — couldn't confirm, please check". If the person edits it afterwards: "Changed by you".
- Button: "Check this tender".

3. #/tender/<id> Result
- Start with one large plain sentence, e.g. "Don't bid: we don't meet the turnover requirement (the tender asks for ₹200 crore a year; we average ₹153 crore)." / "Send to the bid committee: we meet every condition and the contract terms are within our limits." / "Needs a closer look: 2 items weren't found in the tender."
- "Who decides", e.g. "A Director must decide (tenders above ₹100 crore)."
- Table "Can we bid?": Condition · Tender asks · We have · Result (Meets / Falls short by ₹x crore / Not found) · Page. Show the bid-capacity working: "171 × 2 years × 2.5 − 260 = ₹595 crore available; this tender needs ₹85 crore."
- Table "Contract terms": Term · Tender says · Our limit · Result (Within limit / Watch / Too risky / Not stated) · Page.
- "What happened": a plain-words timeline of the AI reading, what was confirmed, the checks, the result, and every human action with name and time.
- Decision box (analysts see a note instead): "Approve bid", "Don't bid", "Ask for more information", plus a reason box — required when the decision differs from the tool's recommendation. If the acting person isn't allowed, show an inline message (never a pop-up), e.g. "Vikram Shah (Bid Manager) can't approve this — tenders above ₹100 crore need a Director. This attempt was recorded in the log."
- "Memo": a short memo built by code from the results, a "Print / save as PDF" button (the print stylesheet hides navigation and buttons) and, only if an AI key is set, "Polish wording with AI" — the AI may only rephrase the given facts, and the user accepts or discards its draft.

4. #/waiting "Waiting for a decision": three groups — Bid committee, Closer look, Spot checks. Each row says who can decide.

5. #/rules "Rules": "Our company" (figures + past works table), "Our contract limits", "Who can decide what", and "Who does what": AI reader — reads the tender and fills in the numbers with page references, never decides. Rules — compare those numbers with our company and limits, the same way every time. People — check the AI's work and make every bid decision. Also "AI settings" and "Clear all demo data" (with confirmation).

6. #/log "Log": every event (time, person, role, action, tender, reason). A button "Check the log hasn't been changed" (green "Log is intact" / red "Entry 12 was changed") and "Download log (CSV)".

== RULES (rules.js — pure functions, no DOM; also export via module.exports when it exists so Node can test them) ==
Company (fictional, fixed): turnover (₹ crore) FY2020-21 104, FY2021-22 118, FY2022-23 136, FY2023-24 152, FY2024-25 171; net worth 95; highest yearly work value A = 171; ongoing commitments B = 260; 10 completed works (name, client, type, value ₹12–95 crore, completed 2019–2025) across road, bridge, building and water supply.
- Estimated cost, turnover and similar work are required: if blank → "Not found". Net worth: skip if blank. Bid capacity: only if "Yes".
- Turnover: average of the latest N years (N from the tender, default 3) ≥ required.
- Net worth: ≥ required.
- Similar work: an option is met if at least [count] company works of the same type, completed within [years], are each ≥ [x]. The condition is met if ANY option is met.
- Bid capacity: A × (months ÷ 12) × M − B ≥ estimated cost.
- Contract limits: LD cap >10% Too risky; performance security >10% Too risky; retention >10% Watch; payment >90 days Too risky; price variation No → Watch; mobilisation advance No → Watch; defect liability >36 months Watch; arbitration unfair/unclear → Watch; anything not stated → Watch.
- Result, first match wins: any condition "Falls short" → "Don't bid (automatic)", and every 4th one is flagged "Spot check due"; any "Not found" or any "Too risky" → "Needs a closer look"; otherwise → "Send to the bid committee".
- Who can decide (users: Asha Rao – Bid Analyst; Vikram Shah – Bid Manager; Meera Iyer – Director): Bid Analyst — notes only. Bid committee up to ₹100 crore — Bid Manager or Director; above ₹100 crore — Director. Closer look with a "Too risky" term — Director; other closer looks — Bid Manager or Director. Spot checks and reopening an automatic "Don't bid" — Bid Manager or Director, reason required. Blocked attempts are logged.
- Log entries are chained with SHA-256 (crypto.subtle): each entry stores the previous entry's hash.

== AI READER (ai.js — separate, so the site works fully without it) ==
- "AI settings": provider (OpenAI, or Google Gemini via its OpenAI-compatible endpoint https://generativelanguage.googleapis.com/v1beta/openai/), API key (password field), model (text box with a sensible current low-cost default), "Test" button, "Forget key". Keep the key in sessionStorage only — never localStorage, the log or the page.
- Load PDF.js from a CDN only when a PDF is uploaded (set the worker URL). Extract text page by page. If most pages have almost no text: "This looks like a scanned PDF — please type the details."
- Pick relevant pages by keyword score (eligibility, qualification, turnover, similar work, net worth, bid capacity, estimated cost, completion, liquidated damages, performance security, retention, payment, price variation, mobilisation, defect liability, arbitration). Always include pages 1–3. Max 40,000 characters, each page marked "=== PAGE n ===".
- Two AI calls: (1) eligibility reader, (2) contract-terms reader. Each returns JSON only: for every field {value, page, quote}, where quote is copied word for word (≤200 characters) and value is null if not stated — never guess. Use chat completions with response_format {"type":"json_object"} and the word JSON in the prompt; if the provider rejects response_format or temperature, retry without it.
- Check that each quote really appears on its page (ignore case, spaces and punctuation) and mark the field confirmed or not confirmed.
- Show progress in plain words ("Reading 42 pages… found 9 relevant pages… asking the AI… done in 11 seconds") and add these steps to the tender's "What happened" timeline.
- Plain error messages (key rejected, limit reached, no connection). On any failure, fill nothing and say so. NEVER invent or simulate AI output.

== QUALITY BAR ==
Every field has a linked label; visible 3 px focus outline; WCAG AA contrast; status messages in an aria-live region; works with the keyboard alone. Escape all user text before putting it in HTML. Wrap localStorage in try/catch (use the key "tendercheck_v2"). No sideways scrolling at 360, 768 or 1280 px.

== HOW TO WRITE TO THE REPO ==
1. Safety first: if no branch named backup-v1 exists, create it from the current main. If it already exists, create backup-<YYYYMMDD-HHMM> from the current main instead. Never delete backup branches.
2. On main, the site must consist of: index.html, styles.css, rules.js, ai.js, app.js, 404.html (same style), README.md (what it does; AI vs rules vs people; how to use; limitations; AI-use disclosure — the README may use the word "agentic"), and PROMPTS.md (a section "Prompt used to build this version (ChatGPT)" containing THIS ENTIRE PROMPT verbatim — replace that section if it already exists, never duplicate it — plus both AI reader prompts).
3. Delete agents.py, app.py, pipeline.py, rules.py and storage.py if they still exist.
4. Never touch .github/ or .nojekyll.
5. Before committing: if you can run Node, run node --check on every .js file and test the rules functions (turnover pass/fail, similar-work options, bid capacity, result routing, decision rights). Fix all errors.
6. Commit everything to main in one commit with a clear message describing what changed. If your tool can only open a pull request, open one into main and tell me — I'll merge it.
7. After committing, if you can: check that the GitHub Actions run turned green and that the live site loads. Then reply with the commit link, a short list of what you changed this run, a 10-point checklist for testing the live site, and a 5-minute demo script.

## AI reader prompt — eligibility and company qualification

Read the tender pages and return JSON only. For every field return {value,page,quote}. The quote must be copied word for word from that page and be no longer than 200 characters. If absent, value and page must be null and quote empty. Never infer, calculate or guess. Money values must be numeric ₹ crore: convert lakh by dividing by 100 and rupees by dividing by 10,000,000; preserve original wording in quote. Percentages, months, days and years are numbers. workType: road / bridge / building / water supply / other. Map highway to road, flyover to bridge, hospital to building, pipeline to water supply. bidCapacity: Yes / No. similarOptions: array of up to 3 {count,value (₹ crore),years}. Fields: tenderName, client, reference, estimatedCost, completionMonths, workType, turnoverRequired (₹ crore/year), turnoverYears, netWorthRequired (₹ crore), similarOptions, bidCapacity, multiplier. Use null when not stated.

## AI reader prompt — contract terms

Read tender pages and return JSON only. Each field is {value,page,quote}; quote copied exactly, at most 200 characters. If absent, null value/page and empty quote. Never infer. Percentages, months and days must be numbers. priceVariation and mobilisation: Yes / No / Not stated. arbitration: Fair / Unfair or unclear / Not stated. Fields: ldCap (%), performanceSecurity (%), retention (%), paymentDays (days), priceVariation, mobilisation, defectMonths (months), arbitration.
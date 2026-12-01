# Tender Check — Sahyadri Infraprojects (fictional)

A static course-project prototype for an AI-assisted bid/no-bid desk for a fictional Indian infrastructure contractor. It runs on GitHub Pages with plain HTML, CSS and JavaScript. No build step or server is required.

## What it does

- Captures tender details in three short sections.
- Compares turnover, net worth, similar completed work and optional bid capacity against the fictional company's figures.
- Reviews contract terms against stated limits.
- Routes the result to a human decision-maker based on tender value and review type.
- Records actions in a browser-side event log linked with SHA-256 hashes.
- Optionally reads selectable PDF text using PDF.js and an OpenAI-compatible API.

## AI, rules and people

**AI reader:** When a PDF and an API key are supplied, the reader extracts text page by page, selects relevant pages, and asks the configured model to return structured field values with exact quotes and page numbers. The app checks each quote against the extracted page text. An unconfirmed quote is visibly marked for review. If AI reading fails, no AI values are inserted.

**Rules:** `rules.js` applies the same calculations and limits to every tender. It does not use a language model. Missing requirements are shown as not found; they are not silently guessed.

**People:** The AI reader does not approve or reject tenders. A Bid Analyst can add notes. Bid Managers and Directors can record decisions within the demo authority rules.

## How to use

1. Open the published GitHub Pages site.
2. Choose **Check a tender** and enter the requirements, or choose **Try an example**.
3. Review the result, company comparison, contract terms and decision authority.
4. Choose the acting demo role in the top bar and record a decision with a reason where required.
5. Use **Rules** to inspect the fictional company figures, contract limits and optional AI settings.
6. Use **Log** to verify the event chain or download a CSV.

## AI settings

The optional reader supports OpenAI and Google's OpenAI-compatible Gemini endpoint. Add a provider API key in **Rules → AI settings**. The key is kept in `sessionStorage` for the current browser tab and is not written to local storage or the event log. Browser-side API calls expose the key to the browser and network; use a temporary key for a classroom demonstration and remove it afterwards. The model field defaults to `gpt-4o-mini` and can be changed to a model available to your account.

PDF.js is loaded from a CDN only when a PDF is uploaded. Text extraction cannot read scanned image-only pages. In that case, type the values manually. Quote matching is a basic text check and may fail when PDF extraction changes punctuation or layout.

## Important limitations

- All company data, people, projects and thresholds are fictional teaching examples.
- This is a static browser application. Tenders and logs are stored in the current browser only; there is no shared database or multi-user synchronization.
- The role selector is a demonstration, not secure authentication. Anyone using the browser can change roles or inspect local data.
- Browser storage and a client-side hash chain are tamper-evident only in a limited sense. They are not a trusted, server-side or immutable audit record; a user with browser access can alter storage and recompute hashes.
- AI extraction depends on the provider, model, key, PDF text quality and network access. AI output must be checked by a person against the tender document.
- The rule set is deliberately simplified and is not a substitute for the actual tender conditions, legal review, financial review or procurement policy.

## AI-use disclosure

This version uses an optional AI reader for PDF field extraction and optional memo rewording. Rule calculations and decision routing are ordinary JavaScript functions. The AI is not an autonomous decision-maker. Human users remain responsible for checking source documents and making bid decisions.
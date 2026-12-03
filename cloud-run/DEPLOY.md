# Secure Gemini proxy deployment — Cloud Run

This service keeps GEMINI_API_KEY on the server. Do not put the key in GitHub, frontend code, GitHub Actions variables exposed to builds, or browser storage.

## 1. Revoke the exposed key and create a replacement
Create a replacement in Google AI Studio. Do not paste it into this repository or chat.

## 2. Set the project and create a Secret Manager secret
Run these commands in Google Cloud Shell:

```bash
gcloud config set project mba-tracker-708b8
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com secretmanager.googleapis.com
gcloud secrets create GEMINI_API_KEY --replication-policy=automatic
printf '%s' 'PASTE_REPLACEMENT_KEY_HERE' | gcloud secrets versions add GEMINI_API_KEY --data-file=-
```

If the secret already exists, skip the create command and add a new version.

## 3. Deploy from this repository
From the repository root:

```bash
gcloud run deploy tender-check-gemini-proxy \
  --source ./cloud-run \
  --region asia-south1 \
  --allow-unauthenticated \
  --max-instances 1 \
  --concurrency 10 \
  --timeout 120 \
  --set-env-vars ALLOWED_ORIGIN=https://sampurnanandofficial1.github.io \
  --set-secrets GEMINI_API_KEY=GEMINI_API_KEY:latest
```

When prompted, allow Cloud Build and Cloud Run to create resources. Grant the Cloud Run runtime service account Secret Manager Secret Accessor for this secret if deployment reports a permission error. Do not grant project-wide access if a secret-level grant is possible.

Copy the deployed service URL printed by gcloud. Test it:

```bash
curl https://YOUR-CLOUD-RUN-URL/health
```

It should return `{"ok":true,"provider":"Google Gemini","configured":true}`.

## 4. Connect the static site
Set the exact service URL in `ai.js` as `PROXY_URL` (include no trailing slash), then commit and push. The frontend calls only this proxy; it never receives the Gemini key.

## Security notes
- The proxy accepts browser requests only from the published GitHub Pages origin, allows only Gemini model names, limits each IP to 12 calls per minute per instance, caps request bodies, and does not log prompts or API keys.
- CORS is not authentication. A determined caller can spoof Origin outside a browser. Keep Gemini API quotas and budget alerts enabled. The Cloud Run max-instance limit reduces—but does not eliminate—abuse exposure.
- This is a course-project demo proxy, not a production identity system. For broad public use, add user authentication and stronger shared rate limiting before exposing it.
- The exposed key must be revoked. Never reuse it.

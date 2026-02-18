# Fetch Court Cause List

Small FastAPI service that proxies the CESTAT cause list form and returns any PDF links for the given date and bench code.

## Local development

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Deploy to Render (one-click)

1. Push this repo to GitHub/GitLab/Bitbucket.
2. Replace `YOUR_REPO_URL` in the button link below with the public HTTPS URL of the repo.
3. Click the button to spin up the service on Render.

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=YOUR_REPO_URL)

Render uses `render.yaml` in the repo root, so no manual configuration is needed.

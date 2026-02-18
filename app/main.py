"""FastAPI service to fetch CESTAT cause list PDF links.

The endpoint proxies the public form at https://cestat.gov.in/viewcauselist
by first fetching the CSRF token and then posting the selected date and bench.
"""

from fastapi import FastAPI, Query
import requests
import re

app = FastAPI(title="Fetch Court Cause List")


@app.get("/", summary="Health check")
def health() -> dict[str, str]:
    """Simple health endpoint for Render."""
    return {"status": "ok"}


@app.get("/causelist")
def get_causelist(
    date: str = Query(..., description="Format: DD-MM-YYYY"),
    bench: str = Query("127482", description="Bench schema code"),
) -> dict:
    session = requests.Session()

    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }

    try:
        # STEP 1 — GET form page
        get_resp = session.get(
            "https://cestat.gov.in/viewcauselist", headers=headers, timeout=30
        )
        get_resp.raise_for_status()
        html = get_resp.text
    except requests.RequestException as exc:
        return {"error": "Failed to load form page", "details": str(exc)}

    # STEP 2 — Extract CSRF
    csrf_match = re.search(
        r'<input[^>]+type="hidden"[^>]+name="([^"]*csrf[^"]*)"[^>]+value="([^"]+)"',
        html,
        re.IGNORECASE,
    )

    if not csrf_match:
        return {"error": "CSRF token not found"}

    csrf_name = csrf_match.group(1)
    csrf_value = csrf_match.group(2)

    # STEP 3 — POST form
    payload = {
        csrf_name: csrf_value,
        "schemas": bench,
        "from": date,
        "captcha_code": "111111",
    }

    try:
        post_resp = session.post(
            "https://cestat.gov.in/viewcauselist",
            data=payload,
            headers={
                **headers,
                "Referer": "https://cestat.gov.in/viewcauselist",
                "Origin": "https://cestat.gov.in",
                "Content-Type": "application/x-www-form-urlencoded",
            },
            timeout=30,
        )
        post_resp.raise_for_status()
        post_html = post_resp.text
    except requests.RequestException as exc:
        return {"error": "Failed to fetch cause list", "details": str(exc)}

    # STEP 4 — Extract PDF links
    pdf_links = re.findall(r"https://cestat\\.gov\\.in/openfilec/\\d+/\\d+", post_html)

    return {
        "date": date,
        "bench": bench,
        "total_links": len(pdf_links),
        "links": pdf_links,
    }

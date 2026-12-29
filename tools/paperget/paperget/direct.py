"""Plain HTTP fetching, tried before any browser is launched.

Repositories, preprint servers and the PMC open-access subset hand a file to an
honest HTTP client without complaint.  Identifying the tool truthfully is the
right thing to do and costs nothing with these hosts; the ones that refuse it
are exactly the ones the browser path exists for.
"""

from __future__ import annotations

import httpx

from .policy import Policy, classify_page, log

# Chrome's header set, for hosts that reject anything that does not look like a
# browser.  The tool still identifies itself in X-Contact so an administrator
# who looks can see who this is and get in touch.
BROWSERISH = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                   "AppleWebKit/537.36 (KHTML, like Gecko) "
                   "Chrome/131.0.0.0 Safari/537.36"),
    "Accept": ("text/html,application/xhtml+xml,application/xml;q=0.9,"
               "application/pdf;q=0.9,image/avif,image/webp,*/*;q=0.8"),
    "Accept-Language": "en-US,en;q=0.9",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
    "Upgrade-Insecure-Requests": "1",
}


def fetch(policy: Policy, url, referer=None):
    """Return (data, content_type, state).

    state is "ok", "paywall", "challenge" or an error string; data is None
    unless state is "ok".
    """
    policy.wait_for(url)
    headers = dict(BROWSERISH)
    if policy.contact_email:
        headers["X-Contact"] = policy.contact_email
    if referer:
        headers["Referer"] = referer
        headers["Sec-Fetch-Site"] = "same-site"
    try:
        with httpx.Client(follow_redirects=True, timeout=policy.http_timeout,
                          headers=headers, http2=False) as client:
            resp = client.get(url)
    except httpx.HTTPError as exc:
        return None, "", f"error: {exc.__class__.__name__}"

    ctype = (resp.headers.get("content-type") or "").lower()
    data = resp.content
    if data[:5] == b"%PDF-":
        log("ok", f"{len(data) / 1024:.0f} kB PDF from {resp.url.host}")
        return data, "application/pdf", "ok"
    if resp.status_code >= 400:
        state = classify_page(data.decode("utf-8", "replace"), resp.status_code)
        return None, ctype, state if state != "ok" else f"HTTP {resp.status_code}"
    if "xml" in ctype and b"<article" in data[:4000].lower():
        log("ok", f"{len(data) / 1024:.0f} kB full-text XML from {resp.url.host}")
        return data, ctype, "ok"

    state = classify_page(data.decode("utf-8", "replace"), resp.status_code)
    if state != "ok":
        log("warn", f"{resp.url.host} -> {state}")
        return None, ctype, state
    return data, ctype, "ok"

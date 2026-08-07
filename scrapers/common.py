"""Shared HTTP and parsing helpers for rate scrapers."""

from __future__ import annotations

import json
import random
import re
import time
import urllib.request

# Rotate among recent Chrome UAs so traffic does not look like one fixed bot.
_USER_AGENTS = (
    (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/130.0.0.0 Safari/537.36"
    ),
    (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/129.0.0.0 Safari/537.36"
    ),
)

# Pause between outbound requests so the job does not look like a burst bot.
_MIN_GAP_SEC = 0.8
_MAX_GAP_SEC = 2.5
_last_request_at = 0.0


def browser_headers(
    *,
    referer: str | None = None,
    accept: str | None = None,
    extra: dict[str, str] | None = None,
) -> dict[str, str]:
    """Build Chrome-like request headers (no Accept-Encoding: gzip — urllib won't decode it)."""
    ua = random.choice(_USER_AGENTS)
    chrome_ver = "131"
    if "Chrome/" in ua:
        chrome_ver = ua.split("Chrome/")[1].split(".")[0]

    headers = {
        "User-Agent": ua,
        "Accept": accept
        or "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Cache-Control": "no-cache",
        "Pragma": "no-cache",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none" if not referer else "same-origin",
        "Sec-Fetch-User": "?1",
        "sec-ch-ua": f'"Google Chrome";v="{chrome_ver}", "Chromium";v="{chrome_ver}", "Not_A Brand";v="24"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"macOS"' if "Macintosh" in ua else '"Windows"',
    }
    if referer:
        headers["Referer"] = referer
    if extra:
        headers.update(extra)
    return headers


def _pace() -> None:
    """Sleep a jittered amount so sequential scrapes are not back-to-back."""
    global _last_request_at
    now = time.monotonic()
    if _last_request_at > 0:
        elapsed = now - _last_request_at
        wait = random.uniform(_MIN_GAP_SEC, _MAX_GAP_SEC) - elapsed
        if wait > 0:
            time.sleep(wait)
    _last_request_at = time.monotonic()


def pace() -> None:
    """Public wrapper for inter-request delay (for scrapers using custom urllib calls)."""
    _pace()


def fetch(
    url: str,
    timeout: int = 15,
    *,
    referer: str | None = None,
    headers: dict[str, str] | None = None,
) -> str:
    """GET a URL with browser-like headers and inter-request pacing."""
    _pace()
    req_headers = headers if headers is not None else browser_headers(referer=referer)
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def fetch_json(
    url: str,
    timeout: int = 15,
    *,
    referer: str | None = None,
) -> object:
    raw = fetch(
        url,
        timeout=timeout,
        referer=referer,
        headers=browser_headers(
            referer=referer,
            accept="application/json,text/plain,*/*;q=0.8",
            extra={
                "Sec-Fetch-Dest": "empty",
                "Sec-Fetch-Mode": "cors",
                "Sec-Fetch-Site": "same-origin" if referer else "cross-site",
            },
        ),
    )
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON from {url}") from exc


def find_first_percent(html: str, pattern: str) -> float | None:
    """Return the first float matching `pattern` in `html`, or None."""
    m = re.search(pattern, html, re.IGNORECASE | re.DOTALL)
    if m:
        try:
            return round(float(m.group(1)), 2)
        except ValueError:
            return None
    return None

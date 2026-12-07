"""Ally Bank high-yield savings account APY."""

import re
import urllib.request

from scrapers.common import browser_headers, fetch, find_first_percent, pace

NAME = "Ally HYSA"
URL = "https://www.ally.com/bank/online-savings-account/"
# Public rates page works from GitHub runners; secure.ally.com often returns 403 there.
RATES_PAGE = "https://www.ally.com/bank/savings-account-rates/"
RATES_API = "https://secure.ally.com/acs/products/temporary/competitor?format=json"
_API_KEY = "TMqqqyuyVeNnD1HTgvsNu6lulUHL9ksc"


def _from_rates_page() -> float | None:
    html = fetch(RATES_PAGE, referer=URL)
    # Savings product blurb on the compare page (Money Market is listed first).
    rate = find_first_percent(
        html,
        r"Organizing and maximizing your savings.{0,500}?([\d.]+)%\s*correct as of",
    )
    if rate is not None:
        return rate

    # Fallback: visually-hidden APY spans are Money Market then Savings.
    hidden = re.findall(
        r'-visually-hidden">([\d.]+)%\s*correct as of',
        html,
        flags=re.IGNORECASE,
    )
    if len(hidden) >= 2:
        return round(float(hidden[1]), 2)
    if hidden:
        return round(float(hidden[0]), 2)
    return None


def _from_secure_api() -> float | None:
    pace()
    req = urllib.request.Request(
        RATES_API,
        headers=browser_headers(
            referer=URL,
            accept="application/json,text/plain,*/*;q=0.8",
            extra={
                "api-key": _API_KEY,
                "Sec-Fetch-Dest": "empty",
                "Sec-Fetch-Mode": "cors",
                "Sec-Fetch-Site": "same-site",
            },
        ),
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
    return find_first_percent(
        raw,
        r'"bankName":"Ally Bank".{0,200}"termId":"OSAV-0M".{0,200}"apy":([\d.]+)',
    )


def fetch_rate() -> float:
    rate = _from_rates_page()
    if rate is not None:
        return rate

    rate = _from_secure_api()
    if rate is not None:
        return rate

    raise ValueError("Ally HYSA rate not found")

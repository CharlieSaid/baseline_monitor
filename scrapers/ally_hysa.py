"""Ally Bank high-yield savings account APY."""

import urllib.request

from scrapers.common import browser_headers, find_first_percent, pace

NAME = "Ally HYSA"
URL = "https://www.ally.com/bank/online-savings-account/"
RATES_API = "https://secure.ally.com/acs/products/temporary/competitor?format=json"
_API_KEY = "TMqqqyuyVeNnD1HTgvsNu6lulUHL9ksc"


def fetch_rate() -> float:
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
    rate = find_first_percent(
        raw,
        r'"bankName":"Ally Bank".{0,200}"termId":"OSAV-0M".{0,200}"apy":([\d.]+)',
    )
    if rate is not None:
        return rate
    raise ValueError("Ally HYSA rate not found")

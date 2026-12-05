"""UFB Direct Portfolio Savings APY."""

from scrapers.common import fetch, find_first_percent

NAME = "UFB Direct Portfolio Savings"
URL = "https://www.ufbdirect.com/savings"
PRODUCT_URL = "https://www.ufbdirect.com/savings/high-yield-savings-account"

# Prefer the ongoing/standard APY; the marketing page leads with a promo "up to" rate.
_STANDARD_PATTERNS = (
    r'APY - Standard","tokenValue":"([\d]+\.[\d]+)%"',
    r"APY - Standard.{0,40}?([\d]+\.[\d]+)\s*%",
    r"base APY of.{0,80}?tokenValue\":\"([\d]+\.[\d]+)%\"",
)
# Legacy markup (pre-promo redesign)
_LEGACY_PATTERN = (
    r"Portfolio Savings.*?<strong>([\d]+\.[\d]+)\s*%</strong>\s*APY"
)


def fetch_rate() -> float:
    for url in (PRODUCT_URL, URL):
        html = fetch(url)
        for pattern in _STANDARD_PATTERNS:
            rate = find_first_percent(html, pattern)
            if rate is not None:
                return rate
        rate = find_first_percent(html, _LEGACY_PATTERN)
        if rate is not None:
            return rate
    raise ValueError("UFB Direct Portfolio Savings rate not found")

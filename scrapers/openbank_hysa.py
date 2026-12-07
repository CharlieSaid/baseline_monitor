"""Openbank (Santander) High Yield Savings APY — standard rate, not promo boost."""

from scrapers.common import fetch, find_first_percent

NAME = "Openbank HYSA"
URL = "https://www.openbank.us/banking/high-yield-savings-account"


def fetch_rate() -> float:
    html = fetch(URL)
    for pattern in (
        # Ongoing standard APY after any intro boost expires.
        r"standard variable APY\s*\(currently\s*([\d]+\.[\d]+)",
        r"standard variable APY”\)\s*of\s*(?:<[^>]+>)*\s*([\d]+\.[\d]+)\s*%",
        r"standard variable APY[^\d]{0,40}([\d]+\.[\d]+)\s*%",
    ):
        rate = find_first_percent(html, pattern)
        if rate is not None:
            return rate
    raise ValueError("Openbank HYSA standard rate not found")

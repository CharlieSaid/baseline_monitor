"""Pibank Savings APY."""

from scrapers.common import fetch, find_first_percent

NAME = "Pibank Savings"
URL = "https://www.pibank.com/pibank-savings/"


def fetch_rate() -> float:
    html = fetch(URL)
    for pattern in (
        r"Pibank Savings[^%]{0,120}?([\d]+\.[\d]+)\s*%\s*APY",
        r"([\d]+\.[\d]+)\s*%\s*APY\*",
        r"([\d]+\.[\d]+)\s*%\s*APY",
    ):
        rate = find_first_percent(html, pattern)
        if rate is not None:
            return rate
    raise ValueError("Pibank Savings rate not found")

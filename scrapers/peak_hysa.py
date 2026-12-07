"""Peak Bank Envision High Yield Savings APY."""

from scrapers.common import fetch, find_first_percent

NAME = "Peak Bank Envision Savings"
URL = "https://www.peak.bank/peak-bank/savings"


def fetch_rate() -> float:
    html = fetch(URL)
    for pattern in (
        r"([\d]+\.[\d]+)\s*%\s*APY on balances of \$0\.01",
        r"Up to\s*([\d]+\.[\d]+)\s*%\s*APY for new accounts",
        r"Envision High Yield Savings.{0,400}?([\d]+\.[\d]+)\s*%\s*APY",
        r"([\d]+\.[\d]+)\s*%\s*APY",
    ):
        rate = find_first_percent(html, pattern)
        if rate is not None:
            return rate
    raise ValueError("Peak Bank Envision Savings rate not found")

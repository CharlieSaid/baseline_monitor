"""ableBanking High Yield Savings APY."""

from scrapers.common import fetch, find_first_percent

NAME = "ableBanking HYSA"
URL = "https://www.ablebanking.com/savings"


def fetch_rate() -> float:
    html = fetch(URL)
    for pattern in (
        r"High Yield Savings\*.{0,200}?>([\d]+\.[\d]+)\s*%",
        r"HYSA Rates.{0,300}?>([\d]+\.[\d]+)\s*%",
        r"([\d]+\.[\d]+)\s*%\s*</div>\s*<div class=\"APY[^>]*>\s*ANNUAL PERCENTAGE YIELD",
    ):
        rate = find_first_percent(html, pattern)
        if rate is not None:
            return rate
    raise ValueError("ableBanking HYSA rate not found")

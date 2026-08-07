"""Vio Bank Online Savings account APY."""

from scrapers.common import fetch, find_first_percent

NAME = "Vio Bank Online Savings"
URL = "https://www.viobank.com/online-savings-account"


def fetch_rate() -> float:
    html = fetch(URL, timeout=15)
    for pattern in (
        r'id="rate"[^>]*value="([\d.]+)"',
        r"Online Savings Account APY:\s*([\d.]+)%",
        r"([\d]+\.[\d]+)\s*%\s*APY",
    ):
        rate = find_first_percent(html, pattern)
        if rate is not None:
            return rate
    raise ValueError("Vio Bank Online Savings rate not found")

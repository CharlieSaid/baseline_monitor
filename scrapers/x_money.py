"""X Money stored-value account APY (standard / Free-or-Plus rate)."""

import re

from scrapers.common import fetch, find_first_percent

NAME = "X Money"
URL = "https://money.x.com/en/i/interest-faq"


def _plain_text(html: str) -> str:
    text = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.IGNORECASE)
    text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = text.replace("&quot;", '"').replace("&#39;", "'")
    text = re.sub(r"&[a-zA-Z]+;", " ", text)
    return re.sub(r"\s+", " ", text)


def fetch_rate() -> float:
    """Return the ongoing standard APY (not the conditional boosted rate)."""
    html = fetch(URL)
    plain = _plain_text(html)

    for pattern in (
        r"Free or Plus.{0,160}?Standard Rate\s*([\d.]+)\s*%",
        r"no subscription\)\s*Standard Rate\s*([\d.]+)\s*%",
        r"Standard Rate\s*([\d.]+)\s*%",
    ):
        rate = find_first_percent(plain, pattern)
        if rate is not None:
            return rate

    raise ValueError("X Money standard APY not found")

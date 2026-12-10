"""VMFXX compound (effective) yield from Vanguard — comparable to HYSA APY."""

from scrapers.common import fetch_json

NAME = "VMFXX"
TICKER = "vmfxx"
URL = (
    "https://investor.vanguard.com/investment-products/mutual-funds/profile/vmfxx#overview"
)
API_BASE = f"https://investor.vanguard.com/vmf/api/{TICKER}"


def _compound_yield_from_price(price_data: object) -> float | None:
    """7-day effective / compound yield: already net of expenses, includes compounding."""
    if not isinstance(price_data, dict):
        return None
    current_price = price_data.get("currentPrice")
    if not isinstance(current_price, dict):
        return None
    yield_info = current_price.get("yield")
    if not isinstance(yield_info, dict):
        return None
    compound = yield_info.get("compoundYieldPct")
    if compound is None:
        return None
    return float(compound)


def fetch_rate() -> float:
    """
    Pull Vanguard's compound yield (API field compoundYieldPct).

    This matches HYSA APY better than the simple 7-day SEC yield: both are
    after-expense, compounding-aware annualized rates. Do not subtract the
    expense ratio — SEC/compound yields are already net of fund expenses.
    """
    price_data = fetch_json(f"{API_BASE}/price")
    compound_pct = _compound_yield_from_price(price_data)
    if compound_pct is None:
        raise ValueError("Compound yield not found in Vanguard VMFXX price API")
    return round(max(compound_pct, 0.0), 2)

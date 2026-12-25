"""Festival demand planning and historical pattern matching."""
from datetime import date
from math import ceil
from statistics import correlation

def festival_order_quantity(adjusted_safety_line: float, multiplier: float,
                            minimum_units: int = 15) -> int:
    if min(adjusted_safety_line, multiplier, minimum_units) < 0:
        raise ValueError("Inputs cannot be negative")
    return max(ceil(adjusted_safety_line * multiplier), minimum_units)

def countdown_days(festival_date: date, today: date | None = None) -> int:
    today = today or date.today()
    return (festival_date - today).days

def festival_status(days_remaining: int) -> str:
    if days_remaining < 0:
        return "PAST"
    if days_remaining <= 28:
        return "ORDER NOW"
    if days_remaining <= 42:
        return "PREPARE SOON"
    return "MONITOR"

def pattern_correlation(last_year: list[float], this_year: list[float]) -> float | None:
    if len(last_year) != 6 or len(this_year) != 6:
        raise ValueError("Pattern matching requires exactly six weekly values per year")
    if len(set(last_year)) == 1 or len(set(this_year)) == 1:
        return None
    return correlation(last_year, this_year)

def pattern_interpretation(value: float | None) -> str:
    if value is None:
        return "Insufficient variation or data"
    if value >= 0.8:
        return "Pattern resembles prior year — review extra stock"
    return "Pattern unclear — monitor weekly"

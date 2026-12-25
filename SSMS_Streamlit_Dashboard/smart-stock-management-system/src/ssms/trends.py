"""Weekly social/search trend signal calculations."""
from dataclasses import dataclass

@dataclass
class TrendResult:
    growth_week_1_to_2: float
    growth_week_2_to_3: float
    status: str

def growth_rate(previous: float, current: float) -> float:
    """Return fractional growth; return 0 when previous count is zero."""
    if previous < 0 or current < 0:
        raise ValueError("Counts cannot be negative")
    if previous == 0:
        return 0.0 if current == 0 else 1.0
    return (current - previous) / previous

def classify_trend(week1: float, week2: float, week3: float,
                   spike_threshold: float = 0.50,
                   fall_threshold: float = -0.30) -> TrendResult:
    g12 = growth_rate(week1, week2)
    g23 = growth_rate(week2, week3)
    if g12 > spike_threshold and g23 > spike_threshold:
        status = "SPIKE WARNING"
    elif g12 < fall_threshold and g23 < fall_threshold:
        status = "FALL WARNING"
    else:
        status = "STABLE"
    return TrendResult(g12, g23, status)

def trend_multiplier(instagram_signal: str, google_signal: str) -> float:
    """Return report-based Safety Line multiplier for corroborated signals."""
    ig, gt = instagram_signal.upper(), google_signal.lower()
    if ig == "SPIKE WARNING" and gt == "rising":
        return 2.0
    if ig == "SPIKE WARNING":
        return 1.5
    if ig == "FALL WARNING" and gt == "declining":
        return 0.5
    if ig == "FALL WARNING":
        return 0.7
    return 1.0

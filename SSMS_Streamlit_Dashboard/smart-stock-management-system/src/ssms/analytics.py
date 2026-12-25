"""Inventory KPI and dead-stock calculations."""
from datetime import date

def stock_health_score(order_now_count: int, total_skus: int) -> float:
    if total_skus <= 0:
        return 0.0
    return order_now_count / total_skus * 100

def inventory_turnover(monthly_cogs: float, average_inventory_value: float) -> float:
    if average_inventory_value <= 0:
        return 0.0
    return monthly_cogs / average_inventory_value * 12

def dead_stock_percentage(dead_stock_value: float, total_inventory_value: float) -> float:
    if total_inventory_value <= 0:
        return 0.0
    return dead_stock_value / total_inventory_value * 100

def forecast_accuracy(actual: float, predicted: float) -> float | None:
    if predicted <= 0:
        return None
    return actual / predicted * 100

def stockout_rate(days_with_stockout: int, total_days: int) -> float:
    if total_days <= 0:
        return 0.0
    return days_with_stockout / total_days * 100

def dead_stock_phase(days_since_stocking: int, sales_last_30_days: int) -> str:
    if days_since_stocking > 120:
        return "Phase 3 — Clearance"
    if days_since_stocking > 90:
        return "Phase 2 — Promotion"
    if days_since_stocking > 30 and sales_last_30_days < 2:
        return "Phase 1 — Watch"
    return "Active"

def dead_stock_action(phase: str) -> str:
    return {
        "Phase 1 — Watch": "Monitor and assess carrying cost",
        "Phase 2 — Promotion": "10–20% discount; bundle with BASICS",
        "Phase 3 — Clearance": "25–40% discount; flash sale; wholesale after 150 days",
        "Active": "Maintain",
    }[phase]

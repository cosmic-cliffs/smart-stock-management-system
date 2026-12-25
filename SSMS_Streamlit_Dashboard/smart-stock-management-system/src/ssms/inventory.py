"""SKU classification, safety-line calculation, and reorder recommendations."""
from __future__ import annotations
from dataclasses import dataclass
from math import ceil
from typing import Literal

Tier = Literal["BASICS", "TRENDS", "TESTS"]

CATEGORY_TIERS = {
    1: "BASICS", 2: "BASICS", 3: "BASICS",
    4: "TRENDS", 5: "TRENDS", 6: "TRENDS",
    7: "TRENDS", 8: "TRENDS", 9: "TRENDS",
    10: "TESTS",
}
DEFAULT_ORDER_QTY = {"BASICS": 35, "TRENDS": 25, "TESTS": 15}

@dataclass
class SKU:
    sku_id: str
    product_name: str
    category_number: int
    current_stock: float
    daily_sales_avg: float
    lead_time_days: float
    unit_cost: float = 0.0
    selling_price: float = 0.0
    supplier_name: str = ""
    tier: str | None = None

    def __post_init__(self):
        if not self.sku_id.strip():
            raise ValueError("sku_id cannot be empty")
        if self.category_number not in CATEGORY_TIERS:
            raise ValueError("category_number must be between 1 and 10")
        for name in ("current_stock", "daily_sales_avg", "lead_time_days", "unit_cost", "selling_price"):
            if getattr(self, name) < 0:
                raise ValueError(f"{name} cannot be negative")
        inferred = CATEGORY_TIERS[self.category_number]
        if self.tier is None:
            self.tier = inferred
        elif self.tier != inferred:
            raise ValueError(f"Category {self.category_number} belongs to {inferred}, not {self.tier}")

def classify_tier(category_number: int) -> Tier:
    try:
        return CATEGORY_TIERS[category_number]  # type: ignore[return-value]
    except KeyError as exc:
        raise ValueError("category_number must be between 1 and 10") from exc

def safety_line(daily_sales: float, lead_time_days: float, safety_factor: float = 1.2) -> int:
    """Report formula: daily sales × lead time × 1.2, rounded up to whole units."""
    if min(daily_sales, lead_time_days, safety_factor) < 0:
        raise ValueError("Inputs cannot be negative")
    return ceil(daily_sales * lead_time_days * safety_factor)

def adjusted_safety_line(base_line: float, multiplier: float = 1.0) -> int:
    if base_line < 0 or multiplier < 0:
        raise ValueError("base_line and multiplier cannot be negative")
    return ceil(base_line * multiplier)

def suggested_order_quantity(tier: str) -> int:
    if tier not in DEFAULT_ORDER_QTY:
        raise ValueError(f"Unknown tier: {tier}")
    return DEFAULT_ORDER_QTY[tier]

def stock_alert(current_stock: float, adjusted_line: float) -> str:
    return "ORDER NOW" if current_stock <= adjusted_line else "SAFE"

def inventory_recommendation(sku: SKU, multiplier: float = 1.0) -> dict:
    base = safety_line(sku.daily_sales_avg, sku.lead_time_days)
    adjusted = adjusted_safety_line(base, multiplier)
    return {
        "sku_id": sku.sku_id,
        "tier": sku.tier,
        "base_safety_line": base,
        "adjusted_safety_line": adjusted,
        "order_qty": suggested_order_quantity(sku.tier or ""),
        "current_stock": sku.current_stock,
        "alert": stock_alert(sku.current_stock, adjusted),
    }

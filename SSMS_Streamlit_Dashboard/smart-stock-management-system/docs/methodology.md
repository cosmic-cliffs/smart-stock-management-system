# SSMS Methodology

## SKU tiers
Categories 1–3 map to BASICS; 4–9 map to TRENDS; category 10 maps to TESTS.

## Safety Line
Daily average units sold × supplier lead time in days × 1.2. The 1.2 factor is the report's baseline buffer. Python rounds up to whole units.

## Trend velocity
Growth = (current week count − previous week count) / previous week count. Two consecutive increases above 50% create SPIKE WARNING. Two consecutive decreases below −30% create FALL WARNING. A zero baseline is treated as a new signal and should be reviewed rather than interpreted as a precise percentage.

## Trend adjustments
Instagram spike only: ×1.5. Instagram spike plus rising Google Trends: ×2.0. Instagram fall only: ×0.7. Instagram fall plus declining Google Trends: ×0.5. Record every manual adjustment and restore/reevaluate it when the signal changes.

## Festival planning
Order target = max(adjusted Safety Line × festival multiplier, 15). Status is ORDER NOW within 28 days, PREPARE SOON within 42 days, otherwise MONITOR. Dates and multipliers are configurable and must be validated each year.

## Pattern matching
Compare six corresponding weekly sales values. Correlation ≥0.8 means the shape resembles the prior year; it does not mean there is an 85% probability of a spike.

## KPIs
Stock Health = ORDER NOW SKU count / total SKU count ×100.
Turnover = monthly COGS / average inventory value ×12.
Dead Stock % = value of stock aged over 90 days / total inventory value ×100.
Forecast Accuracy = actual festival sales / predicted festival sales ×100 (report definition).
Stockout Rate = days with any stockout / days in reporting period ×100.

## Dead-stock stages
Phase 1: over 30 days and fewer than 2 sales in 30 days. Phase 2: over 90 days, promote at 10–20%. Phase 3: over 120 days, clearance at 25–40%; consider wholesale after 150 days.

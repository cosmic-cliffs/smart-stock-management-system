"""Optional Phase 5 forecasting helpers.

Prophet and scikit-learn are imported inside functions so core SSMS modules work
without installing optional ML dependencies.
"""
from __future__ import annotations
import pandas as pd

def linear_regression_safety_lines(weekly_sales: pd.DataFrame,
                                   sku_info: dict,
                                   min_weeks: int = 8) -> pd.DataFrame:
    """Fit per-SKU weekly sales trend and calculate adjusted reorder line.

    Expected columns: SKU_ID, Week, Units_Sold. The report's example divides
    predicted weekly units by 7 to estimate daily demand.
    """
    from sklearn.linear_model import LinearRegression
    required = {"SKU_ID", "Week", "Units_Sold"}
    missing = required - set(weekly_sales.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    results = []
    for sku, info in sku_info.items():
        data = weekly_sales.loc[weekly_sales["SKU_ID"] == sku].sort_values("Week")
        if len(data) < min_weeks:
            results.append({"SKU": sku, "Current SL": info["current_safety_line"],
                            "Adjusted SL": info["current_safety_line"],
                            "Trend": f"Insufficient data ({len(data)}/{min_weeks} weeks)"})
            continue
        X = data[["Week"]].astype(float)
        y = data["Units_Sold"].astype(float)
        model = LinearRegression().fit(X, y)
        next_week = float(X["Week"].max() + 1)
        predicted_daily = max(float(model.predict(pd.DataFrame({"Week":[next_week]}))[0]) / 7, 0.1)
        adjusted = round(predicted_daily * float(info["lead_time"]) * 1.2)
        slope = float(model.coef_[0])
        trend = "GROWING — Safety Line raised" if slope > 0.5 else (
            "DECLINING — Safety Line lowered" if slope < -0.5 else "STABLE")
        results.append({"SKU": sku, "Slope": round(slope, 2),
                        "Current SL": info["current_safety_line"],
                        "Adjusted SL": adjusted, "Trend": trend})
    return pd.DataFrame(results)

def prophet_forecast(weekly_sales: pd.DataFrame, periods: int = 16,
                     holidays: pd.DataFrame | None = None) -> pd.DataFrame:
    """Forecast weekly sales. Input columns: date, sales; requires >= 26 weeks."""
    from prophet import Prophet
    required = {"date", "sales"}
    missing = required - set(weekly_sales.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    data = weekly_sales.rename(columns={"date":"ds", "sales":"y"}).copy()
    data["ds"] = pd.to_datetime(data["ds"])
    data["y"] = pd.to_numeric(data["y"], errors="raise")
    if len(data) < 26:
        raise ValueError("Use at least 26 weeks (about 6 months) for this forecast.")
    model = Prophet(holidays=holidays, weekly_seasonality=True, yearly_seasonality=True)
    model.fit(data[["ds","y"]])
    future = model.make_future_dataframe(periods=periods, freq="W")
    forecast = model.predict(future)
    return forecast[["ds","yhat","yhat_lower","yhat_upper"]].tail(periods)

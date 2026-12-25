# Architecture

The workbook is the operational interface for Phases 1–4. Python modules mirror the core business rules and provide Phase 5 forecasting helpers.

- `inventory.py`: category mapping, Safety Line and reorder alert.
- `trends.py`: weekly growth, spike/fall status and adjustment multipliers.
- `festivals.py`: festival order quantities, countdown/status and six-week correlation.
- `analytics.py`: KPI and dead-stock phase calculations.
- `forecasting.py`: optional per-SKU Linear Regression and aggregate Prophet forecast.
- `io.py`: CSV input/output.
- `scripts/festival_alerts.gs`: scheduled email alerts from the Festival Matrix.

No live Google Sheets API connection is included. Workbook import/export is manual; Apps Script runs inside the Google Sheets document.

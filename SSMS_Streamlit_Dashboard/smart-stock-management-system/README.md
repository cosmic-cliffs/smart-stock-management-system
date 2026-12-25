# Smart Stock Management System (SSMS)

A data-driven inventory planning toolkit for small jewellery businesses. This repository implements the report's five phases: SKU classification and Safety Lines, trend monitoring, festival planning, KPI/dead-stock tracking, and optional machine-learning forecasts.

> **Data notice:** Included inventory and sales records are illustrative examples, not real shop data. Festival dates are editable planning placeholders and must be verified before operational use.

## Included deliverables

- `SSMS_Google_Sheets_Workbook.xlsx`: import into Google Drive and open with Google Sheets.
- `src/ssms/`: reusable Python modules for inventory, trends, festivals, analytics, CSV I/O and optional forecasting.
- `scripts/festival_alerts.gs`: Apps Script daily festival notification, with duplicate-alert prevention.
- `tests/`: starter automated tests.
- `data/sample_inventory.csv`: five illustrative SKUs across BASICS, TRENDS and TESTS tiers.
- `data/sample_weekly_sales.csv`: eight weeks of sample sales for each SKU, including growth and decline patterns.
- `data/sample_sales_log.csv`: dated illustrative transactions for testing sales and dead-stock analysis.

## Workbook setup

Upload `SSMS_Google_Sheets_Workbook.xlsx` to Google Drive, then choose **Open with → Google Sheets**. Replace sample rows, check formulas after conversion, and set up the Apps Script trigger only after confirming the Festival Matrix columns.

Workbook tabs: START HERE, SKU Master, Safety Lines, Trend Velocity, Festival Matrix, KPI Dashboard, Dead Stock Tracker, Sales Log, Weekly Sales Log, Settings.

## Python setup

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

Run tests:

```bash
pytest
```

Example:

```python
from ssms.inventory import safety_line
print(safety_line(daily_sales=2, lead_time_days=10))  # 24
```

If running directly from the repository without installing the package, set `PYTHONPATH=src` or run `pip install -e .`.

## Forecasting

- Linear Regression: use a weekly SKU dataset with `SKU_ID`, `Week`, `Units_Sold`. The helper defaults to eight weeks of data per SKU.
- Prophet: use weekly aggregate data with `date`, `sales`; the helper requires at least 26 weeks and returns a 16-week forecast by default.
- These are decision-support forecasts, not guaranteed purchase quantities. Evaluate with a time-based holdout before relying on them.

## Methodology notes

- Safety Line = average daily sales × supplier lead time × 1.2.
- Trend spike: both consecutive weekly growth rates exceed +50%; fall: both are below −30%.
- Moderate/strong spike multipliers: 1.5 / 2.0. Single/corroborated fall multipliers: 0.7 / 0.5.
- Festival order quantity = max(adjusted Safety Line × festival multiplier, 15).
- Festival status: ORDER NOW ≤28 days; PREPARE SOON ≤42 days; otherwise MONITOR.
- Dead-stock phases follow the report's >30, >90 and >120 day thresholds.

## Important implementation assumptions

1. Safety Lines are rounded up to whole units in Python; spreadsheet formulas use rounded whole units.
2. The report's KPI definitions are retained, but some require manual inputs because the source workbook has no complete COGS, inventory valuation, or stockout-day ledger.
3. Forecast accuracy as Actual / Predicted is a simple ratio, not a complete error metric. Use MAE, RMSE and WAPE for model evaluation.
4. The sample workbook uses editable 2027 festival placeholders. Verify exact dates, especially lunar-calendar observances.
5. Instagram and Google Trends signals are entered manually. Do not scrape platforms in ways that violate their terms.

## Project status

Starter implementation and Google Sheets-compatible workbook generated from the project report. Connect real shop data, validate converted spreadsheet formulas, and test the workflow before using it for purchasing decisions.


## Streamlit dashboard

Start the local dashboard from the project root:

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
streamlit run streamlit_app.py
```

Open the local URL printed in the terminal, usually `http://localhost:8501`.
The dashboard includes overview KPIs, reorder recommendations, weekly trend
signals, dead-stock review, festival planning, and data exploration. Use the
sidebar to upload inventory, weekly-sales, and sales-log CSV files.

The dead-stock view asks for verified days since stocking because sales dates
do not establish stock receipt dates. Festival dates are editable examples and
must be verified before operational use.

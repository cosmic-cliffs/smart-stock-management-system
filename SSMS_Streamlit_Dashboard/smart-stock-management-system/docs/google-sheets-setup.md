# Google Sheets Setup

1. Upload `SSMS_Google_Sheets_Workbook.xlsx` to Google Drive.
2. Open with Google Sheets and inspect each tab.
3. Replace sample SKU rows with actual inventory. Keep SKU IDs unique.
4. Enter actual sales in `Sales Log` and weekly totals in `Weekly Sales Log`.
5. Update weekly hashtag counts and Google Trends observations every Monday.
6. Enter six-week historical/current series in `Festival Matrix` columns N:Y.
7. Complete KPI supporting inputs in `KPI Dashboard`.
8. Add `scripts/festival_alerts.gs` through Extensions → Apps Script. Set a daily 8–9am trigger after testing.

The workbook includes formulas and conditional formatting. Excel-to-Sheets conversion may alter formula compatibility. Verify formula results after import. The sample dates and sales are not operational data.

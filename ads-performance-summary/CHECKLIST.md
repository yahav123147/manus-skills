# Ads Performance Summary — Checklist

## Required Inputs

- [ ] CSV or JSON file with ad performance data
- [ ] `date` column — reporting date (YYYY-MM-DD preferred)
- [ ] `spend` column — amount spent (numeric, no currency symbols)
- [ ] `impressions` column — total impressions (numeric)

## Optional Inputs (enable richer analysis)

- [ ] `link_clicks` — enables CTR calculation
- [ ] `unique_link_clicks` — enables CPC and click-based rates
- [ ] `landing_page_views` — enables LP View Rate and cost per LPV
- [ ] `purchases` — enables purchase rates and CPA
- [ ] `revenue` — enables ROAS and profit analysis
- [ ] `add_to_cart` — enables checkout funnel analysis
- [ ] `initiate_checkout` — enables checkout-to-purchase rate
- [ ] `frequency` — enables creative fatigue detection
- [ ] `ad_name` — enables per-ad breakdown within summary

## Parameters

- [ ] `period` — daily / weekly / monthly (default: weekly)
- [ ] `compare` — include period-over-period comparison (default: true)
- [ ] `top_n` — number of recommendations to generate (default: 3)

## Minimum Validation Checks

- [ ] File exists and is readable
- [ ] File has a header row with recognizable column names
- [ ] At least one row of data exists after the header
- [ ] `date` column contains parseable dates
- [ ] `spend` and `impressions` columns contain numeric values
- [ ] No negative values in spend or impressions
- [ ] At least 2 periods of data exist if comparison is enabled
- [ ] Dates span the requested period (not all on the same day for weekly/monthly)
- [ ] No duplicate rows (same date + same ad_name)
- [ ] Numeric fields do not contain currency symbols or commas (stripped automatically)

## Expected Outputs

- [ ] `report_type` — the aggregation period used
- [ ] `period` — label of the current period analyzed
- [ ] `data_quality` — total rows, available columns, missing columns, warnings
- [ ] `summary` — aggregated KPIs for the current period (spend, revenue, ROAS, CTR, CPA, etc.)
- [ ] `comparison` — period-over-period changes with direction (up/down/flat) and percentage
- [ ] `daily_breakdown` — per-day metrics within the current period
- [ ] `diagnostics` — list of findings with severity (positive/warning/critical), metric, value, threshold, message
- [ ] `bottleneck` — the weakest funnel stage with rate, benchmark, and recommendation
- [ ] `recommendations` — top N actionable items ranked by priority
- [ ] `generated_at` — ISO timestamp of report generation

## Common Failure Cases

| Failure | Cause | Fix |
|---------|-------|-----|
| "No data rows found" | Empty CSV or only headers | Ensure CSV has data rows below the header |
| "Could not parse any dates" | Date format not recognized | Use YYYY-MM-DD format, or MM/DD/YYYY, or DD/MM/YYYY |
| No comparison section in output | Only one period of data available | Add more days of data to enable period-over-period comparison |
| All metrics show as null | Column names not recognized | Check column headers against SAMPLE_DATA_SCHEMA.md normalization map |
| Warnings about missing columns | Optional columns not present | Add the missing columns to CSV, or accept reduced analysis |
| CPM/CTR show but ROAS doesn't | No `revenue` or `purchases` column | Add revenue and purchase data from CRM |
| Incorrect aggregation | Dates span multiple months for "weekly" | Ensure data covers the intended period only |
| Creative fatigue not detected | No `frequency` column | Add frequency data from Meta Ads export |
| Bottleneck shows wrong stage | Insufficient data at some stages | Ensure all funnel stages have data (clicks, LPV, purchases) |
| Currency symbols in numbers | Raw export not cleaned | Script auto-strips $, ₪, €, £ — but verify unusual symbols |

# Data Source Notes — Shared Reference

## Supported Input Formats

### 1. CSV (Primary)
- **Preferred format** for first implementation
- Standard comma-separated values with header row
- UTF-8 encoding (important for non-ASCII ad names)
- Fields may be quoted if they contain commas or special characters

### 2. JSON (Secondary)
- Array of objects, one per row
- Each object has field names as keys
- Numeric values should be numbers (not strings)

### 3. Connector-fed Normalized Data (Future)
- API-provided data that has already been normalized
- Same field names as CSV schema
- May arrive as streaming JSON or batch

## Field Name Normalization

Ad platform exports use inconsistent naming. Normalize to these canonical names:

| Platform Export Name | Normalized Field |
|---------------------|-----------------|
| `Amount spent (USD)` / `Amount Spent` / `spend` | `spend` |
| `Results` / `Purchase` / `Conversions` | `purchases` |
| `Cost per result` / `Cost per Purchase` | `cost_per_result` |
| `Purchase conversion value` / `Revenue` | `revenue` |
| `Impressions` | `impressions` |
| `CPM (cost per 1,000 impressions)` | `cpm` |
| `CTR (all)` | `ctr` |
| `CTR (link click-through rate)` | `link_ctr` |
| `Link clicks` | `link_clicks` |
| `Unique link clicks` | `unique_link_clicks` |
| `Cost per unique link click` | `cost_per_unique_link_click` |
| `Landing page views` | `landing_page_views` |
| `Cost per landing page view` | `cost_per_landing_page_view` |
| `Adds to cart` / `Add to Cart` | `add_to_cart` |
| `Checkouts initiated` / `Initiate Checkout` | `initiate_checkout` |
| `Frequency` | `frequency` |
| `Ad name` / `Ad Name` | `ad_name` |
| `Ad set name` / `Ad Set Name` | `ad_set_name` |
| `Campaign name` / `Campaign Name` | `campaign_name` |
| `Day` / `Date` / `Reporting starts` | `date` |

## Date Handling

- Expect dates in `YYYY-MM-DD` format (ISO 8601)
- Also accept `MM/DD/YYYY` and `DD/MM/YYYY` (auto-detect or configure)
- Scripts should parse dates and sort chronologically
- Weeks are Monday–Sunday (ISO standard)

## Common Data Quality Issues

| Issue | Detection | Handling |
|-------|-----------|---------|
| Missing columns | Column not in header | Skip derived metrics that depend on it. Log warning. |
| Empty/null values | Cell is empty or "N/A" | Treat as 0 for aggregation. Treat as null for ratio calculation. |
| String in numeric field | Non-numeric value in spend/impressions | Strip currency symbols and commas, then parse. If still invalid, skip row. |
| Duplicate rows | Same date + ad_name + campaign | Deduplicate by keeping last occurrence. Warn. |
| Negative values | spend < 0 or impressions < 0 | Flag and exclude from analysis. Likely refund or data error. |
| Currency symbols | `$`, `₪`, `€` in numeric fields | Strip before parsing. |
| Thousands separators | `1,234.56` or `1.234,56` | Detect locale format and normalize. |

## Attribution Caveats

- **Meta Ads attribution windows** vary (1-day click, 7-day click, 1-day view, etc.)
- Revenue reported by Meta may not match actual revenue (attribution model differences)
- CRM/accounting revenue is more accurate for profit calculations
- When both are available, prefer CRM revenue for business metrics (ROAS, profit)
- Use platform revenue for platform-level optimization decisions (which ad to scale)

## Multi-Account / Multi-Campaign Notes

- Data may contain rows from multiple campaigns, ad sets, or ads
- Always group by the appropriate level before aggregation
- Campaign-level metrics should not be compared to ad-level metrics
- When ranking ads, only compare ads within the same campaign or with similar objectives

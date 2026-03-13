# Metric Definitions — Shared Reference

## Primary Metrics (from ad platform export)

| Metric | Field Name | Type | Required | Description |
|--------|-----------|------|----------|-------------|
| Spend | `spend` | float | **Yes** | Total amount spent in local currency |
| Revenue | `revenue` | float | No | Total attributed revenue (may include VAT) |
| Purchases | `purchases` | float | No | Number of purchase/conversion events |
| Impressions | `impressions` | int | **Yes** | Total ad impressions served |
| CPM | `cpm` | float | Derived | Cost per 1,000 impressions |
| CTR | `ctr` | float | Derived | Click-through rate (all clicks) |
| Link Clicks | `link_clicks` | int | No | Clicks on the ad link |
| Link CTR | `link_ctr` | float | Derived | Link click-through rate |
| Unique Link Clicks | `unique_link_clicks` | int | No | Unique users who clicked the link |
| Cost per Unique Link Click | `cost_per_unique_link_click` | float | Derived | Spend / unique link clicks |
| Landing Page Views | `landing_page_views` | int | No | Users who loaded the landing page |
| Cost per Landing Page View | `cost_per_landing_page_view` | float | Derived | Spend / landing page views |
| Add to Cart | `add_to_cart` | int | No | Add-to-cart events |
| Initiate Checkout | `initiate_checkout` | int | No | Checkout initiation events |
| Frequency | `frequency` | float | No | Average times each person saw the ad |

## Derived Metrics (calculated from primary)

| Metric | Formula | Requires |
|--------|---------|----------|
| CPM | `(spend / impressions) * 1000` | spend, impressions |
| CTR (all) | `(link_clicks / impressions) * 100` | link_clicks, impressions |
| Link CTR | `(link_clicks / impressions) * 100` | link_clicks, impressions |
| CPC (unique) | `spend / unique_link_clicks` | spend, unique_link_clicks |
| Cost per LPV | `spend / landing_page_views` | spend, landing_page_views |
| ROAS | `revenue / spend` | revenue, spend |
| Cost per Result | `spend / purchases` | spend, purchases |
| LP View Rate | `(landing_page_views / unique_link_clicks) * 100` | landing_page_views, unique_link_clicks |
| Purchase Rate (from LPV) | `(purchases / landing_page_views) * 100` | purchases, landing_page_views |
| Purchase Rate (from click) | `(purchases / unique_link_clicks) * 100` | purchases, unique_link_clicks |
| ATC Rate (from LPV) | `(add_to_cart / landing_page_views) * 100` | add_to_cart, landing_page_views |
| Checkout Rate (from ATC) | `(initiate_checkout / add_to_cart) * 100` | initiate_checkout, add_to_cart |
| Purchase Rate (from checkout) | `(purchases / initiate_checkout) * 100` | purchases, initiate_checkout |

## Division-by-Zero Rule

All derived metrics: if denominator is 0 or missing, result = `null` (not 0, not error).

## Currency Notes

- All monetary values are in the source currency (usually local currency).
- Revenue may or may not include VAT depending on the source. Document this per-client.
- Scripts should not assume a specific currency symbol.

## Aggregation Rules

When aggregating across days or ads:

| Metric Type | Aggregation |
|-------------|-------------|
| Spend, Revenue, Purchases, Impressions, Clicks | **Sum** |
| CPM, CTR, CPC, ROAS, Cost per Result | **Recalculate from summed components** |
| Frequency | **Weighted average** (or re-derive from reach if available) |

**Never average ratios directly.** Always sum the numerator and denominator first, then divide.

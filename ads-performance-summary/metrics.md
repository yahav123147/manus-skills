# Ads Performance Summary — Metrics Reference

## Metrics This Skill Produces

### Always Available (require only spend + impressions)

| Metric | Formula |
|--------|---------|
| Total Spend | sum(spend) |
| CPM | (sum(spend) / sum(impressions)) * 1000 |

### Available with Click Data

| Metric | Requires | Formula |
|--------|----------|---------|
| CTR | link_clicks, impressions | (sum(link_clicks) / sum(impressions)) * 100 |
| CPC (unique) | spend, unique_link_clicks | sum(spend) / sum(unique_link_clicks) |
| Total Clicks | link_clicks | sum(link_clicks) |
| Total Unique Clicks | unique_link_clicks | sum(unique_link_clicks) |

### Available with Landing Page Data

| Metric | Requires | Formula |
|--------|----------|---------|
| LP View Rate | landing_page_views, unique_link_clicks | (sum(lpv) / sum(ulc)) * 100 |
| Cost per LPV | spend, landing_page_views | sum(spend) / sum(lpv) |
| Total LPV | landing_page_views | sum(landing_page_views) |

### Available with Conversion Data

| Metric | Requires | Formula |
|--------|----------|---------|
| ROAS | revenue, spend | sum(revenue) / sum(spend) |
| Cost per Result | spend, purchases | sum(spend) / sum(purchases) |
| Purchase Rate (from LPV) | purchases, landing_page_views | (sum(purchases) / sum(lpv)) * 100 |
| Purchase Rate (from click) | purchases, unique_link_clicks | (sum(purchases) / sum(ulc)) * 100 |
| Total Revenue | revenue | sum(revenue) |
| Total Purchases | purchases | sum(purchases) |

### Available with Checkout Funnel Data

| Metric | Requires | Formula |
|--------|----------|---------|
| ATC Rate | add_to_cart, landing_page_views | (sum(atc) / sum(lpv)) * 100 |
| Checkout Rate | initiate_checkout, add_to_cart | (sum(ic) / sum(atc)) * 100 |
| Purchase Rate (from checkout) | purchases, initiate_checkout | (sum(p) / sum(ic)) * 100 |

### Engagement Metrics

| Metric | Requires | Formula |
|--------|----------|---------|
| Avg Frequency | frequency | weighted average or last value |

## Period-over-Period Changes

For each metric above, when comparison is enabled:

```
change_absolute = current_period_value - previous_period_value
change_percent = ((current - previous) / previous) * 100
direction = "up" if change > 0 else "down" if change < 0 else "flat"
```

Thresholds for flagging:
- **Significant improvement**: change > +10%
- **Significant decline**: change < -10%
- **Stable**: change between -10% and +10%

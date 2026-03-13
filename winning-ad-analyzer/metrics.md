# Winning Ad Analyzer — Metrics Reference

## Ranking Metrics

These metrics are computed per ad (or per group_by level) for ranking:

### Business Outcome Metrics (Highest Priority)

| Metric | Formula | Better = | Min Data |
|--------|---------|----------|----------|
| ROAS | sum(revenue) / sum(spend) | Higher | spend >= 50, purchases >= 3 |
| Cost per Result | sum(spend) / sum(purchases) | Lower | spend >= 50, purchases >= 3 |
| Total Purchases | sum(purchases) | Higher | spend >= 50, purchases >= 3 |
| Total Revenue | sum(revenue) | Higher | spend >= 50, purchases >= 1 |

### Engagement Metrics (Secondary Priority)

| Metric | Formula | Better = | Min Data |
|--------|---------|----------|----------|
| CTR | sum(link_clicks) / sum(impressions) * 100 | Higher | impressions >= 1000 |
| CPC (unique) | sum(spend) / sum(unique_link_clicks) | Lower | unique_link_clicks >= 10 |
| Total LPV | sum(landing_page_views) | Higher | impressions >= 1000 |
| Cost per LPV | sum(spend) / sum(landing_page_views) | Lower | landing_page_views >= 10 |

### Efficiency Metrics (Tertiary)

| Metric | Formula | Better = | Min Data |
|--------|---------|----------|----------|
| LP View Rate | sum(lpv) / sum(ulc) * 100 | Higher | unique_link_clicks >= 10 |
| Purchase Rate (from LPV) | sum(purchases) / sum(lpv) * 100 | Higher | lpv >= 10, purchases >= 1 |

## Composite Score

When an overall winner is needed, compute a weighted composite:

```
composite_score = (
    roas_normalized * 0.35 +
    cpa_normalized * 0.25 +
    purchases_normalized * 0.20 +
    ctr_normalized * 0.10 +
    lpv_rate_normalized * 0.10
)
```

Where `_normalized` = (value - min) / (max - min) for "higher is better" metrics, inverted for "lower is better."

An overall winner is only declared if:
- At least 3 ads qualify on all dimensions
- The winner's composite score is > 10% ahead of second place
- The winner meets ALL minimum thresholds

Otherwise, output: "No clear overall winner — see per-dimension rankings."

## Statistical Confidence Notes

These are heuristic thresholds, not formal statistical tests:

| Sample Size | Confidence Level |
|-------------|-----------------|
| < 3 purchases | Very low — do not trust ratios |
| 3-10 purchases | Low — directional only |
| 10-30 purchases | Moderate — reasonable for decisions |
| 30+ purchases | High — reliable for optimization |

Always show the sample size alongside any metric to let the user judge reliability.

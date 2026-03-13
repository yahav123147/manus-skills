---
name: Winning Ad Analyzer
description: Identify strongest and weakest ads by multiple business-relevant dimensions with sample-size validation
version: 1.0.0
author: yahav
---

# Winning Ad Analyzer

## Purpose

Rank ads by multiple business-relevant dimensions, enforce minimum sample thresholds, detect misleading winners, and classify each ad into action categories: scale, monitor, pause, or retest.

## Trigger

Use this skill when the user asks to:
- "Which ad is winning?"
- "What should I scale?"
- "Which ads should I pause?"
- "Rank my ads"
- "Show me ad performance comparison"
- "Which creative is best?"

## Input

### Required

A normalized CSV or JSON file containing ad performance data with at least:
- `ad_name` — unique ad identifier
- `spend` — amount spent
- `impressions` — total impressions

### Optional (enables richer ranking)

See `../shared-ads-metrics/metric-definitions.md` for the full field list. More columns = more ranking dimensions.

### Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `min_spend` | `50` | Minimum spend to qualify for ranking |
| `min_impressions` | `1000` | Minimum impressions to qualify |
| `min_purchases` | `3` | Minimum purchases to qualify for ROAS/CPA ranking |
| `group_by` | `ad_name` | Grouping level: `ad_name`, `ad_set_name`, `campaign_name` |

## Workflow

1. **Load data** — Read CSV/JSON. Validate columns.
2. **Normalize** — Map column names to canonical fields.
3. **Aggregate** — Group by `group_by` field. Sum volume metrics, recalculate ratios.
4. **Filter** — Apply minimum thresholds. Flag ads below thresholds as "insufficient data."
5. **Rank** — Rank qualifying ads on each dimension (see Ranking Dimensions below).
6. **Detect misleading winners** — Flag ads with technically good ratios but tiny sample.
7. **Classify** — Assign each ad an action: scale / monitor / pause / retest.
8. **Output** — Emit structured ranking (see `output-format.md`).

## Ranking Dimensions

Each ad is ranked on these dimensions (when data is available):

| Dimension | Metric | Better = | Requires |
|-----------|--------|----------|----------|
| Most Results | purchases | Higher | purchases |
| Best Cost per Result | spend / purchases | Lower | spend, purchases |
| Highest CTR | link_clicks / impressions | Higher | link_clicks, impressions |
| Highest Link CTR | link_clicks / impressions | Higher | link_clicks, impressions |
| Most LPV | landing_page_views | Higher | landing_page_views |
| Lowest Cost per LPV | spend / landing_page_views | Lower | spend, landing_page_views |
| Best ROAS | revenue / spend | Higher | revenue, spend |
| Best CPC (unique) | spend / unique_link_clicks | Lower | spend, unique_link_clicks |

## Minimum Threshold Logic

An ad must meet ALL applicable thresholds to be ranked on a given dimension:

| Dimension | Required Minimums |
|-----------|------------------|
| Most Results | min_spend, min_purchases |
| Best Cost per Result | min_spend, min_purchases |
| Best ROAS | min_spend, min_purchases |
| Highest CTR | min_spend, min_impressions |
| Most LPV | min_spend, min_impressions |
| Lowest Cost per LPV | min_spend, min_impressions |
| Best CPC | min_spend, min_impressions |

Ads below threshold are labeled `"insufficient_data"` and excluded from rankings but still listed in output.

## Misleading Winner Detection

An ad is flagged as a misleading winner if:

```
(purchases <= 3 AND roas > 3.0)    → "High ROAS on tiny sample — not reliable"
(purchases == 1 AND cpa < target)  → "Single conversion — may be random"
(spend < 100 AND ctr > 3.0)        → "High CTR on minimal exposure — needs more data"
(impressions < 2000 AND any metric is best) → "Not enough impressions to be statistically meaningful"
```

These ads are still shown in rankings but with a `misleading_winner: true` flag and explanation.

## Ad Classification

Each ad is classified based on aggregate performance:

| Class | Criteria | Action |
|-------|----------|--------|
| **Scale** | ROAS > target AND purchases >= min_purchases AND CPA within target | Increase budget 15-20% per day |
| **Monitor** | Metrics are borderline (within 20% of thresholds) | Keep running, check again in 3-5 days |
| **Pause** | ROAS < 1.0 OR CPA > 2x target, with sufficient data | Stop spending immediately |
| **Retest** | Insufficient data (below thresholds) | Small budget test for 3-5 more days |

If ROAS/CPA targets are not provided, use these defaults:
- ROAS target: 2.0
- CPA target: median CPA across all qualifying ads

## Business Rules

1. **Never treat CTR alone as proof of a winner.** High CTR with no conversions means the ad attracts clicks but doesn't sell.
2. **Never treat one conversion on tiny spend as a winner.** Statistical noise can produce any result with n=1.
3. **Prefer business outcome metrics over vanity metrics.** Ranking priority: ROAS > Cost per Result > Purchases > CTR.
4. **Distinguish levels.** Ad-level comparison is only valid within the same campaign or objective.
5. **Flag level mismatches.** If data contains mixed campaign objectives, warn the user.

## Script

A helper Python script is available at `scripts/rank_ads.py`.

```bash
python scripts/rank_ads.py --input data.csv --min-spend 50 --min-purchases 3
```

## Output

See `output-format.md` for the full output specification.

## Examples

See `examples.md` for sample inputs and outputs.

## References

- `../shared-ads-metrics/metric-definitions.md` — All metric formulas
- `../shared-ads-metrics/diagnostic-rules.md` — Diagnostic decision tree
- `../shared-ads-metrics/data-source-notes.md` — Data format and normalization

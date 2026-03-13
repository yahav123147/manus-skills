---
name: Ads Performance Summary
description: Analyze advertising performance data and produce daily, weekly, and monthly summaries with diagnostics
version: 1.0.0
author: yahav
---

# Ads Performance Summary

## Purpose

Analyze normalized ad performance data (CSV or JSON) and produce structured summaries at daily, weekly, and monthly granularity. Identify bottlenecks, compare periods, and generate actionable recommendations.

## Trigger

Use this skill when the user asks to:
- "Summarize my ad performance"
- "How did my ads do this week?"
- "Give me a monthly report"
- "What's working and what's not?"
- "Analyze my campaign data"

## Input

### Required

A normalized CSV or JSON file containing ad performance data. At minimum:
- `date` — reporting date (YYYY-MM-DD)
- `spend` — amount spent
- `impressions` — total impressions

### Optional (enables richer analysis)

See `../shared-ads-metrics/metric-definitions.md` for the full field list. The skill degrades gracefully when optional columns are missing — it calculates only the metrics that the available data supports.

### Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `period` | `weekly` | Aggregation period: `daily`, `weekly`, `monthly` |
| `compare` | `true` | Include period-over-period comparison |
| `top_n` | `3` | Number of recommendations to generate |

## Workflow

1. **Load data** — Read CSV/JSON. Validate columns. Warn about missing optional fields.
2. **Normalize** — Map column names to canonical fields (see `../shared-ads-metrics/data-source-notes.md`).
3. **Aggregate** — Group by period (day/week/month). Sum volume metrics, recalculate ratios.
4. **Compare** — Calculate period-over-period changes (day-over-day, week-over-week, month-over-month).
5. **Diagnose** — Apply diagnostic rules (see `../shared-ads-metrics/diagnostic-rules.md`). Identify the funnel bottleneck.
6. **Recommend** — Generate top N actionable recommendations ranked by revenue impact.
7. **Output** — Emit structured summary (see `output-format.md`).

## Metric Calculations

All metric formulas are defined in `../shared-ads-metrics/metric-definitions.md`.

Key rules:
- **Never average ratios.** Sum numerator and denominator, then divide.
- **Division by zero = null**, not 0 or error.
- **Missing columns = skip** the metrics that depend on them.

## Diagnostic Logic

Full diagnostic decision tree is in `../shared-ads-metrics/diagnostic-rules.md`.

Summary of bottleneck detection:

| Symptom | Likely Bottleneck |
|---------|------------------|
| Low CTR (< 0.8%) | Creative or audience problem |
| Good CTR + low LP View Rate (< 50%) | Page load, redirects, or click quality |
| Good LP View Rate + low Purchase Rate (< 2%) | Landing page, offer, or audience mismatch |
| Rising frequency + declining results | Creative fatigue |
| Spend up > 30% + ROAS down > 15% | Scaling too fast |

## Script

A helper Python script is available at `scripts/analyze_ads_performance.py`. It can be run standalone or invoked by the agent.

```bash
python scripts/analyze_ads_performance.py --input data.csv --period weekly --compare
```

## Output

See `output-format.md` for the full output specification.

## Examples

See `examples.md` for sample inputs and outputs.

## References

- `../shared-ads-metrics/metric-definitions.md` — All metric formulas
- `../shared-ads-metrics/diagnostic-rules.md` — Diagnostic decision tree
- `../shared-ads-metrics/data-source-notes.md` — Data format and normalization

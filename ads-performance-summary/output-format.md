# Ads Performance Summary — Output Format

## JSON Output Structure

```json
{
  "report_type": "weekly",
  "period": {
    "start": "2026-03-03",
    "end": "2026-03-09",
    "label": "Week of Mar 3-9, 2026"
  },
  "previous_period": {
    "start": "2026-02-24",
    "end": "2026-03-02",
    "label": "Week of Feb 24 - Mar 2, 2026"
  },
  "data_quality": {
    "total_rows": 42,
    "date_range": "2026-02-24 to 2026-03-09",
    "available_columns": ["spend", "impressions", "link_clicks", "..."],
    "missing_columns": ["add_to_cart", "initiate_checkout"],
    "warnings": ["Missing 'frequency' column — creative fatigue detection unavailable"]
  },
  "summary": {
    "spend": 12500.0,
    "revenue": 38000.0,
    "purchases": 84,
    "impressions": 520000,
    "roas": 3.04,
    "cost_per_result": 148.81,
    "cpm": 24.04,
    "ctr": 1.92,
    "unique_link_clicks": 4200,
    "cost_per_unique_link_click": 2.98,
    "landing_page_views": 3100,
    "cost_per_landing_page_view": 4.03,
    "lp_view_rate": 73.81,
    "purchase_rate_from_lpv": 2.71,
    "purchase_rate_from_click": 2.0
  },
  "comparison": {
    "spend": {"current": 12500, "previous": 11200, "change_pct": 11.6, "direction": "up"},
    "revenue": {"current": 38000, "previous": 33000, "change_pct": 15.2, "direction": "up"},
    "roas": {"current": 3.04, "previous": 2.95, "change_pct": 3.1, "direction": "up"},
    "cost_per_result": {"current": 148.81, "previous": 155.56, "change_pct": -4.3, "direction": "down"},
    "ctr": {"current": 1.92, "previous": 1.78, "change_pct": 7.9, "direction": "up"}
  },
  "daily_breakdown": [
    {
      "date": "2026-03-03",
      "spend": 1800,
      "revenue": 5200,
      "purchases": 12,
      "roas": 2.89,
      "ctr": 1.85
    }
  ],
  "diagnostics": [
    {
      "severity": "positive",
      "metric": "ctr",
      "value": 1.92,
      "threshold": 1.5,
      "message": "CTR is strong at 1.92% (threshold: 1.5%). Creative is engaging the audience."
    },
    {
      "severity": "warning",
      "metric": "purchase_rate_from_lpv",
      "value": 2.71,
      "threshold": 5.0,
      "message": "Purchase rate from landing page views is 2.71% (target: 5%). Landing page or offer may need improvement."
    }
  ],
  "bottleneck": {
    "stage": "Landing Page → Purchase",
    "rate": 2.71,
    "benchmark": 5.0,
    "message": "The largest drop-off is between landing page views and purchases. Focus optimization here for maximum revenue impact."
  },
  "recommendations": [
    {
      "priority": 1,
      "action": "Improve landing page conversion",
      "reason": "Purchase rate from LPV is 2.71% vs 5% benchmark — biggest revenue lever",
      "steps": [
        "Test stronger headline / value proposition",
        "Add social proof above the fold",
        "Simplify the CTA and reduce form fields"
      ]
    },
    {
      "priority": 2,
      "action": "Continue scaling current creative",
      "reason": "CTR is strong at 1.92% and improving week-over-week",
      "steps": [
        "Increase daily budget by 15-20%",
        "Monitor frequency — pause if > 3.0",
        "Prepare backup creatives for rotation"
      ]
    },
    {
      "priority": 3,
      "action": "Monitor cost per result trend",
      "reason": "CPA improved 4.3% this week but spend increased 11.6%",
      "steps": [
        "Track CPA daily for the next 5 days",
        "If CPA rises > 10% from current, reduce budget increment",
        "Consider narrowing audience if CPA spikes"
      ]
    }
  ],
  "generated_at": "2026-03-10T08:00:00Z"
}
```

## Human-Readable Output

When presenting to a user, format as:

```
## Ad Performance Summary — Week of Mar 3-9, 2026

### Quick Numbers
| Metric | This Week | Last Week | Change |
|--------|-----------|-----------|--------|
| Spend | $12,500 | $11,200 | ↑ 11.6% |
| Revenue | $38,000 | $33,000 | ↑ 15.2% |
| ROAS | 3.04 | 2.95 | ↑ 3.1% |
| Purchases | 84 | 72 | ↑ 16.7% |
| Cost/Result | $148.81 | $155.56 | ↓ 4.3% |
| CTR | 1.92% | 1.78% | ↑ 7.9% |

### Diagnostics
✅ CTR is strong (1.92%)
⚠️ Purchase rate from LPV is below target (2.71% vs 5%)

### Bottleneck
Landing Page → Purchase (2.71% vs 5% benchmark)

### Top 3 Recommendations
1. **Improve landing page conversion** — biggest revenue lever
2. **Continue scaling current creative** — CTR is strong and improving
3. **Monitor cost per result** — watch for CPA creep as spend increases
```

## Output Modes

| Mode | Description | Use Case |
|------|-------------|----------|
| `json` | Full structured JSON | Script consumption, dashboards, APIs |
| `text` | Formatted markdown text | Chat responses, WhatsApp, reports |
| `table` | KPI table only | Quick status check |

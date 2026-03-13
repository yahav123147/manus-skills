# Winning Ad Analyzer — Output Format

## JSON Output Structure

```json
{
  "analysis_level": "ad_name",
  "total_ads": 8,
  "qualifying_ads": 5,
  "insufficient_data_ads": 3,
  "thresholds": {
    "min_spend": 50,
    "min_impressions": 1000,
    "min_purchases": 3
  },
  "rankings": {
    "best_roas": [
      {"ad_name": "Video A", "roas": 4.2, "spend": 1200, "purchases": 18, "confidence": "high"},
      {"ad_name": "Carousel C", "roas": 3.1, "spend": 800, "purchases": 9, "confidence": "moderate"}
    ],
    "best_cost_per_result": [
      {"ad_name": "Video A", "cost_per_result": 66.67, "spend": 1200, "purchases": 18, "confidence": "high"},
      {"ad_name": "UGC B", "cost_per_result": 85.00, "spend": 510, "purchases": 6, "confidence": "moderate"}
    ],
    "most_purchases": [
      {"ad_name": "Video A", "purchases": 18, "spend": 1200, "revenue": 5040},
      {"ad_name": "Carousel C", "purchases": 9, "spend": 800, "revenue": 2480}
    ],
    "highest_ctr": [
      {"ad_name": "Story D", "ctr": 3.2, "impressions": 8500, "link_clicks": 272},
      {"ad_name": "Video A", "ctr": 2.4, "impressions": 15000, "link_clicks": 360}
    ],
    "best_cpc": [
      {"ad_name": "Video A", "cost_per_unique_link_click": 3.87, "unique_link_clicks": 310},
      {"ad_name": "UGC B", "cost_per_unique_link_click": 4.25, "unique_link_clicks": 120}
    ]
  },
  "overall_winner": {
    "ad_name": "Video A",
    "composite_score": 0.87,
    "reason": "Best ROAS (4.2), lowest CPA ($66.67), most purchases (18). Leads on 3/5 dimensions with high confidence.",
    "declared": true
  },
  "classifications": [
    {
      "ad_name": "Video A",
      "class": "scale",
      "spend": 1200,
      "roas": 4.2,
      "purchases": 18,
      "cost_per_result": 66.67,
      "recommendation": "Increase budget 15-20% per day. Strong performer across all dimensions."
    },
    {
      "ad_name": "UGC B",
      "class": "monitor",
      "spend": 510,
      "roas": 2.1,
      "purchases": 6,
      "cost_per_result": 85.0,
      "recommendation": "Borderline performance. Run for 3-5 more days before scaling."
    },
    {
      "ad_name": "Static E",
      "class": "pause",
      "spend": 400,
      "roas": 0.8,
      "purchases": 4,
      "cost_per_result": 100.0,
      "recommendation": "ROAS below 1.0 with sufficient data. Pause and reallocate budget."
    },
    {
      "ad_name": "Test F",
      "class": "retest",
      "spend": 35,
      "roas": null,
      "purchases": 0,
      "cost_per_result": null,
      "recommendation": "Insufficient data. Allocate small budget ($50-100) for 3-5 days."
    }
  ],
  "misleading_winners": [
    {
      "ad_name": "Reel G",
      "metric": "roas",
      "value": 8.0,
      "spend": 30,
      "purchases": 1,
      "reason": "Single conversion on $30 spend — ROAS is not reliable at this sample size."
    }
  ],
  "action_summary": {
    "scale": ["Video A"],
    "monitor": ["UGC B", "Carousel C"],
    "pause": ["Static E"],
    "retest": ["Test F", "Reel G", "Image H"]
  },
  "generated_at": "2026-03-10T08:00:00Z"
}
```

## Human-Readable Output

```
## Ad Rankings — March 3-9, 2026
8 ads analyzed | 5 qualifying | 3 insufficient data

### Overall Winner: Video A
ROAS 4.2 | CPA $66.67 | 18 purchases | CTR 2.4%
→ Leads on 3 of 5 ranking dimensions with high confidence

### Rankings by Dimension

**Best ROAS:**
1. Video A — 4.2 (18 purchases, $1,200 spend) ✅
2. Carousel C — 3.1 (9 purchases, $800 spend)

**Lowest Cost per Result:**
1. Video A — $66.67 (18 purchases) ✅
2. UGC B — $85.00 (6 purchases)

**Highest CTR:**
1. Story D — 3.2% (8,500 impressions)
2. Video A — 2.4% (15,000 impressions)

### Action Plan

| Ad | Class | Action |
|----|-------|--------|
| Video A | 🟢 Scale | Increase budget 15-20% per day |
| UGC B | 🟡 Monitor | Run 3-5 more days before scaling |
| Carousel C | 🟡 Monitor | Run 3-5 more days before scaling |
| Static E | 🔴 Pause | ROAS 0.8 — stop spending |
| Test F | 🔵 Retest | Need more data ($50-100 for 3-5 days) |
| Reel G | 🔵 Retest | Need more data ($50-100 for 3-5 days) |
| Image H | 🔵 Retest | Need more data ($50-100 for 3-5 days) |

### ⚠️ Misleading Winners
- **Reel G**: ROAS 8.0 looks amazing but it's 1 purchase on $30 spend — not reliable
```

## Output Modes

| Mode | Description |
|------|-------------|
| `json` | Full structured JSON |
| `text` | Formatted markdown |
| `table` | Classification table only |

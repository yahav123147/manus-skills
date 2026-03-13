# Ads Performance Summary — Examples

## Example 1: Full Weekly Summary

### Input CSV

```csv
date,campaign_name,ad_set_name,ad_name,spend,impressions,link_clicks,unique_link_clicks,landing_page_views,purchases,revenue,frequency
2026-03-03,Spring Sale,Lookalike 1%,Video A,450,12000,280,240,185,4,1800,1.2
2026-03-03,Spring Sale,Interest,Carousel B,350,9500,180,155,110,2,900,1.1
2026-03-04,Spring Sale,Lookalike 1%,Video A,480,13000,310,265,200,5,2200,1.3
2026-03-04,Spring Sale,Interest,Carousel B,320,8800,165,142,98,1,450,1.2
2026-03-05,Spring Sale,Lookalike 1%,Video A,500,14200,340,290,220,6,2800,1.4
2026-03-05,Spring Sale,Interest,Carousel B,380,10200,195,168,125,3,1350,1.3
```

### Command

```bash
python scripts/analyze_ads_performance.py --input data.csv --period daily --compare
```

### Expected Output (abbreviated)

```json
{
  "report_type": "daily",
  "summary": {
    "spend": 2480,
    "revenue": 9500,
    "purchases": 21,
    "roas": 3.83,
    "ctr": 2.17,
    "cost_per_result": 118.10
  },
  "diagnostics": [
    {"severity": "positive", "metric": "ctr", "value": 2.17, "message": "CTR is strong"},
    {"severity": "positive", "metric": "roas", "value": 3.83, "message": "ROAS above typical targets"}
  ],
  "recommendations": [
    {"priority": 1, "action": "Scale Video A — outperforming Carousel B on ROAS and volume"}
  ]
}
```

## Example 2: Minimal Data (spend + impressions only)

### Input CSV

```csv
date,spend,impressions
2026-03-01,500,15000
2026-03-02,520,16200
2026-03-03,480,14800
```

### Expected Output

```json
{
  "summary": {
    "spend": 1500,
    "impressions": 46000,
    "cpm": 32.61
  },
  "data_quality": {
    "missing_columns": ["link_clicks", "unique_link_clicks", "landing_page_views", "purchases", "revenue"],
    "warnings": [
      "Only spend and impressions available. Cannot calculate CTR, ROAS, or conversion metrics.",
      "Add click and conversion columns for full analysis."
    ]
  },
  "diagnostics": [
    {"severity": "info", "metric": "cpm", "value": 32.61, "message": "CPM is within normal range (< 40)"}
  ],
  "recommendations": [
    {"priority": 1, "action": "Add conversion tracking to enable full funnel analysis"}
  ]
}
```

## Example 3: Detecting Creative Fatigue

### Input CSV (2 weeks, frequency rising)

```csv
date,spend,impressions,link_clicks,purchases,revenue,frequency
2026-02-24,400,12000,240,6,2400,1.5
2026-02-25,420,12500,250,7,2800,1.6
2026-02-26,410,12200,235,5,2000,1.7
2026-02-27,430,12800,245,6,2400,1.8
2026-02-28,440,13000,230,5,2000,2.0
2026-03-01,450,12500,210,4,1600,2.3
2026-03-02,460,12000,195,3,1200,2.6
2026-03-03,470,11500,180,3,1200,2.9
2026-03-04,480,11000,170,2,800,3.2
2026-03-05,490,10500,160,2,800,3.5
```

### Expected Diagnostics

```json
{
  "diagnostics": [
    {
      "severity": "warning",
      "metric": "frequency",
      "value": 3.5,
      "message": "Frequency is 3.5 and rising. CTR declined from 2.0% to 1.52%. Likely creative fatigue."
    },
    {
      "severity": "critical",
      "metric": "roas",
      "value": 1.63,
      "message": "ROAS dropped from 3.45 (week 1) to 1.63 (week 2) — a 53% decline."
    }
  ],
  "recommendations": [
    {"priority": 1, "action": "Rotate creatives immediately — fatigue is severe"},
    {"priority": 2, "action": "Test new audiences to reset frequency"},
    {"priority": 3, "action": "Reduce daily spend until new creative is ready"}
  ]
}
```

## Example 4: Bottleneck Identification

### Scenario
- CTR: 2.1% (good)
- LP View Rate: 45% (poor)
- Purchase Rate from LPV: 4.5% (moderate)

### Expected Bottleneck

```json
{
  "bottleneck": {
    "stage": "Click → Landing Page View",
    "rate": 45.0,
    "benchmark": 70.0,
    "message": "55% of clickers never reach the landing page. Check page load speed, mobile experience, and redirect chains."
  }
}
```

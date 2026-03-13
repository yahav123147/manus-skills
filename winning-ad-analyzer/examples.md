# Winning Ad Analyzer — Examples

## Example 1: Clear Winner with Diverse Ads

### Input CSV

```csv
date,ad_name,spend,impressions,link_clicks,unique_link_clicks,landing_page_views,purchases,revenue
2026-03-03,Video Hero,200,6000,144,120,95,3,1200
2026-03-04,Video Hero,220,6500,162,135,108,4,1600
2026-03-05,Video Hero,210,6200,155,130,100,4,1600
2026-03-03,Carousel Products,180,5500,110,95,60,1,400
2026-03-04,Carousel Products,190,5800,116,100,65,2,800
2026-03-05,Carousel Products,185,5600,112,97,62,1,400
2026-03-03,UGC Testimonial,150,4200,88,75,58,2,900
2026-03-04,UGC Testimonial,160,4500,95,82,63,2,800
2026-03-05,UGC Testimonial,155,4300,92,78,60,3,1350
2026-03-03,Static Banner,100,3000,30,26,15,0,0
2026-03-04,Static Banner,100,3200,32,28,17,0,0
2026-03-05,Static Banner,100,3100,31,27,16,0,0
```

### Command

```bash
python scripts/rank_ads.py --input data.csv --min-spend 50 --min-purchases 3
```

### Expected Classification

```
Video Hero       → Scale   (ROAS 6.98, CPA $57.27, 11 purchases)
UGC Testimonial  → Monitor (ROAS 6.56, CPA $66.43, 7 purchases — borderline)
Carousel Products → Monitor (ROAS 2.88, CPA $138.75, 4 purchases — weak but data)
Static Banner    → Pause   (0 purchases on $300 spend — no conversions)
```

## Example 2: No Clear Winner

### Input CSV

```csv
date,ad_name,spend,impressions,link_clicks,purchases,revenue
2026-03-03,Ad A,500,15000,300,5,2000
2026-03-03,Ad B,480,14000,350,4,2100
2026-03-03,Ad C,520,16000,280,6,1900
```

### Expected Output

```json
{
  "overall_winner": {
    "declared": false,
    "reason": "No clear overall winner. Ad A has best CTR, Ad B has best ROAS, Ad C has most purchases. Composite scores within 10% of each other."
  },
  "classifications": [
    {"ad_name": "Ad A", "class": "monitor", "recommendation": "Run 3-5 more days to break tie"},
    {"ad_name": "Ad B", "class": "monitor", "recommendation": "Best ROAS but fewest purchases"},
    {"ad_name": "Ad C", "class": "monitor", "recommendation": "Most purchases but worst ROAS"}
  ]
}
```

## Example 3: Misleading Winner on Tiny Sample

### Input CSV

```csv
date,ad_name,spend,impressions,link_clicks,purchases,revenue
2026-03-03,Big Budget Ad,1000,30000,600,12,4800
2026-03-03,Tiny Test Ad,25,800,20,1,500
```

### Expected Output

```json
{
  "rankings": {
    "best_roas": [
      {"ad_name": "Tiny Test Ad", "roas": 20.0, "purchases": 1, "misleading_winner": true},
      {"ad_name": "Big Budget Ad", "roas": 4.8, "purchases": 12, "misleading_winner": false}
    ]
  },
  "misleading_winners": [
    {
      "ad_name": "Tiny Test Ad",
      "metric": "roas",
      "value": 20.0,
      "reason": "Only 1 purchase on $25 spend. ROAS of 20.0 is not statistically meaningful. Need min 3 purchases and $50 spend."
    }
  ],
  "overall_winner": {
    "ad_name": "Big Budget Ad",
    "declared": true,
    "reason": "Only qualifying ad. Tiny Test Ad excluded due to insufficient data."
  }
}
```

## Example 4: Ad Set Level Grouping

### Command

```bash
python scripts/rank_ads.py --input data.csv --group-by ad_set_name --min-spend 100
```

### Expected Behavior
- Groups all ads within the same ad set together
- Sums their metrics before ranking
- Reports at the ad set level instead of ad level

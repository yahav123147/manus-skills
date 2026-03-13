# Sample Data Schema

## Normalized Input Format

Both skills expect a CSV (or JSON) file with normalized column names. The input does not need to include all columns — the skills degrade gracefully when columns are missing.

## Column Definitions

### Required Columns

| Column | Type | Example | Description |
|--------|------|---------|-------------|
| `date` | string | `2026-03-01` | Reporting date. Preferred: YYYY-MM-DD. Also accepts MM/DD/YYYY, DD/MM/YYYY. |
| `spend` | float | `450.50` | Amount spent in local currency. No currency symbols. |
| `impressions` | int | `15000` | Total ad impressions. |

### Recommended Columns (enable full analysis)

| Column | Type | Example | Description |
|--------|------|---------|-------------|
| `ad_name` | string | `Video Hero v2` | Name of the ad creative. Required for winning-ad-analyzer. |
| `link_clicks` | int | `280` | Total link clicks. |
| `unique_link_clicks` | int | `240` | Unique users who clicked. |
| `landing_page_views` | int | `185` | Users who loaded the landing page. |
| `purchases` | int | `8` | Purchase/conversion events. |
| `revenue` | float | `3500.00` | Total attributed revenue (may include VAT). |

### Optional Columns (enable deeper analysis)

| Column | Type | Example | Description |
|--------|------|---------|-------------|
| `ad_set_name` | string | `Lookalike 1%` | Ad set name. For ad-set-level grouping. |
| `campaign_name` | string | `Spring Sale` | Campaign name. For campaign-level grouping. |
| `add_to_cart` | int | `22` | Add-to-cart events. |
| `initiate_checkout` | int | `15` | Checkout initiation events. |
| `frequency` | float | `1.8` | Average times each person saw the ad. |
| `cpm` | float | `30.00` | Platform-reported CPM (recalculated if spend + impressions available). |
| `ctr` | float | `1.87` | Platform-reported CTR (recalculated if clicks + impressions available). |
| `link_ctr` | float | `1.87` | Platform-reported Link CTR. |
| `cost_per_unique_link_click` | float | `1.88` | Platform-reported cost per unique link click. |
| `cost_per_landing_page_view` | float | `2.43` | Platform-reported cost per landing page view. |
| `cost_per_result` | float | `56.25` | Platform-reported cost per result. |

## Sample CSV

```csv
date,ad_name,campaign_name,ad_set_name,spend,impressions,link_clicks,unique_link_clicks,landing_page_views,purchases,revenue,frequency
2026-03-01,Video Hero v2,Spring Sale,Lookalike 1%,450,12000,280,240,185,4,1800,1.2
2026-03-01,Carousel Products,Spring Sale,Interest Fitness,350,9500,180,155,110,2,900,1.1
2026-03-02,Video Hero v2,Spring Sale,Lookalike 1%,480,13000,310,265,200,5,2200,1.3
2026-03-02,Carousel Products,Spring Sale,Interest Fitness,320,8800,165,142,98,1,450,1.2
2026-03-03,Video Hero v2,Spring Sale,Lookalike 1%,500,14200,340,290,220,6,2800,1.4
2026-03-03,Carousel Products,Spring Sale,Interest Fitness,380,10200,195,168,125,3,1350,1.3
2026-03-03,UGC Testimonial,Spring Sale,Broad,200,5500,95,82,65,2,950,1.0
2026-03-04,Video Hero v2,Spring Sale,Lookalike 1%,510,14500,355,300,230,7,3100,1.5
2026-03-04,Carousel Products,Spring Sale,Interest Fitness,360,9800,188,162,115,2,850,1.4
2026-03-04,UGC Testimonial,Spring Sale,Broad,220,6000,105,90,72,3,1400,1.1
```

## Minimal CSV (spend + impressions only)

```csv
date,spend,impressions
2026-03-01,500,15000
2026-03-02,520,16200
2026-03-03,480,14800
```

This produces: total spend, CPM, and a warning that more columns are needed for full analysis.

## Notes on Missing Fields

| Missing | Impact |
|---------|--------|
| `ad_name` | Cannot run winning-ad-analyzer. Performance summary still works. |
| `link_clicks` + `unique_link_clicks` | No CTR, CPC, or click-based rates. |
| `landing_page_views` | No LP View Rate or cost per LPV. |
| `purchases` + `revenue` | No ROAS, CPA, or purchase rates. Only spend/CPM analysis. |
| `add_to_cart` + `initiate_checkout` | No checkout funnel analysis. |
| `frequency` | No creative fatigue detection. |

## Data from Meta Ads Manager

To export data from Meta Ads Manager in the correct format:

1. Go to **Ads Manager** → Select your campaigns
2. Click **Columns** → **Customize Columns**
3. Add: Amount Spent, Impressions, Link Clicks, Unique Link Clicks, Landing Page Views, Purchases, Purchase Conversion Value, Frequency
4. Click **Breakdown** → **By Time** → **Day**
5. Click **Export** → **CSV**
6. The exported CSV will have Meta's native column names — the scripts normalize them automatically

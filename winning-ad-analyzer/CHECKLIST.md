# Winning Ad Analyzer — Checklist

## Required Inputs

- [ ] CSV or JSON file with ad performance data
- [ ] `date` column — reporting date (YYYY-MM-DD preferred)
- [ ] `ad_name` column — unique ad identifier (or `ad_set_name` / `campaign_name` if grouping by those)
- [ ] `spend` column — amount spent (numeric, no currency symbols)
- [ ] `impressions` column — total impressions (numeric)

## Optional Inputs (enable richer ranking)

- [ ] `link_clicks` — enables CTR ranking
- [ ] `unique_link_clicks` — enables CPC ranking
- [ ] `landing_page_views` — enables LPV and cost-per-LPV rankings
- [ ] `purchases` — enables purchase count, CPA, and ROAS rankings
- [ ] `revenue` — enables ROAS ranking and revenue-based winner detection
- [ ] `ad_set_name` — enables ad-set-level grouping
- [ ] `campaign_name` — enables campaign-level grouping

## Parameters

- [ ] `group_by` — ad_name / ad_set_name / campaign_name (default: ad_name)
- [ ] `min_spend` — minimum spend to qualify for ranking (default: 50)
- [ ] `min_impressions` — minimum impressions to qualify (default: 1000)
- [ ] `min_purchases` — minimum purchases for conversion rankings (default: 3)
- [ ] `roas_target` — ROAS target for scale classification (default: 2.0)

## Minimum Validation Checks

- [ ] File exists and is readable
- [ ] File has a header row with recognizable column names
- [ ] At least one row of data exists after the header
- [ ] The `group_by` column exists in the data
- [ ] At least 2 distinct ads/groups exist (ranking needs comparison)
- [ ] `spend` and `impressions` contain numeric values
- [ ] No negative values in spend, impressions, or purchases
- [ ] `ad_name` values are not all empty or "Unknown"
- [ ] At least one ad meets minimum threshold for at least one ranking dimension
- [ ] Numeric fields do not contain currency symbols or commas (stripped automatically)

## Expected Outputs

- [ ] `analysis_level` — the grouping level used (ad_name, ad_set_name, campaign_name)
- [ ] `total_ads` — number of distinct ads/groups found
- [ ] `qualifying_ads` — number meeting minimum thresholds
- [ ] `insufficient_data_ads` — number below thresholds
- [ ] `thresholds` — the min_spend, min_impressions, min_purchases, roas_target used
- [ ] `rankings` — per-dimension rankings (best_roas, best_cost_per_result, most_purchases, highest_ctr, best_cpc, most_lpv, best_cost_per_lpv)
- [ ] `overall_winner` — declared true/false, ad_name, reason, composite score
- [ ] `classifications` — each ad classified as scale/monitor/pause/retest with recommendation
- [ ] `misleading_winners` — ads flagged for unreliable metrics (tiny sample)
- [ ] `action_summary` — grouped lists of ads per classification
- [ ] `generated_at` — ISO timestamp

## Common Failure Cases

| Failure | Cause | Fix |
|---------|-------|-----|
| "Column 'ad_name' not found" | No ad_name column in CSV | Add `ad_name` column, or use `--group-by campaign_name` |
| All ads classified as "retest" | min_spend or min_purchases too high | Lower thresholds: `--min-spend 20 --min-purchases 1` |
| No overall winner declared | All qualifying ads within 10% of each other | Run more data to break the tie, or review per-dimension rankings |
| Misleading winner flagged but looks real | Small but consistent performer | Check spend and purchase count — if truly low, collect more data |
| Empty rankings for some dimensions | No ads meet thresholds for that dimension | Lower thresholds or add more data columns |
| Wrong grouping level | Data has ad_name but user wanted ad_set analysis | Use `--group-by ad_set_name` explicitly |
| ROAS rankings missing | No `revenue` column | Add revenue data from CRM or Meta export |
| "Scale" classification for a losing ad | ROAS target set too low | Increase `--roas-target` to match actual break-even |
| Single ad in results | All other ads filtered by thresholds | Check data — may need to lower min_spend or add more days |
| Mixed campaign objectives in data | Comparing conversion ads vs awareness ads | Filter CSV to same campaign objective before analysis |

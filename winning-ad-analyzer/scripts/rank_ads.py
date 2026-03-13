#!/usr/bin/env python3
"""
Winning Ad Analyzer — Rank ads by multiple business-relevant dimensions.

Loads normalized CSV, groups by ad (or ad set / campaign), ranks on multiple
metrics, enforces minimum thresholds, detects misleading winners, classifies
each ad (scale/monitor/pause/retest), and emits a JSON summary.

Usage:
    python rank_ads.py --input data.csv
    python rank_ads.py --input data.csv --group-by ad_set_name --min-spend 100
    python rank_ads.py --input data.csv --roas-target 3.0 --output rankings.json
"""

import argparse
import csv
import json
import sys
from collections import defaultdict
from typing import Any, Optional


# ---------------------------------------------------------------------------
# Column name normalization (shared with analyze_ads_performance.py)
# ---------------------------------------------------------------------------
COLUMN_ALIASES: dict[str, list[str]] = {
    "date": ["date", "day", "reporting starts", "reporting_starts"],
    "spend": ["spend", "amount spent", "amount spent (usd)", "amount_spent", "ad_spend", "adspend"],
    "revenue": ["revenue", "purchase conversion value", "purchase_conversion_value", "conversion_value"],
    "purchases": ["purchases", "results", "purchase", "conversions"],
    "impressions": ["impressions"],
    "link_clicks": ["link clicks", "link_clicks"],
    "unique_link_clicks": ["unique link clicks", "unique_link_clicks", "uniqueclicks"],
    "landing_page_views": ["landing page views", "landing_page_views", "landingpageviews"],
    "add_to_cart": ["adds to cart", "add to cart", "add_to_cart"],
    "initiate_checkout": ["checkouts initiated", "initiate checkout", "initiate_checkout"],
    "frequency": ["frequency"],
    "ad_name": ["ad name", "ad_name", "adname"],
    "ad_set_name": ["ad set name", "ad_set_name", "adset_name"],
    "campaign_name": ["campaign name", "campaign_name"],
}


def normalize_column_name(raw: str) -> Optional[str]:
    lower = raw.strip().lower()
    for canonical, aliases in COLUMN_ALIASES.items():
        if lower in aliases:
            return canonical
    return None


def parse_number(value: str) -> Optional[float]:
    if not value or value.strip().lower() in ("", "n/a", "null", "none", "-"):
        return None
    cleaned = value.strip().replace(",", "").replace("$", "").replace("₪", "").replace("€", "").replace("£", "")
    try:
        return float(cleaned)
    except ValueError:
        return None


def load_csv(filepath: str) -> tuple[list[dict], list[str]]:
    """Load CSV and normalize column names. Returns (rows, available_cols)."""
    rows = []
    available = set()

    with open(filepath, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        raw_headers = reader.fieldnames or []
        col_map = {}
        for raw in raw_headers:
            canonical = normalize_column_name(raw)
            if canonical:
                col_map[raw] = canonical
                available.add(canonical)

        for raw_row in reader:
            row = {}
            for raw_col, canonical in col_map.items():
                val = raw_row.get(raw_col, "")
                if canonical in ("ad_name", "ad_set_name", "campaign_name", "date"):
                    row[canonical] = val.strip()
                else:
                    row[canonical] = parse_number(val)
            rows.append(row)

    return rows, sorted(available)


def safe_div(n: Optional[float], d: Optional[float]) -> Optional[float]:
    if n is None or d is None or d == 0:
        return None
    return n / d


def aggregate_by_group(rows: list[dict], group_by: str) -> dict[str, dict]:
    """Group rows and aggregate metrics per group."""
    groups: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        key = row.get(group_by, "Unknown")
        if not key:
            key = "Unknown"
        groups[key].append(row)

    result = {}
    numeric_fields = [
        "spend", "revenue", "purchases", "impressions", "link_clicks",
        "unique_link_clicks", "landing_page_views", "add_to_cart", "initiate_checkout",
    ]

    for group_name, group_rows in groups.items():
        sums: dict[str, float] = defaultdict(float)
        day_count = 0
        for row in group_rows:
            day_count += 1
            for field in numeric_fields:
                val = row.get(field)
                if val is not None and val >= 0:
                    sums[field] += val

        agg: dict[str, Any] = {group_by: group_name, "days_active": day_count}
        for field in numeric_fields:
            if sums[field] > 0:
                agg[field] = round(sums[field], 2)

        # Derived metrics
        spend = sums.get("spend", 0)
        impressions = sums.get("impressions", 0)
        link_clicks = sums.get("link_clicks", 0)
        unique_link_clicks = sums.get("unique_link_clicks", 0)
        lpv = sums.get("landing_page_views", 0)
        purchases = sums.get("purchases", 0)
        revenue = sums.get("revenue", 0)

        roas = safe_div(revenue, spend)
        if roas is not None:
            agg["roas"] = round(roas, 2)

        cpr = safe_div(spend, purchases)
        if cpr is not None:
            agg["cost_per_result"] = round(cpr, 2)

        ctr = safe_div(link_clicks, impressions)
        if ctr is not None:
            agg["ctr"] = round(ctr * 100, 2)

        cpc = safe_div(spend, unique_link_clicks)
        if cpc is not None:
            agg["cost_per_unique_link_click"] = round(cpc, 2)

        cost_lpv = safe_div(spend, lpv)
        if cost_lpv is not None:
            agg["cost_per_landing_page_view"] = round(cost_lpv, 2)

        result[group_name] = agg

    return result


def rank_by_metric(ads: dict[str, dict], metric: str, lower_is_better: bool,
                   min_spend: float, min_impressions: int, min_purchases: int,
                   requires_purchases: bool = False) -> list[dict]:
    """Rank ads by a metric, filtering by thresholds."""
    qualifying = []
    for name, data in ads.items():
        val = data.get(metric)
        if val is None:
            continue
        spend = data.get("spend", 0)
        impressions = data.get("impressions", 0)
        purchases = data.get("purchases", 0)

        if spend < min_spend:
            continue
        if impressions < min_impressions:
            continue
        if requires_purchases and purchases < min_purchases:
            continue

        qualifying.append({"ad_name": name, metric: val, "spend": spend,
                           "purchases": purchases, "impressions": impressions})

    qualifying.sort(key=lambda x: x[metric], reverse=not lower_is_better)
    return qualifying


def detect_misleading_winners(ads: dict[str, dict], min_spend: float, min_purchases: int) -> list[dict]:
    """Flag ads that look like winners but have insufficient data."""
    misleading = []
    for name, data in ads.items():
        spend = data.get("spend", 0)
        purchases = data.get("purchases", 0)
        impressions = data.get("impressions", 0)
        roas = data.get("roas")
        ctr = data.get("ctr")
        cpr = data.get("cost_per_result")

        reasons = []
        if purchases <= 2 and roas is not None and roas > 3.0:
            reasons.append(f"High ROAS ({roas}) on only {purchases} purchase(s) — not reliable.")
        if purchases == 1 and cpr is not None:
            reasons.append(f"Single conversion — CPA of {cpr} may be random.")
        if spend < min_spend and ctr is not None and ctr > 3.0:
            reasons.append(f"High CTR ({ctr}%) on only ${spend:.0f} spend — needs more data.")
        if impressions < 2000:
            for metric_name in ["roas", "ctr", "cost_per_result"]:
                if data.get(metric_name) is not None:
                    reasons.append(f"Only {impressions} impressions — {metric_name} is not statistically meaningful.")
                    break

        if reasons:
            misleading.append({
                "ad_name": name,
                "spend": spend,
                "purchases": purchases,
                "impressions": impressions,
                "roas": roas,
                "reasons": reasons,
            })

    return misleading


def classify_ads(ads: dict[str, dict], roas_target: float, min_spend: float,
                 min_purchases: int) -> list[dict]:
    """Classify each ad into scale/monitor/pause/retest."""
    # Compute median CPA from qualifying ads for fallback target
    cpas = [d.get("cost_per_result") for d in ads.values()
            if d.get("cost_per_result") is not None and d.get("purchases", 0) >= min_purchases]
    median_cpa = sorted(cpas)[len(cpas) // 2] if cpas else None

    classifications = []
    for name, data in ads.items():
        spend = data.get("spend", 0)
        purchases = data.get("purchases", 0)
        roas = data.get("roas")
        cpr = data.get("cost_per_result")

        # Retest: insufficient data
        if spend < min_spend or purchases < min_purchases:
            classifications.append({
                "ad_name": name, "class": "retest",
                "spend": spend, "roas": roas, "purchases": purchases,
                "cost_per_result": cpr,
                "recommendation": f"Insufficient data ({purchases} purchases on ${spend:.0f} spend). Allocate ${max(min_spend, 50):.0f}-${min_spend * 2:.0f} for 3-5 days.",
            })
            continue

        # Pause: clearly losing money
        if roas is not None and roas < 1.0:
            classifications.append({
                "ad_name": name, "class": "pause",
                "spend": spend, "roas": roas, "purchases": purchases,
                "cost_per_result": cpr,
                "recommendation": f"ROAS {roas} is below 1.0 — losing money. Pause and reallocate budget.",
            })
            continue

        if median_cpa is not None and cpr is not None and cpr > median_cpa * 2:
            classifications.append({
                "ad_name": name, "class": "pause",
                "spend": spend, "roas": roas, "purchases": purchases,
                "cost_per_result": cpr,
                "recommendation": f"CPA ${cpr:.0f} is 2x+ the median (${median_cpa:.0f}). Pause.",
            })
            continue

        # Scale: strong performer
        if roas is not None and roas >= roas_target and purchases >= min_purchases:
            classifications.append({
                "ad_name": name, "class": "scale",
                "spend": spend, "roas": roas, "purchases": purchases,
                "cost_per_result": cpr,
                "recommendation": f"ROAS {roas} exceeds target ({roas_target}). Increase budget 15-20% per day.",
            })
            continue

        # Monitor: everything else
        classifications.append({
            "ad_name": name, "class": "monitor",
            "spend": spend, "roas": roas, "purchases": purchases,
            "cost_per_result": cpr,
            "recommendation": "Borderline performance. Run 3-5 more days before deciding.",
        })

    return classifications


def find_overall_winner(ads: dict[str, dict], classifications: list[dict],
                        min_purchases: int) -> dict:
    """Determine if there's a clear overall winner."""
    # Only consider ads classified as 'scale'
    scalable = [c for c in classifications if c["class"] == "scale"]

    if len(scalable) == 0:
        return {"declared": False, "reason": "No ads meet all criteria for scaling."}

    if len(scalable) == 1:
        winner = scalable[0]
        return {
            "declared": True,
            "ad_name": winner["ad_name"],
            "roas": winner["roas"],
            "purchases": winner["purchases"],
            "cost_per_result": winner["cost_per_result"],
            "reason": f"Only qualifying scalable ad. ROAS {winner['roas']}, {winner['purchases']} purchases.",
        }

    # Multiple scalable: compare by composite (ROAS * purchases as simple proxy)
    for s in scalable:
        s["_score"] = (s.get("roas") or 0) * (s.get("purchases") or 0)
    scalable.sort(key=lambda x: x["_score"], reverse=True)

    first = scalable[0]
    second = scalable[1]
    gap = (first["_score"] - second["_score"]) / second["_score"] if second["_score"] > 0 else float("inf")

    if gap > 0.1:
        return {
            "declared": True,
            "ad_name": first["ad_name"],
            "roas": first["roas"],
            "purchases": first["purchases"],
            "cost_per_result": first["cost_per_result"],
            "reason": f"Leads by {gap * 100:.0f}% composite score over second place ({second['ad_name']}).",
        }
    else:
        return {
            "declared": False,
            "reason": f"Close race between {first['ad_name']} and {second['ad_name']}. Run longer to break tie.",
            "top_candidates": [first["ad_name"], second["ad_name"]],
        }


def build_report(filepath: str, group_by: str, min_spend: float,
                 min_impressions: int, min_purchases: int, roas_target: float) -> dict:
    """Main entry point."""
    rows, available_cols = load_csv(filepath)

    if not rows:
        return {"error": "No data rows found in file."}

    if group_by not in available_cols:
        return {"error": f"Column '{group_by}' not found in data. Available: {available_cols}"}

    # Aggregate
    ads = aggregate_by_group(rows, group_by)

    # Rankings
    rankings: dict[str, Any] = {}

    rankings["best_roas"] = rank_by_metric(ads, "roas", False, min_spend, min_impressions, min_purchases, True)[:5]
    rankings["best_cost_per_result"] = rank_by_metric(ads, "cost_per_result", True, min_spend, min_impressions, min_purchases, True)[:5]
    rankings["most_purchases"] = rank_by_metric(ads, "purchases", False, min_spend, min_impressions, min_purchases, True)[:5]
    rankings["highest_ctr"] = rank_by_metric(ads, "ctr", False, min_spend, min_impressions, 0)[:5]
    rankings["best_cpc"] = rank_by_metric(ads, "cost_per_unique_link_click", True, min_spend, min_impressions, 0)[:5]
    rankings["most_landing_page_views"] = rank_by_metric(ads, "landing_page_views", False, min_spend, min_impressions, 0)[:5]
    rankings["best_cost_per_lpv"] = rank_by_metric(ads, "cost_per_landing_page_view", True, min_spend, min_impressions, 0)[:5]

    # Remove empty rankings
    rankings = {k: v for k, v in rankings.items() if v}

    # Misleading winners
    misleading = detect_misleading_winners(ads, min_spend, min_purchases)

    # Classifications
    classifications = classify_ads(ads, roas_target, min_spend, min_purchases)
    classifications.sort(key=lambda x: {"scale": 0, "monitor": 1, "pause": 2, "retest": 3}[x["class"]])

    # Overall winner
    overall_winner = find_overall_winner(ads, classifications, min_purchases)

    # Action summary
    action_summary: dict[str, list[str]] = defaultdict(list)
    for c in classifications:
        action_summary[c["class"]].append(c["ad_name"])

    # Count qualifying vs insufficient
    qualifying = sum(1 for c in classifications if c["class"] != "retest")
    insufficient = sum(1 for c in classifications if c["class"] == "retest")

    from datetime import datetime

    return {
        "analysis_level": group_by,
        "total_ads": len(ads),
        "qualifying_ads": qualifying,
        "insufficient_data_ads": insufficient,
        "thresholds": {
            "min_spend": min_spend,
            "min_impressions": min_impressions,
            "min_purchases": min_purchases,
            "roas_target": roas_target,
        },
        "rankings": rankings,
        "overall_winner": overall_winner,
        "classifications": classifications,
        "misleading_winners": misleading,
        "action_summary": dict(action_summary),
        "generated_at": datetime.utcnow().isoformat() + "Z",
    }


def main():
    parser = argparse.ArgumentParser(description="Rank ads by multiple business-relevant dimensions.")
    parser.add_argument("--input", "-i", required=True, help="Path to input CSV file")
    parser.add_argument("--group-by", "-g", default="ad_name",
                        choices=["ad_name", "ad_set_name", "campaign_name"],
                        help="Grouping level (default: ad_name)")
    parser.add_argument("--min-spend", type=float, default=50,
                        help="Minimum spend to qualify (default: 50)")
    parser.add_argument("--min-impressions", type=int, default=1000,
                        help="Minimum impressions to qualify (default: 1000)")
    parser.add_argument("--min-purchases", type=int, default=3,
                        help="Minimum purchases for conversion rankings (default: 3)")
    parser.add_argument("--roas-target", type=float, default=2.0,
                        help="ROAS target for scale classification (default: 2.0)")
    parser.add_argument("--output", "-o", help="Output file path (default: stdout)")
    args = parser.parse_args()

    report = build_report(args.input, args.group_by, args.min_spend,
                          args.min_impressions, args.min_purchases, args.roas_target)

    output = json.dumps(report, indent=2, ensure_ascii=False)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"Report written to {args.output}", file=sys.stderr)
    else:
        print(output)


if __name__ == "__main__":
    main()

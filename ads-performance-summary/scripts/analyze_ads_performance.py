#!/usr/bin/env python3
"""
Ads Performance Summary — Analyze ad performance data and produce structured summaries.

Loads normalized CSV, aggregates by period (daily/weekly/monthly),
computes available KPIs, compares periods, identifies bottlenecks,
and emits a JSON summary.

Usage:
    python analyze_ads_performance.py --input data.csv --period weekly --compare
    python analyze_ads_performance.py --input data.csv --period monthly --output report.json
"""

import argparse
import csv
import json
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Any, Optional


# ---------------------------------------------------------------------------
# Column name normalization map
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
    "cpm": ["cpm", "cpm (cost per 1,000 impressions)"],
    "ctr": ["ctr (all)", "ctr"],
    "link_ctr": ["ctr (link click-through rate)", "link_ctr"],
    "cost_per_unique_link_click": ["cost per unique link click", "cost_per_unique_link_click"],
    "cost_per_landing_page_view": ["cost per landing page view", "cost_per_landing_page_view"],
    "cost_per_result": ["cost per result", "cost per purchase", "cost_per_result"],
    "ad_name": ["ad name", "ad_name", "adname"],
    "ad_set_name": ["ad set name", "ad_set_name", "adset_name"],
    "campaign_name": ["campaign name", "campaign_name"],
}


def normalize_column_name(raw: str) -> Optional[str]:
    """Map a raw column header to its canonical name."""
    lower = raw.strip().lower()
    for canonical, aliases in COLUMN_ALIASES.items():
        if lower in aliases:
            return canonical
    return None


def parse_number(value: str) -> Optional[float]:
    """Parse a numeric string, stripping currency symbols and commas."""
    if not value or value.strip().lower() in ("", "n/a", "null", "none", "-"):
        return None
    cleaned = value.strip().replace(",", "").replace("$", "").replace("₪", "").replace("€", "").replace("£", "")
    try:
        return float(cleaned)
    except ValueError:
        return None


def parse_date(value: str) -> Optional[datetime]:
    """Parse a date string, trying common formats."""
    value = value.strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y", "%Y/%m/%d", "%d.%m.%Y", "%d.%m"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    return None


def load_csv(filepath: str) -> tuple[list[dict], list[str], list[str]]:
    """Load CSV and normalize column names. Returns (rows, available_cols, missing_cols)."""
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
                if canonical == "date":
                    row[canonical] = val.strip()
                elif canonical in ("ad_name", "ad_set_name", "campaign_name"):
                    row[canonical] = val.strip()
                else:
                    row[canonical] = parse_number(val)
            rows.append(row)

    all_desired = set(COLUMN_ALIASES.keys()) - {"ad_name", "ad_set_name", "campaign_name"}
    missing = sorted(all_desired - available)
    return rows, sorted(available), missing


def safe_div(numerator: Optional[float], denominator: Optional[float]) -> Optional[float]:
    """Divide safely, returning None on division by zero or missing values."""
    if numerator is None or denominator is None or denominator == 0:
        return None
    return numerator / denominator


def aggregate_rows(rows: list[dict]) -> dict:
    """Aggregate a list of rows into summary metrics."""
    sums: dict[str, float] = defaultdict(float)
    counts: dict[str, int] = defaultdict(int)
    freq_values = []

    numeric_fields = [
        "spend", "revenue", "purchases", "impressions", "link_clicks",
        "unique_link_clicks", "landing_page_views", "add_to_cart",
        "initiate_checkout",
    ]

    for row in rows:
        for field in numeric_fields:
            val = row.get(field)
            if val is not None and val >= 0:
                sums[field] += val
                counts[field] += 1
        freq = row.get("frequency")
        if freq is not None:
            freq_values.append(freq)

    result: dict[str, Any] = {}

    # Volume metrics
    for field in numeric_fields:
        if counts[field] > 0:
            result[field] = round(sums[field], 2)

    # Derived metrics
    spend = sums.get("spend")
    impressions = sums.get("impressions")
    link_clicks = sums.get("link_clicks")
    unique_link_clicks = sums.get("unique_link_clicks")
    lpv = sums.get("landing_page_views")
    purchases = sums.get("purchases")
    revenue = sums.get("revenue")
    atc = sums.get("add_to_cart")
    ic = sums.get("initiate_checkout")

    cpm = safe_div(spend, impressions)
    if cpm is not None:
        result["cpm"] = round(cpm * 1000, 2)

    ctr = safe_div(link_clicks, impressions)
    if ctr is not None:
        result["ctr"] = round(ctr * 100, 2)

    cpc_unique = safe_div(spend, unique_link_clicks)
    if cpc_unique is not None:
        result["cost_per_unique_link_click"] = round(cpc_unique, 2)

    cost_per_lpv = safe_div(spend, lpv)
    if cost_per_lpv is not None:
        result["cost_per_landing_page_view"] = round(cost_per_lpv, 2)

    roas = safe_div(revenue, spend)
    if roas is not None:
        result["roas"] = round(roas, 2)

    cpr = safe_div(spend, purchases)
    if cpr is not None:
        result["cost_per_result"] = round(cpr, 2)

    lp_view_rate = safe_div(lpv, unique_link_clicks)
    if lp_view_rate is not None:
        result["lp_view_rate"] = round(lp_view_rate * 100, 2)

    pr_from_lpv = safe_div(purchases, lpv)
    if pr_from_lpv is not None:
        result["purchase_rate_from_lpv"] = round(pr_from_lpv * 100, 2)

    pr_from_click = safe_div(purchases, unique_link_clicks)
    if pr_from_click is not None:
        result["purchase_rate_from_click"] = round(pr_from_click * 100, 2)

    atc_rate = safe_div(atc, lpv)
    if atc_rate is not None:
        result["atc_rate"] = round(atc_rate * 100, 2)

    checkout_rate = safe_div(ic, atc)
    if checkout_rate is not None:
        result["checkout_rate"] = round(checkout_rate * 100, 2)

    pr_from_checkout = safe_div(purchases, ic)
    if pr_from_checkout is not None:
        result["purchase_rate_from_checkout"] = round(pr_from_checkout * 100, 2)

    if freq_values:
        result["avg_frequency"] = round(sum(freq_values) / len(freq_values), 2)

    return result


def group_by_period(rows: list[dict], period: str) -> list[tuple[str, list[dict]]]:
    """Group rows by the requested period. Returns list of (label, rows)."""
    dated_rows = []
    for row in rows:
        dt = parse_date(row.get("date", ""))
        if dt:
            dated_rows.append((dt, row))
    dated_rows.sort(key=lambda x: x[0])

    if not dated_rows:
        return []

    groups: dict[str, list[dict]] = defaultdict(list)

    if period == "daily":
        for dt, row in dated_rows:
            label = dt.strftime("%Y-%m-%d")
            groups[label].append(row)
    elif period == "weekly":
        for dt, row in dated_rows:
            # ISO week: Monday-Sunday
            week_start = dt - timedelta(days=dt.weekday())
            week_end = week_start + timedelta(days=6)
            label = f"{week_start.strftime('%Y-%m-%d')} to {week_end.strftime('%Y-%m-%d')}"
            groups[label].append(row)
    elif period == "monthly":
        for dt, row in dated_rows:
            label = dt.strftime("%Y-%m")
            groups[label].append(row)

    # Return sorted by period
    return sorted(groups.items())


def compute_comparison(current: dict, previous: dict) -> dict:
    """Compute period-over-period changes for all shared metrics."""
    comparison = {}
    metrics_to_compare = [
        "spend", "revenue", "purchases", "impressions", "roas",
        "cost_per_result", "cpm", "ctr", "cost_per_unique_link_click",
        "cost_per_landing_page_view", "lp_view_rate",
        "purchase_rate_from_lpv", "purchase_rate_from_click",
    ]
    for metric in metrics_to_compare:
        curr_val = current.get(metric)
        prev_val = previous.get(metric)
        if curr_val is not None and prev_val is not None and prev_val != 0:
            change_pct = round(((curr_val - prev_val) / prev_val) * 100, 1)
            direction = "up" if change_pct > 0 else "down" if change_pct < 0 else "flat"
            comparison[metric] = {
                "current": curr_val,
                "previous": prev_val,
                "change_pct": change_pct,
                "direction": direction,
            }
    return comparison


def run_diagnostics(summary: dict, comparison: dict) -> list[dict]:
    """Apply diagnostic rules and return findings."""
    diagnostics = []

    # CTR check
    ctr = summary.get("ctr")
    if ctr is not None:
        if ctr >= 1.5:
            diagnostics.append({"severity": "positive", "metric": "ctr", "value": ctr,
                                "threshold": 1.5, "message": f"CTR is strong at {ctr}% (threshold: 1.5%). Creative is engaging."})
        elif ctr >= 0.8:
            diagnostics.append({"severity": "warning", "metric": "ctr", "value": ctr,
                                "threshold": 1.5, "message": f"CTR is moderate at {ctr}%. Test new creatives or audiences."})
        else:
            diagnostics.append({"severity": "critical", "metric": "ctr", "value": ctr,
                                "threshold": 0.8, "message": f"CTR is low at {ctr}%. Creative or audience problem. Change ad hooks."})

    # LP View Rate check
    lp_rate = summary.get("lp_view_rate")
    if lp_rate is not None:
        if lp_rate >= 70:
            diagnostics.append({"severity": "positive", "metric": "lp_view_rate", "value": lp_rate,
                                "threshold": 70, "message": f"LP View Rate is healthy at {lp_rate}%."})
        elif lp_rate >= 50:
            diagnostics.append({"severity": "warning", "metric": "lp_view_rate", "value": lp_rate,
                                "threshold": 70, "message": f"LP View Rate is {lp_rate}%. Some drop-off between click and page load."})
        else:
            diagnostics.append({"severity": "critical", "metric": "lp_view_rate", "value": lp_rate,
                                "threshold": 50, "message": f"LP View Rate is only {lp_rate}%. Major drop-off. Check page speed and redirects."})

    # Purchase Rate from LPV check
    pr_lpv = summary.get("purchase_rate_from_lpv")
    if pr_lpv is not None:
        if pr_lpv >= 5:
            diagnostics.append({"severity": "positive", "metric": "purchase_rate_from_lpv", "value": pr_lpv,
                                "threshold": 5, "message": f"Purchase rate from LPV is strong at {pr_lpv}%."})
        elif pr_lpv >= 2:
            diagnostics.append({"severity": "warning", "metric": "purchase_rate_from_lpv", "value": pr_lpv,
                                "threshold": 5, "message": f"Purchase rate from LPV is {pr_lpv}% (target: 5%). Improve landing page."})
        else:
            diagnostics.append({"severity": "critical", "metric": "purchase_rate_from_lpv", "value": pr_lpv,
                                "threshold": 2, "message": f"Purchase rate from LPV is only {pr_lpv}%. Landing page or offer needs work."})

    # CPM check
    cpm = summary.get("cpm")
    if cpm is not None:
        if cpm <= 40:
            diagnostics.append({"severity": "positive", "metric": "cpm", "value": cpm,
                                "threshold": 40, "message": f"CPM is reasonable at {cpm}."})
        else:
            diagnostics.append({"severity": "warning", "metric": "cpm", "value": cpm,
                                "threshold": 40, "message": f"CPM is high at {cpm}. Audience may be expensive or saturated."})

    # ROAS check
    roas = summary.get("roas")
    if roas is not None:
        if roas >= 2.0:
            diagnostics.append({"severity": "positive", "metric": "roas", "value": roas,
                                "threshold": 2.0, "message": f"ROAS is {roas} — profitable."})
        elif roas >= 1.0:
            diagnostics.append({"severity": "warning", "metric": "roas", "value": roas,
                                "threshold": 2.0, "message": f"ROAS is {roas} — above break-even but below target (2.0)."})
        else:
            diagnostics.append({"severity": "critical", "metric": "roas", "value": roas,
                                "threshold": 1.0, "message": f"ROAS is {roas} — losing money on every dollar spent."})

    # Creative fatigue detection
    freq = summary.get("avg_frequency")
    if freq is not None and freq > 3.0:
        ctr_change = comparison.get("ctr", {}).get("change_pct")
        if ctr_change is not None and ctr_change < -5:
            diagnostics.append({"severity": "warning", "metric": "frequency", "value": freq,
                                "threshold": 3.0, "message": f"Frequency is {freq} with declining CTR ({ctr_change}%). Likely creative fatigue."})
        else:
            diagnostics.append({"severity": "info", "metric": "frequency", "value": freq,
                                "threshold": 3.0, "message": f"Frequency is {freq}. Monitor for creative fatigue."})

    return diagnostics


def find_bottleneck(summary: dict) -> Optional[dict]:
    """Find the weakest funnel transition."""
    stages = [
        ("Impression → Click", "ctr", 1.5),
        ("Click → Landing Page View", "lp_view_rate", 70),
        ("Landing Page → Purchase", "purchase_rate_from_lpv", 5),
    ]

    worst_gap = 0
    bottleneck = None

    for stage_name, metric, benchmark in stages:
        value = summary.get(metric)
        if value is not None:
            gap = (benchmark - value) / benchmark
            if gap > worst_gap:
                worst_gap = gap
                bottleneck = {
                    "stage": stage_name,
                    "rate": value,
                    "benchmark": benchmark,
                    "gap_pct": round(gap * 100, 1),
                    "message": f"The largest drop-off is at '{stage_name}': {value}% vs {benchmark}% benchmark.",
                }

    return bottleneck


def generate_recommendations(diagnostics: list[dict], bottleneck: Optional[dict], comparison: dict, top_n: int = 3) -> list[dict]:
    """Generate actionable recommendations from diagnostics."""
    recs = []

    # From bottleneck
    if bottleneck:
        stage = bottleneck["stage"]
        if "Click" in stage and "Landing" not in stage:
            recs.append({
                "priority": 1,
                "action": "Improve ad creative and targeting",
                "reason": f"Bottleneck at {stage}: {bottleneck['rate']}% vs {bottleneck['benchmark']}%",
                "steps": ["Test new hooks in first 3 seconds", "Try different ad formats (video, UGC, carousel)", "Test new audience segments"],
            })
        elif "Landing Page" in stage and "Purchase" not in stage:
            recs.append({
                "priority": 1,
                "action": "Fix click-to-page-view drop-off",
                "reason": f"Bottleneck at {stage}: {bottleneck['rate']}% vs {bottleneck['benchmark']}%",
                "steps": ["Check page load speed (target < 3s)", "Verify mobile rendering", "Check for redirect chains", "Ensure ad-to-page message match"],
            })
        elif "Purchase" in stage:
            recs.append({
                "priority": 1,
                "action": "Improve landing page conversion",
                "reason": f"Bottleneck at {stage}: {bottleneck['rate']}% vs {bottleneck['benchmark']}%",
                "steps": ["Strengthen headline and value proposition", "Add social proof above the fold", "Simplify CTA and reduce form fields", "Test pricing or offer structure"],
            })

    # From diagnostics
    for diag in diagnostics:
        if diag["severity"] == "critical" and len(recs) < top_n:
            recs.append({
                "priority": len(recs) + 1,
                "action": f"Address critical: {diag['metric']}",
                "reason": diag["message"],
                "steps": ["Investigate root cause", "Test changes", "Monitor for 3-5 days"],
            })
        elif diag["severity"] == "warning" and "fatigue" in diag.get("message", "").lower() and len(recs) < top_n:
            recs.append({
                "priority": len(recs) + 1,
                "action": "Rotate creatives to combat fatigue",
                "reason": diag["message"],
                "steps": ["Prepare 2-3 new creative variants", "Test new audiences", "Reduce budget until new creatives are live"],
            })

    # Scaling recommendation if things are going well
    roas_data = comparison.get("roas", {})
    if roas_data.get("direction") == "up" and roas_data.get("current", 0) >= 2.0 and len(recs) < top_n:
        recs.append({
            "priority": len(recs) + 1,
            "action": "Scale winning strategy",
            "reason": f"ROAS improved to {roas_data['current']} (up {roas_data.get('change_pct', 0)}%)",
            "steps": ["Increase daily budget by 15-20%", "Monitor CPA daily", "Prepare backup creatives"],
        })

    # Pad with generic if needed
    if len(recs) < top_n:
        recs.append({
            "priority": len(recs) + 1,
            "action": "Continue monitoring",
            "reason": "No critical issues detected",
            "steps": ["Review metrics in 3-5 days", "Keep testing new creatives", "Document what's working"],
        })

    return recs[:top_n]


def build_report(filepath: str, period: str, compare: bool, top_n: int) -> dict:
    """Main entry point: load data, analyze, and build the full report."""
    rows, available_cols, missing_cols = load_csv(filepath)

    if not rows:
        return {"error": "No data rows found in file."}

    # Warnings
    warnings = []
    if "purchases" not in available_cols and "revenue" not in available_cols:
        warnings.append("No conversion data — cannot calculate ROAS or purchase rates.")
    if "link_clicks" not in available_cols and "unique_link_clicks" not in available_cols:
        warnings.append("No click data — cannot calculate CTR or CPC.")
    if "landing_page_views" not in available_cols:
        warnings.append("No landing page view data — cannot calculate LP View Rate.")
    if "frequency" not in available_cols:
        warnings.append("No frequency data — creative fatigue detection unavailable.")

    # Group by period
    groups = group_by_period(rows, period)
    if not groups:
        return {"error": "Could not parse any dates from the data."}

    # Current and previous period
    current_label, current_rows = groups[-1]
    current_summary = aggregate_rows(current_rows)

    previous_summary = {}
    comparison = {}
    previous_label = None
    if compare and len(groups) >= 2:
        previous_label, previous_rows = groups[-2]
        previous_summary = aggregate_rows(previous_rows)
        comparison = compute_comparison(current_summary, previous_summary)

    # Daily breakdown (always compute for the current period)
    daily_groups = group_by_period(current_rows, "daily")
    daily_breakdown = []
    for day_label, day_rows in daily_groups:
        day_agg = aggregate_rows(day_rows)
        day_agg["date"] = day_label
        daily_breakdown.append(day_agg)

    # Diagnostics
    diagnostics = run_diagnostics(current_summary, comparison)
    bottleneck = find_bottleneck(current_summary)
    recommendations = generate_recommendations(diagnostics, bottleneck, comparison, top_n)

    # Build report
    report: dict[str, Any] = {
        "report_type": period,
        "period": {"label": current_label},
        "data_quality": {
            "total_rows": len(rows),
            "available_columns": available_cols,
            "missing_columns": missing_cols,
            "warnings": warnings,
        },
        "summary": current_summary,
    }

    if compare and previous_label:
        report["previous_period"] = {"label": previous_label}
        report["comparison"] = comparison

    report["daily_breakdown"] = daily_breakdown
    report["diagnostics"] = diagnostics

    if bottleneck:
        report["bottleneck"] = bottleneck

    report["recommendations"] = recommendations
    report["generated_at"] = datetime.utcnow().isoformat() + "Z"

    return report


def main():
    parser = argparse.ArgumentParser(description="Analyze ad performance data and produce summaries.")
    parser.add_argument("--input", "-i", required=True, help="Path to input CSV file")
    parser.add_argument("--period", "-p", default="weekly", choices=["daily", "weekly", "monthly"],
                        help="Aggregation period (default: weekly)")
    parser.add_argument("--compare", "-c", action="store_true", default=True,
                        help="Include period-over-period comparison (default: true)")
    parser.add_argument("--no-compare", dest="compare", action="store_false",
                        help="Disable period-over-period comparison")
    parser.add_argument("--top-n", "-n", type=int, default=3,
                        help="Number of recommendations (default: 3)")
    parser.add_argument("--output", "-o", help="Output file path (default: stdout)")
    args = parser.parse_args()

    report = build_report(args.input, args.period, args.compare, args.top_n)

    output = json.dumps(report, indent=2, ensure_ascii=False)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"Report written to {args.output}", file=sys.stderr)
    else:
        print(output)


if __name__ == "__main__":
    main()

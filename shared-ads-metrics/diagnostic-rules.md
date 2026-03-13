# Diagnostic Rules — Shared Reference

## Funnel Stages

The advertising funnel flows in this order:

```
Impressions → Link Clicks → Landing Page Views → Add to Cart → Initiate Checkout → Purchase
```

Each transition has a conversion rate. The weakest transition is the bottleneck.

## Diagnostic Decision Tree

### Stage 1: Ad Level (Impressions → Clicks)

| Condition | Diagnosis | Recommendation |
|-----------|-----------|----------------|
| CTR < 0.8% | Weak creative or wrong audience | Test new hooks, visuals, or ad copy. Consider audience expansion. |
| CTR 0.8% - 1.5% | Moderate — room to improve | A/B test headlines and thumbnails. Check if audience is too broad. |
| CTR > 1.5% | Strong creative engagement | Creative is working. Focus optimization downstream. |

### Stage 2: Click-to-Page (Clicks → Landing Page Views)

| Condition | Diagnosis | Recommendation |
|-----------|-----------|----------------|
| LP View Rate < 50% | Major drop-off between click and page load | Check page speed, mobile rendering, redirect chains, or click fraud. |
| LP View Rate 50% - 70% | Moderate loss | Optimize page load time. Check ad-to-page message match. |
| LP View Rate > 70% | Healthy transition | No major issues at this stage. |

### Stage 3: Page-to-Action (LPV → Purchase or Registration)

| Condition | Diagnosis | Recommendation |
|-----------|-----------|----------------|
| Purchase Rate (from LPV) < 2% | Landing page or offer problem | Improve headline, offer clarity, social proof, or CTA. |
| Purchase Rate (from LPV) 2% - 5% | Moderate conversion | Test price, urgency, testimonials, or page layout. |
| Purchase Rate (from LPV) > 5% | Strong conversion | Focus on scaling spend and maintaining quality. |

### Stage 4: Checkout Funnel (ATC → Checkout → Purchase)

| Condition | Diagnosis | Recommendation |
|-----------|-----------|----------------|
| ATC-to-Checkout < 40% | Checkout friction or price shock | Simplify checkout, show total earlier, add trust signals. |
| Checkout-to-Purchase < 50% | Payment friction or abandonment | Check payment methods, add urgency, consider exit-intent offers. |

## Compound Diagnostics

### Creative Fatigue Detection
```
IF frequency > 3.0 AND (CTR declining week-over-week OR cost_per_result rising)
THEN: Likely creative fatigue. Rotate creatives or refresh audiences.
```

### Audience Saturation
```
IF frequency > 4.0 AND CPM rising AND CTR declining
THEN: Audience is saturated. Expand targeting or find new audiences.
```

### Scaling Problem
```
IF spend increased > 30% AND ROAS decreased > 15%
THEN: Scaling too aggressively. Reduce increment to 15-20% per day.
```

### Misleading ROAS
```
IF ROAS > target BUT purchases < 5
THEN: Insufficient sample size. ROAS is not statistically reliable.
```

## Severity Levels

| Level | Icon | Meaning |
|-------|------|---------|
| Critical | 🚨 | Losing money or major bottleneck. Act immediately. |
| Warning | ⚠️ | Underperforming. Should investigate within 48 hours. |
| Info | ℹ️ | Observation worth noting. No urgent action needed. |
| Positive | ✅ | Metric is healthy. No action required. |

## Priority Order

When multiple issues are found, prioritize by:
1. **Revenue impact** — issues closest to the purchase step first
2. **Spend waste** — high-spend low-return items
3. **Volume** — higher-spend campaigns before low-spend tests
4. **Trend** — worsening metrics before stable ones

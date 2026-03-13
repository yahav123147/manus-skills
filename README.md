# Manus Skills — Ad Performance Analysis

Two portable, file-based AI skills for analyzing Meta Ads (and other ad platform) performance data.

## Repository Structure

```
manus-skills/
├── README.md                          ← You are here
├── SAMPLE_DATA_SCHEMA.md              ← Normalized input format spec
├── MANUS_IMPORT_NOTES.md              ← How to upload/import into Manus
│
├── ads-performance-summary/           ← SKILL 1: Period summaries + diagnostics
│   ├── SKILL.md                       ← Main skill definition
│   ├── metrics.md                     ← Metrics this skill produces
│   ├── output-format.md               ← JSON + human-readable output spec
│   ├── examples.md                    ← Sample inputs and expected outputs
│   └── scripts/
│       └── analyze_ads_performance.py ← Standalone analysis script
│
├── winning-ad-analyzer/               ← SKILL 2: Ad ranking + classification
│   ├── SKILL.md                       ← Main skill definition
│   ├── metrics.md                     ← Ranking dimensions + composite score
│   ├── output-format.md               ← JSON + human-readable output spec
│   ├── examples.md                    ← Sample inputs and expected outputs
│   └── scripts/
│       └── rank_ads.py                ← Standalone ranking script
│
└── shared-ads-metrics/                ← Shared reference layer
    ├── metric-definitions.md          ← All metric formulas
    ├── diagnostic-rules.md            ← Funnel diagnostics + decision tree
    └── data-source-notes.md           ← Data format, normalization, caveats
```

## Skills Overview

| Skill | Purpose | Input | Output |
|-------|---------|-------|--------|
| **Ads Performance Summary** | Daily/weekly/monthly summaries with diagnostics | Normalized CSV | KPI table, period comparison, bottleneck, recommendations |
| **Winning Ad Analyzer** | Rank ads, detect misleading winners, classify actions | Normalized CSV | Rankings by dimension, classifications (scale/monitor/pause/retest) |

## Quick Start — Test Locally

### 1. Test the performance summary script

```bash
cd ads-performance-summary/scripts
python analyze_ads_performance.py --input ../../sample_data.csv --period weekly --compare
```

### 2. Test the ad ranking script

```bash
cd winning-ad-analyzer/scripts
python rank_ads.py --input ../../sample_data.csv --min-spend 50 --min-purchases 3
```

### 3. Review skill definitions

Open any `SKILL.md` to see the full skill specification. Each skill is self-contained
with references to shared metrics in `../shared-ads-metrics/`.

## Dependencies

Both Python scripts use **only standard library modules**:
- `csv`, `json`, `argparse`, `sys`, `collections`, `datetime`

No `pip install` needed. Python 3.9+ required.

## How to Review

1. **Start with `SKILL.md`** in each skill folder — this is what an AI agent reads
2. **Check `metrics.md`** — understand what gets calculated
3. **Check `output-format.md`** — see the exact output structure
4. **Check `examples.md`** — see real input/output pairs
5. **Run the scripts** — verify they work on your data

## How to Package for Manus

See `MANUS_IMPORT_NOTES.md` for detailed instructions on uploading each skill.

**Quick version:**
- Each skill folder (`ads-performance-summary/` or `winning-ad-analyzer/`) can be uploaded independently
- The `shared-ads-metrics/` folder should be included alongside or merged into each skill
- Manus looks for `SKILL.md` with YAML front matter containing a `name` field

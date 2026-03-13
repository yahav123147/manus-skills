# Manus Import Notes

## How to Upload Skills to Manus

### Option A: Upload Entire Repository

1. Push this repository to GitHub (public or private with Manus access)
2. In Manus, go to **Skills** → **Import from GitHub**
3. Enter the repository URL
4. Manus will find the root `SKILL.md` (if present) or scan for `SKILL.md` files in subdirectories

**Note:** If Manus only supports a single `SKILL.md` per import, use Option B.

### Option B: Upload Each Skill Separately

Package each skill as an independent folder/zip:

**Skill 1: Ads Performance Summary**
```
ads-performance-summary/
├── SKILL.md           ← Manus reads this first
├── metrics.md
├── output-format.md
├── examples.md
├── shared-metrics/    ← Copy shared-ads-metrics/ here
│   ├── metric-definitions.md
│   ├── diagnostic-rules.md
│   └── data-source-notes.md
└── scripts/
    └── analyze_ads_performance.py
```

**Skill 2: Winning Ad Analyzer**
```
winning-ad-analyzer/
├── SKILL.md           ← Manus reads this first
├── metrics.md
├── output-format.md
├── examples.md
├── shared-metrics/    ← Copy shared-ads-metrics/ here
│   ├── metric-definitions.md
│   ├── diagnostic-rules.md
│   └── data-source-notes.md
└── scripts/
    └── rank_ads.py
```

**Steps for Option B:**
1. Copy the skill folder
2. Copy `shared-ads-metrics/` into the skill folder as `shared-metrics/`
3. Update `../shared-ads-metrics/` references in SKILL.md to `shared-metrics/`
4. Zip the folder
5. Upload to Manus via **Skills** → **Import**

### Option C: Upload via Manus CLI (if available)

```bash
manus skill import ./ads-performance-summary/
manus skill import ./winning-ad-analyzer/
```

## SKILL.md Requirements for Manus

Based on observed Manus behavior:

1. **YAML front matter is required.** Every `SKILL.md` must start with:
   ```yaml
   ---
   name: Skill Name Here
   description: One-line description
   version: 1.0.0
   author: your-name
   ---
   ```

2. **`name` field is mandatory.** Without it, Manus returns: "SKILL.md must have valid YAML front matter with name field."

3. **Description section** should follow immediately after front matter.

4. **Trigger section** helps Manus know when to activate the skill.

## What Might Need Adjustment After Upload

| Item | Risk | Adjustment |
|------|------|------------|
| `../shared-ads-metrics/` references | Medium | If importing skills individually, copy shared files into each skill folder and update paths |
| Python script paths | Low | Manus may need `scripts/` to be at a specific location. Test after upload. |
| Python version | Low | Scripts use Python 3.9+ features (type hints). Most Manus environments should support this. |
| CSV file paths | Low | Scripts accept `--input` argument. Manus will need to pass the correct file path. |
| File encoding | Low | Scripts use `utf-8-sig` to handle BOM. Should work with any UTF-8 CSV. |

## Conservative Assumptions

These skills were designed with conservative assumptions:

1. **No undocumented Manus APIs** — Skills rely only on file reading and Python execution.
2. **No persistent state** — Each run is independent. No database or session required.
3. **No network access** — Scripts work entirely offline with local CSV files.
4. **Standard library only** — Python scripts have zero external dependencies.
5. **File-based I/O** — Input is CSV, output is JSON to stdout or file. No streaming or real-time.
6. **Single-file input** — Each script processes one CSV at a time. No multi-file joins.

## Compatibility Risks

| Risk | Likelihood | Mitigation |
|------|-----------|------------|
| Manus doesn't support Python scripts alongside SKILL.md | Low | Scripts are optional helpers. SKILL.md contains all logic for an LLM to follow without scripts. |
| Manus expects a different folder structure | Medium | Each skill is self-contained. Easy to restructure if needed. |
| Manus has a different YAML front matter schema | Low | Current schema (`name`, `description`, `version`, `author`) is minimal and likely compatible. |
| Manus can't read referenced markdown files | Low | All critical information is in SKILL.md itself. Referenced files provide depth but aren't required. |
| Manus has file size limits | Very Low | Largest file (Python script) is ~15KB. All markdown files are < 10KB each. |

## Testing Checklist

Before uploading to Manus:

- [ ] Both Python scripts run locally without errors
- [ ] Scripts produce valid JSON output
- [ ] SKILL.md files have valid YAML front matter
- [ ] All internal file references use correct relative paths
- [ ] Sample CSV data produces expected output (compare with examples.md)

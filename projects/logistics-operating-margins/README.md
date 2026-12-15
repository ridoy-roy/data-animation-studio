# Global logistics operating margins | 2006–2025

A personal financial analysis and data storytelling case study by Ridoy Roy. Compare reported group-level operating profitability across ten selected global transport and logistics companies. This is not a top-ten global profitability ranking or a freight-forwarding-only comparison.

## What the data shows

| Reported fiscal year | Company with highest margin in this sample | Operating margin |
|---|---|---:|
| 2006 | Maersk | 14.4% |
| 2022 | Maersk | 37.9% |
| 2025 | Expeditors | 9.5% |

The 2022 and 2025 results were achieved by different groups. Rate cycles, changes in business scope and accounting treatment affect the comparison; no causal attribution is inferred from these ratios alone.

## Evidence and reproducibility

- [Source data — 100 observations](Logistics_Margin_Data.csv): revenue, operating profit, units, calculated margin and row-level source links.
- [Audit log](Audit_Log.csv): previous and corrected values, old and replacement sources, review status.
- [Methodology and limitations](Methodology_and_LinkedIn_Post.md): accounting definitions, fiscal-year differences, comparability and music attribution.
- [Arithmetic validation](validate.py): independently rerun the checks with Python.
- [Animation renderer](render_reach.py): produce a silent 41.5-second 4:5 MP4; smooth interpolation is marked as illustrative.
- [Logo sources](Logo_Sources.csv): identification marks belong to their owners. No third-party logo/font/music binaries are distributed in this public folder.

### Run locally

Install Python 3.11+, Pillow and FFmpeg. Run from this directory:
```bash
python validate.py
python -m pip install Pillow
python render_reach.py
```
The renderer uses locally installed DejaVu Sans fonts and text identification by default, unless the operator supplies licensed or otherwise authorized local assets in `logos/` and `fonts/`. The public render intentionally omits music.

### Data quality

All 100 ratios recalculate to one decimal from referenced reported amounts. Thirty rows were strengthened by replacing secondary references with issuer reports/SEC evidence; 70 previously sourced rows were recalculated. The original and corrected values are tracked. In particular, UPS FY2016 uses the reported FY2016 statement (9.0%) instead of a later/secondary presentation (12.5%). This is a reproducible research dataset, not audited financial statements or an assurance opinion. Ten selected years, not a continuous annual dataset. Between reporting dates the animation interpolates purely for visualization; no intermediate values should be treated as observations.

Independent analysis from public information. Views are personal; no employer affiliation, endorsement or confidential information is implied.

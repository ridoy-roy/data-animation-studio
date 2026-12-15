# Global Logistics Operating Margins | 2006–2025

A comparative financial analysis of ten selected global logistics and transportation groups, based on 100 reported financial observations.

![2025 reported operating margins](preview.png)

## Key findings

| Company | Financial observation |
|---|---|
| Maersk | Operating margin peaked at 37.9% in 2022 before declining to 6.5% in 2025. |
| DSV | Margin declined from 9.1% to 6.1% in 2025, during the Schenker acquisition and integration. |
| C.H. Robinson | Margin improved from 3.8% to 4.9% in 2025 despite declining revenue. |
| Expeditors | Led the selected group in 2025 with a 9.5% operating margin. |

[Read the company-specific analysis and supporting sources](Company_Insights.md).

## Data and methodology

Operating margin = reported operating profit (EBIT) ÷ revenue × 100.

Sources include annual reports, SEC filings and issuer disclosures. The analysis covers ten selected fiscal years, not a continuous annual series. Interpolated values are illustrative. Group business models and reporting periods differ; NX FY2021 covers nine months. This is not a global top-ten ranking.

- [Financial dataset and source references](Logistics_Margin_Data.csv)
- [Methodology and limitations](Methodology_and_LinkedIn_Post.md)
- [Validation and correction log](Audit_Log.csv)
- [Python animation code](render_editorial.py)

<details>
<summary>Reproduce the analysis and animation</summary>

Install Python 3.11+, Pillow and FFmpeg. Run from this directory:

```bash
python validate.py
python -m pip install "Pillow>=10.4,<14"
python render_editorial.py --snapshot 2025
python render_editorial.py
```

Outputs are saved under `output/`. Snapshot export does not require FFmpeg. The public renderer uses text labels and is silent; authorized local assets are optional. [Logo sources](Logo_Sources.csv) · [Alternative light renderer](render_reach.py).

All 100 margins reconcile to reported amounts at one decimal place. Thirty source references were strengthened; the other 70 observations were recalculated. See the correction log for changes, including UPS FY2016. Arithmetic validation is not independent financial assurance.

The navy theme uses measured text contrast of approximately 17:1 against the canvas, compared with the [WCAG normal-text benchmark of 4.5:1](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum). Engagement effects have not been established.

</details>

Independent educational analysis of public financial information. No company affiliation or endorsement is implied.

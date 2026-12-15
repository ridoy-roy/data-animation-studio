# Data Animation Studio

Financial analysis and data storytelling through reproducible Python animations.

## Global Logistics Operating Margins | 2006–2025

[![2025 operating margins](projects/logistics-operating-margins/preview.png)](projects/logistics-operating-margins/README.md)

A comparative analysis of ten global logistics and transportation groups, using 100 source-linked financial observations across ten selected fiscal years.

[Explore the project](projects/logistics-operating-margins/README.md) · [Financial dataset](projects/logistics-operating-margins/Logistics_Margin_Data.csv) · [Company insights](projects/logistics-operating-margins/Company_Insights.md)

## Global Air Freight Forwarders | 2016–2026

An animated comparison of global air freight forwarding rankings.

[Sources and methodology](docs/air-freight.md)

## Technology

Python, Pillow, SciPy and FFmpeg.

<details>
<summary>Run the animation engine</summary>

Install Python 3.11+ and FFmpeg.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python studio.py examples/synthetic.csv --synthetic --source "Synthetic demonstration" --output output/demo.mp4
```

[CSV specification](docs/data-format.md) · [Publication checklist](docs/publication-checklist.md) · [Synthetic demo](assets/demo.gif)

The public engine exports silent animations. Third-party logos, music and branded footage are not distributed. No open-source license has been selected.

</details>

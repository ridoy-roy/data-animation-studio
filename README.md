# Data Animation Studio

A reproducible Python framework for creating short, data-driven ranking animations for social video and portfolio projects.

![Synthetic ranking animation preview](assets/demo.gif)

*Reduced-frame-rate preview: fictional forwarders and synthetic figures. The example is a demonstration of the animation engine.*

## What it does

- Validates annual rankings and preserves exact published observations.
- Uses continuous, shape-preserving interpolation for consecutive observations.
- Changes membership when companies enter or leave the ranked list, without inventing missing annual figures.
- Keeps labels, bars, values and optional logos together during ranking changes.
- Uses a fixed bar scale, readable vertical framing and explicit methodology notes.
- Exports H.264 MP4 and individual PNG frames.

## Quick start

Install Python 3.11 or later and make FFmpeg available on your PATH.

```bash
python -m venv .venv
# Activate the environment on your operating system.
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python studio.py examples/synthetic.csv --synthetic --source "Synthetic demonstration" --output output/demo.mp4
```

The default output is 1080 × 1350 at 30 fps. It is silent and can be combined with audio you have permission to use. For a still image, supply `--snapshot 2024 --output output/preview.png`.

Use `--help` to see available settings, including timeline speed, hold duration, measurement units, chart title and optional local logos.

## Projects

| Project | Status | Details |
| --- | --- | --- |
| Synthetic ranking demo | Available | Runnable sample, illustrated above |
| Global air freight forwarders, 2016–2026 | Method documented | [Sources and methodology](docs/air-freight.md) |
| **Global logistics operating margins, 2006–2025** | **Published case study** | [Data, validation, methodology and renderer](projects/logistics-operating-margins/README.md) |

## Data and assets

See the [CSV specification](docs/data-format.md) and [publication checklist](docs/publication-checklist.md). Real-world use requires a verified dataset and appropriate rights to any third-party assets. The repository contains original code, clearly labeled fictional numerical examples, and a real-world logistics financial case study with row-level public financial sources. The original branded air-freight footage, source dataset, logos, fonts, voice stems and music are excluded from this public repository.

This is a personal educational visualization project using published information. Rankings are descriptive of the stated measurement and do not evaluate service quality. Company names and marks, when supplied by the operator, identify the relevant entities. No sponsorship or endorsement is implied.

## Development

Run the tests before changing the ranking or rendering logic. Contributions and reuse remain subject to applicable permissions. No open-source license has been selected at this stage.

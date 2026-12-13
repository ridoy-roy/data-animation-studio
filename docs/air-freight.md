# Case study: Global air freight forwarding rankings

## Scope

The original finished video visualizes the 15 highest-ranked forwarders in each of the 11 Transport Topics annual editions from 2016 through 2026, measured in metric tons of air cargo. The 2026 edition represents cargo volumes for 2025. Edition dates and underlying reporting periods must remain distinct. Estimates are marked as reported by the publisher.

## Sources

Verify the ranked rows and estimate footnotes in each edition before building a local dataset. The final edition is also cross-checked against Armstrong & Associates' list.

- [2016 Transport Topics annual edition](https://www.ttnews.com/logistics/airfreight/2016)
- [2017 Transport Topics annual edition](https://www.ttnews.com/logistics/airfreight/2017)
- [2018 Transport Topics annual edition](https://www.ttnews.com/logistics/airfreight/2018)
- [2019 Transport Topics annual edition](https://www.ttnews.com/logistics/airfreight/2019)
- [2020 Transport Topics annual edition](https://www.ttnews.com/logistics/airfreight/2020)
- [2021 Transport Topics annual edition](https://www.ttnews.com/logistics/airfreight/2021)
- [2022 Transport Topics annual edition](https://www.ttnews.com/logistics/airfreight/2022)
- [2023 Transport Topics annual edition](https://www.ttnews.com/logistics/airfreight/2023)
- [2024 Transport Topics annual edition](https://www.ttnews.com/logistics/airfreight/2024)
- [2025 Transport Topics annual edition](https://www.ttnews.com/logistics/airfreight/2025)
- [2026 Transport Topics annual edition](https://www.ttnews.com/logistics/airfreight/2026)
- [Armstrong & Associates — Top 25 Global Air Freight Forwarders](https://www.3plogistics.com/3pl-market-info-resources/3pl-market-information/aas-top-25-global-air-freight-forwarders-list/)

## Reproduction

Create a local CSV following the documented schema. Each edition should contain 15 distinct providers, ordered by published cargo volume. Preserve source labels and estimate markings; use stable identifiers across editions and record any name changes explicitly. Use the neutral ranking design, the same fixed bar scale throughout, and the full chart in the closing frame. The 2026 source references belong in the caption and on the video itself.

```bash
python studio.py local/airfreight.csv --title "Top 15 air freight forwarders" --unit "metric tons" --source "Transport Topics | annual editions 2016–2026" --output output/airfreight.mp4
```

Add optional logos only from a local directory of assets you are authorized to use. The original project includes brand identifiers, original score and synthesized narration; the public renderer has no bundled third-party data or assets and produces a silent video. It is an adaptable implementation of the animation technique, not an identical reconstruction of the original branded final cut.

Continuous values between published editions are illustrative. A ranking change in the animation is not evidence of a precise historical date. IN and OUT denote changes in top-15 membership, not business formation or closure. Published volumes are not used to score service quality or recommend providers.

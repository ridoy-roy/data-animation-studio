"""Validate the published dataset without fetching external sites."""
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from urllib.parse import urlparse
import csv

p = Path(__file__).parent / "Logistics_Margin_Data.csv"
rows = list(csv.DictReader(p.open(encoding="utf-8")))
companies = {"CHR", "DHL", "DSV", "EXPD", "FDX", "JBH", "KN", "MAERSK", "NX", "UPS"}
years = {2006, 2011, 2015, 2016, 2020, 2021, 2022, 2023, 2024, 2025}
seen = Counter()
for row in rows:
    company, year = row["company"], int(row["year"])
    seen[company, year] += 1
    revenue, ebit = Decimal(row["revenue"]), Decimal(row["operating_profit"])
    assert revenue > 0 and revenue.is_finite() and ebit.is_finite()
    expected = (100 * ebit / revenue).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    assert expected == Decimal(row["margin_pct"]), (company, year, expected)
    assert urlparse(row["source"]).scheme == "https" and urlparse(row["source"]).netloc
    assert "stockrat.com" not in row["source"] and "edgar.tools" not in row["source"]
    assert row["unit"] and row["note"]
assert set(seen) == {(c, y) for c in companies for y in years}
assert len(rows) == 100 and all(n == 1 for n in seen.values())
print("PASS: 100/100 margins reconcile; 100/100 have a source, amounts and unit; 10 companies × 10 years; no duplicate keys.")
print("This validates arithmetic, coverage and source metadata, not the external filings themselves.")

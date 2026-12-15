"""Validate the financial dataset and its correction log. No network required."""
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from urllib.parse import urlparse
import csv

ROOT = Path(__file__).parent
COMPANIES = {"CHR", "DHL", "DSV", "EXPD", "FDX", "JBH", "KN", "MAERSK", "NX", "UPS"}
YEARS = {2006, 2011, 2015, 2016, 2020, 2021, 2022, 2023, 2024, 2025}
EXPECTED = {(c, y) for c in COMPANIES for y in YEARS}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def load(path):
    with Path(path).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))

def validate(data_path=ROOT / "Logistics_Margin_Data.csv", audit_path=ROOT / "Audit_Log.csv"):
    rows, audit = load(data_path), load(audit_path)
    seen = Counter()
    indexed = {}
    for row in rows:
        company, year = row["company"], int(row["year"])
        key = (company, year)
        seen[key] += 1
        indexed[key] = row
        revenue, ebit = Decimal(row["revenue"]), Decimal(row["operating_profit"])
        require(revenue.is_finite() and revenue > 0 and ebit.is_finite(), f"{key}: invalid reported values")
        expected = (100 * ebit / revenue).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        require(expected == Decimal(row["margin_pct"]), f"{key}: margin does not reconcile")
        source = urlparse(row["source"])
        require(source.scheme == "https" and bool(source.netloc), f"{key}: source URL missing")
        require(source.hostname not in {"stockrat.com", "www.stockrat.com", "app.edgar.tools"}, f"{key}: outdated secondary source")
        require(bool(row["unit"] and row["note"]), f"{key}: missing unit or note")
    require(set(seen) == EXPECTED and len(rows) == 100 and all(n == 1 for n in seen.values()), "Expected 10 companies × 10 years without duplicates")
    audit_keys = Counter((r["company"], int(r["year"])) for r in audit)
    require(audit_keys == seen, "Audit log coverage mismatch")
    for item in audit:
        key = (item["company"], int(item["year"]))
        row = indexed[key]
        require(Decimal(item["new_margin"]) == Decimal(row["margin_pct"]), f"{key}: audit margin mismatch")
        require(item["new_source"] == row["source"], f"{key}: audit source mismatch")
    return {"observations": len(rows), "audit_rows": len(audit)}

if __name__ == "__main__":
    result = validate()
    print(f"PASS: {result['observations']}/100 margins reconcile; source metadata, coverage and all {result['audit_rows']} audit rows match.")
    print("Checks arithmetic, coverage and source metadata, not the external filings themselves.")

"""Recalculate Table 8 from the preserved original HTTP observations."""
import csv, statistics
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
base = Path(__file__).resolve().parent / "results"
with (base / "raw_timings.csv").open(encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
def fmt(x):
    return Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
for key in sorted({r["query"] for r in rows}):
    x = sorted(float(r["elapsed_ms"]) for r in rows if r["query"] == key and r["phase"] == "measure")
    assert len(x) == 20
    j = 0.95 * (len(x)-1)
    i = int(j)
    p95 = x[i] + (j-i)*(x[i+1]-x[i])
    print(key, len(x), fmt(statistics.mean(x)), fmt(statistics.stdev(x)), fmt(statistics.median(x)), fmt(p95))

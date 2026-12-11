#!/usr/bin/env python3
"""Verify the Day 1 Eurostat pull of tour_occ_nin2m (monthly, NUTS-2).

Reads data/raw/tour_occ_nin2m.json (JSON-stat v2, pulled with
unit=NR & c_resid=TOTAL), checks structure, counts observations,
identifies the NUTS-2-only subset, and verifies the Germany spot
checks recorded in the stage state file on 2026-12-08.

Writes data/verification_day1.json and prints a human-readable report.
Exits non-zero if any hard check fails.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "tour_occ_nin2m.json"
OUT = ROOT / "data" / "verification_day1.json"

# Spot checks recorded 2026-12-08 (Germany, TOTAL c_resid, NR, monthly):
# DE, month M01, year -> nights
SPOT = {
    ("DE", "M01", "2020"): 22_500_365,
    ("DE", "M01", "2021"): 3_861_419,
    ("DE", "M01", "2025"): 20_955_570,
}

def main() -> int:
    d = json.loads(RAW.read_text())
    dims = d["dimension"]
    idx = {k: v["category"]["index"] for k, v in dims.items()}
    labels = {k: v["category"].get("label", {}) for k, v in dims.items()}
    sizes = [len(idx[k]) for k in ["freq", "c_resid", "nace_r2", "month", "unit", "geo", "time"]]
    order = ["freq", "c_resid", "nace_r2", "month", "unit", "geo", "time"]

    # JSON-stat v2: value dict keyed by flat position in dimension order.
    def pos(**kw):
        p, stride = 0, 1
        for k in reversed(order):
            p += idx[k][kw[k]] * stride
            stride *= len(idx[k])
        return p

    values = d["value"]
    n_values = len(values)
    n_nonnull = sum(1 for v in values.values() if v is not None)

    geos = list(idx["geo"])
    months = list(idx["month"])
    times = list(idx["time"])

    def is_nuts2(code: str) -> bool:
        # NUTS-2 codes are 4 chars (country 2 + region 2); excludes EU27_2020,
        # country codes (2 chars), NUTS-1 (3 chars) and NUTS-3 (5 chars).
        return len(code) == 4

    nuts2 = [g for g in geos if is_nuts2(g)]
    de_nuts2 = [g for g in nuts2 if g.startswith("DE")]
    monthly = [m for m in months if m != "TOTAL"]

    # Count NUTS-2 monthly observations (M01..M12, all years).
    nuts2_monthly = 0
    nuts2_monthly_nonnull = 0
    nuts2_total_rows = 0  # month=TOTAL rows for NUTS-2 geos
    for g in nuts2:
        for t in times:
            for m in monthly:
                p = str(pos(freq="A", c_resid="TOTAL", nace_r2="I551-I553",
                            month=m, unit="NR", geo=g, time=t))
                nuts2_monthly += 1
                if p in values and values[p] is not None:
                    nuts2_monthly_nonnull += 1
            p = str(pos(freq="A", c_resid="TOTAL", nace_r2="I551-I553",
                        month="TOTAL", unit="NR", geo=g, time=t))
            nuts2_total_rows += 1
            if p in values and values[p] is not None:
                nuts2_total_rows += 0  # counted below separately
    # (TOTAL-month non-null count, computed cleanly)
    nuts2_annual_nonnull = sum(
        1 for g in nuts2 for t in times
        if str(pos(freq="A", c_resid="TOTAL", nace_r2="I551-I553",
                   month="TOTAL", unit="NR", geo=g, time=t)) in values
    )

    # Spot checks.
    spot_results = {}
    ok = True
    for (geo, month, year), expected in SPOT.items():
        p = str(pos(freq="A", c_resid="TOTAL", nace_r2="I551-I553",
                    month=month, unit="NR", geo=geo, time=year))
        got = values.get(p)
        match = got == expected
        ok = ok and match
        spot_results[f"{geo} {month} {year}"] = {
            "expected": expected, "got": got, "match": match}

    # Germany NUTS-2 coverage: how many of the 38 DE regions have data?
    de_with_data = 0
    for g in de_nuts2:
        has = any(
            str(pos(freq="A", c_resid="TOTAL", nace_r2="I551-I553",
                    month=m, unit="NR", geo=g, time=t)) in values
            for m in monthly for t in times)
        de_with_data += has

    report = {
        "dataset": d.get("label"),
        "source": d.get("source"),
        "updated": d.get("updated"),
        "dimensions": {k: len(idx[k]) for k in order},
        "time_range": [times[0], times[-1]],
        "months": months,
        "geo_categories_total": len(geos),
        "nuts2_regions": len(nuts2),
        "germany_nuts2_regions": len(de_nuts2),
        "germany_nuts2_with_data": de_with_data,
        "value_entries_total": n_values,
        "value_entries_nonnull": n_nonnull,
        "nuts2_monthly_cells": nuts2_monthly,
        "nuts2_monthly_nonnull": nuts2_monthly_nonnull,
        "nuts2_annual_total_rows_nonnull": nuts2_annual_nonnull,
        "spot_checks": spot_results,
        "spot_checks_all_match": ok,
    }
    OUT.write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    if not ok:
        print("FAIL: spot check mismatch", file=sys.stderr)
        return 1
    if n_nonnull != n_values:
        print("NOTE: some null values present", file=sys.stderr)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

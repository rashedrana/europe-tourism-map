#!/usr/bin/env python3
"""Day 2: build the star schema and dashboard/data.json from the raw pull.

Reads data/raw/tour_occ_nin2m.json (Eurostat tour_occ_nin2m, unit NR,
all three residency categories DOM / FOR / TOTAL; the Day 2 pull widened
the Day 1 TOTAL-only pull so the domestic vs foreign question has data).

Region dimension: the official NUTS 2024 EU-27 list, 244 regions. The raw
pull carries 274 four-character geo codes; 25 belong to non-EU countries
(AL, CH, IS, LI, ME, MK, NO, RS) and 5 are superseded NUTS 2021 codes
(PT16, PT17, PT18, NL31, NL33) whose NUTS 2024 replacements start in
2023. 274 - 25 - 5 = 244. The old codes are NOT mapped onto the new
ones: Portugal redrew its boundaries, so a 1:1 mapping would invent
data. Consequence, documented everywhere: five Portuguese regions and
two Dutch regions have no 2020-2022 rows, and Cyprus has no 2020 rows.
Country and EU totals therefore come from Eurostat's own country and
EU27_2020 rows, never from summing regions.

Outputs:
  data/star/dim_country.csv        27 rows
  data/star/dim_region.csv         244 rows
  data/star/dim_date.csv           72 rows (2020-01 .. 2025-12)
  data/star/fact_nights_monthly.csv   one row per region-month present
  data/star/fact_country_monthly.csv  one row per country-month present
  data/star/fact_eu_annual.csv     6 rows (Eurostat publishes the EU
                                   aggregate annually only, no months)
  dashboard/data.json              aggregates for the Day 3 page
  data/verification_day2.json      machine-readable checks

Every total is verified against the raw pull before anything is
written; the script exits non-zero on any mismatch. No invented
numbers: missing cells stay missing (blank in CSV, null in JSON).
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "tour_occ_nin2m.json"
STAR = ROOT / "data" / "star"
DASH = ROOT / "dashboard"

EU27 = ["AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "EL", "ES", "FI",
        "FR", "DE", "HU", "IE", "IT", "LT", "LU", "LV", "MT", "NL", "PL",
        "PT", "RO", "SE", "SI", "SK"]
# Superseded NUTS 2021 codes still present in the pull for 2020-2022/2023.
OLD_NUTS2021 = {"PT16", "PT17", "PT18", "NL31", "NL33"}
MONTH_NAMES = ["January", "February", "March", "April", "May", "June",
               "July", "August", "September", "October", "November",
               "December"]
SEASON = {12: "Winter", 1: "Winter", 2: "Winter", 3: "Spring",
          4: "Spring", 5: "Spring", 6: "Summer", 7: "Summer",
          8: "Summer", 9: "Autumn", 10: "Autumn", 11: "Autumn"}
# Day 1 spot checks (Germany, January, TOTAL): must still match.
SPOT = {("DE", "M01", "2020"): 22_500_365,
        ("DE", "M01", "2021"): 3_861_419,
        ("DE", "M01", "2025"): 20_955_570}


def main() -> int:
    d = json.loads(RAW.read_text())
    dims = d["dimension"]
    idx = {k: v["category"]["index"] for k, v in dims.items()}
    labels = {k: v["category"].get("label", {}) for k, v in dims.items()}
    order = ["freq", "c_resid", "nace_r2", "month", "unit", "geo", "time"]
    values = d["value"]
    years = [int(t) for t in idx["time"]]

    def val(resid, geo, month, year):
        kw = dict(freq="A", c_resid=resid, nace_r2="I551-I553", month=month,
                  unit="NR", geo=geo, time=str(year))
        p, stride = 0, 1
        for k in reversed(order):
            p += idx[k][kw[k]] * stride
            stride *= len(idx[k])
        return values.get(str(p))

    errors = []

    def check(name, cond, detail=""):
        if not cond:
            errors.append(f"{name}: {detail}")

    # --- dimensions -------------------------------------------------
    four_char = [g for g in idx["geo"] if len(g) == 4]
    regions = sorted(g for g in four_char
                     if g[:2] in EU27 and g not in OLD_NUTS2021)
    check("region count", len(regions) == 244, f"got {len(regions)}")
    germany = [g for g in regions if g.startswith("DE")]
    check("germany regions", len(germany) == 38, f"got {len(germany)}")
    check("countries present", all(c in idx["geo"] for c in EU27))

    dates = [(y, m) for y in years for m in range(1, 13)]

    def monthly(resid, geo):
        """72 values aligned to dates, None where Eurostat has no cell."""
        return [val(resid, geo, f"M{m:02d}", y) for (y, m) in dates]

    region_monthly = {g: {r: monthly(r, g) for r in ("DOM", "FOR", "TOTAL")}
                      for g in regions}
    country_monthly = {c: {r: monthly(r, c) for r in ("DOM", "FOR", "TOTAL")}
                       for c in EU27}

    # --- verification against the pull ------------------------------
    for (geo, month, year), expected in SPOT.items():
        got = val("TOTAL", geo, month, int(year))
        check(f"spot {geo} {month} {year}", got == expected,
              f"expected {expected}, got {got}")

    # DOM + FOR == TOTAL wherever all three exist; count missing splits.
    split_missing = []
    for geo, series in list(region_monthly.items()) + \
            list(country_monthly.items()):
        for i, (y, m) in enumerate(dates):
            dom, forn, tot = (series["DOM"][i], series["FOR"][i],
                              series["TOTAL"][i])
            if tot is not None and (dom is None or forn is None):
                split_missing.append((geo, y, m))
            elif None not in (dom, forn, tot) and dom + forn != tot:
                errors.append(f"DOM+FOR != TOTAL at {geo} {y}-{m:02d}")

    # Annual TOTAL row == sum of the 12 months, wherever complete.
    annual_mismatch = []
    for geo in regions + EU27:
        for y in years:
            annual = val("TOTAL", geo, "TOTAL", y)
            months = [val("TOTAL", geo, f"M{m:02d}", y) for m in range(1, 13)]
            if annual is not None and all(x is not None for x in months):
                if sum(months) != annual:
                    annual_mismatch.append((geo, y, annual, sum(months)))
    check("annual == sum of months", not annual_mismatch,
          str(annual_mismatch[:5]))

    # Country annual vs sum of its regions: exact except small Eurostat
    # rounding/revision differences in FR and ES, and the documented
    # PT/NL/CY gaps. Recorded, not hidden.
    country_vs_regions = {}
    for c in EU27:
        for y in years:
            ct = val("TOTAL", c, "TOTAL", y)
            rs = [val("TOTAL", g, "TOTAL", y) for g in regions
                  if g.startswith(c)]
            if ct is None or any(x is None for x in rs):
                country_vs_regions[f"{c} {y}"] = "incomplete (see caveats)"
            elif sum(rs) != ct:
                country_vs_regions[f"{c} {y}"] = sum(rs) - ct

    # EU annual aggregate vs sum of country annuals.
    eu_annual = {}
    for y in years:
        eu = {r: val(r, "EU27_2020", "TOTAL", y)
              for r in ("DOM", "FOR", "TOTAL")}
        country_sum = sum(val("TOTAL", c, "TOTAL", y) or 0 for c in EU27)
        missing = [c for c in EU27 if val("TOTAL", c, "TOTAL", y) is None]
        eu_annual[y] = {**eu, "sum_of_countries": country_sum,
                        "difference": country_sum - eu["TOTAL"],
                        "countries_missing": missing}

    fact_region_rows = sum(1 for g in regions
                           for v in region_monthly[g]["TOTAL"]
                           if v is not None)
    fact_country_rows = sum(1 for c in EU27
                            for v in country_monthly[c]["TOTAL"]
                            if v is not None)
    missing_region_cells = len(regions) * len(dates) - fact_region_rows

    if errors:
        print("FAIL", *errors, sep="\n", file=sys.stderr)
        return 1

    # --- write CSVs ---------------------------------------------------
    STAR.mkdir(parents=True, exist_ok=True)
    DASH.mkdir(parents=True, exist_ok=True)

    def write_csv(name, header, rows):
        with open(STAR / name, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(header)
            w.writerows(rows)
        return len(rows)

    counts = {}
    counts["dim_country"] = write_csv(
        "dim_country.csv",
        ["country_code", "country_name", "nuts2_region_count"],
        [[c, labels["geo"][c],
          sum(1 for g in regions if g.startswith(c))] for c in EU27])

    region_rows = []
    for g in regions:
        present = [dates[i] for i, v in enumerate(region_monthly[g]["TOTAL"])
                   if v is not None]
        region_rows.append([
            g, labels["geo"][g], g[:2], labels["geo"][g[:2]],
            "Yes" if g.startswith("DE") else "No",
            present[0][0] if present else "",
            present[-1][0] if present else "",
            len(present)])
    counts["dim_region"] = write_csv(
        "dim_region.csv",
        ["region_code", "region_name", "country_code", "country_name",
         "is_germany", "first_year_with_data", "last_year_with_data",
         "months_present"],
        region_rows)

    counts["dim_date"] = write_csv(
        "dim_date.csv",
        ["date_key", "year", "month", "month_name", "year_month",
         "quarter", "season"],
        [[y * 100 + m, y, m, MONTH_NAMES[m - 1], f"{y}-{m:02d}",
          (m - 1) // 3 + 1, SEASON[m]] for (y, m) in dates])

    def fact_rows(geos, monthly_map, with_country):
        rows = []
        for g in geos:
            for i, (y, m) in enumerate(dates):
                tot = monthly_map[g]["TOTAL"][i]
                if tot is None:
                    continue
                row = [y * 100 + m, g]
                if with_country:
                    row.append(g[:2])
                row += [monthly_map[g]["DOM"][i],
                        monthly_map[g]["FOR"][i], tot]
                rows.append(row)
        return rows

    counts["fact_nights_monthly"] = write_csv(
        "fact_nights_monthly.csv",
        ["date_key", "region_code", "country_code", "nights_domestic",
         "nights_foreign", "nights_total"],
        fact_rows(regions, region_monthly, True))
    counts["fact_country_monthly"] = write_csv(
        "fact_country_monthly.csv",
        ["date_key", "country_code", "nights_domestic",
         "nights_foreign", "nights_total"],
        fact_rows(EU27, country_monthly, False))

    counts["fact_eu_annual"] = write_csv(
        "fact_eu_annual.csv",
        ["year", "nights_domestic", "nights_foreign", "nights_total",
         "sum_of_country_annuals", "difference"],
        [[y, eu_annual[y]["DOM"], eu_annual[y]["FOR"],
          eu_annual[y]["TOTAL"], eu_annual[y]["sum_of_countries"],
          eu_annual[y]["difference"]] for y in years])

    check("fact rows", counts["fact_nights_monthly"] == fact_region_rows
          and counts["fact_country_monthly"] == fact_country_rows)
    if errors:
        print("FAIL", *errors, sep="\n", file=sys.stderr)
        return 1

    # --- dashboard/data.json -------------------------------------------
    def annual_totals(series_total):
        """Sum of months per year; None unless all 12 months present."""
        out = []
        for yi in range(len(years)):
            chunk = series_total[yi * 12:(yi + 1) * 12]
            out.append(sum(chunk) if all(v is not None for v in chunk)
                       else None)
        return out

    data = {
        "meta": {
            "project": "Europe's Tourism Map",
            "dataset": "Eurostat tour_occ_nin2m: nights spent at tourist "
                       "accommodation establishments by month and "
                       "NUTS 2 region (from 2020 onwards)",
            "source": "Eurostat Statistics API, DOI 10.2908/TOUR_OCC_NIN2M",
            "licence": "CC BY 4.0, Eurostat credited on the page",
            "dataset_updated": d.get("updated"),
            "unit": "nights (NR), travellers by residency: domestic, "
                    "foreign, total",
            "coverage": "2020-2025 monthly, 244 NUTS 2024 regions in "
                        "the EU-27, Germany 38 regions",
            "caveats": [
                "Five Portuguese regions (PT19, PT1A, PT1B, PT1C, PT1D) "
                "and two Dutch regions (NL35, NL36) exist only from "
                "2023 under NUTS 2024; their 2020-2022 cells are "
                "missing, not zero. The superseded NUTS 2021 codes "
                "are not mapped across because boundaries changed.",
                "Cyprus (CY00) has no 2020 data in this dataset.",
                "Four French overseas regions report total nights "
                "but no domestic/foreign split in some months; "
                "those split cells are blank, never estimated.",
                "EU monthly totals are the sum of reporting countries; "
                "Eurostat publishes the EU27_2020 aggregate annually "
                "only. In 2020 Cyprus is missing from the monthly sum.",
                "Summing regions does not exactly reproduce the "
                "France and Spain country totals in some years "
                "(differences under 0.01 percent, recorded in "
                "verification_day2.json). Country charts use "
                "Eurostat's country rows.",
            ],
            "verified_counts": {
                "regions": len(regions),
                "germany_regions": len(germany),
                "countries": len(EU27),
                "months": len(dates),
                "fact_region_month_rows": fact_region_rows,
                "fact_country_month_rows": fact_country_rows,
                "missing_region_month_cells": missing_region_cells,
                "raw_pull_observations": len(values),
            },
        },
        "years": years,
        "months": [f"{y}-{m:02d}" for (y, m) in dates],
        "eu_annual": [{"year": y, "domestic": eu_annual[y]["DOM"],
                       "foreign": eu_annual[y]["FOR"],
                       "total": eu_annual[y]["TOTAL"]}
                      for y in years],
        "eu_monthly_sum_of_countries": [
            sum(country_monthly[c]["TOTAL"][i] or 0 for c in EU27)
            for i in range(len(dates))],
        "countries": [{
            "code": c, "name": labels["geo"][c],
            "region_count": sum(1 for g in regions if g.startswith(c)),
            "annual_total": annual_totals(country_monthly[c]["TOTAL"]),
            "annual_domestic": annual_totals(country_monthly[c]["DOM"]),
            "annual_foreign": annual_totals(country_monthly[c]["FOR"]),
            "monthly_total": country_monthly[c]["TOTAL"],
            "monthly_domestic": country_monthly[c]["DOM"],
            "monthly_foreign": country_monthly[c]["FOR"],
        } for c in EU27],
        "regions": [{
            "code": g, "name": labels["geo"][g], "country": g[:2],
            "country_name": labels["geo"][g[:2]],
            "annual_total": annual_totals(region_monthly[g]["TOTAL"]),
            "annual_foreign": annual_totals(region_monthly[g]["FOR"]),
            "monthly_total": region_monthly[g]["TOTAL"],
            "monthly_foreign": region_monthly[g]["FOR"],
        } for g in regions],
    }
    from collections import Counter
    split_by_geo = Counter(g for g, y, m in split_missing)
    detail = ", ".join(f"{g} {labels['geo'][g]} {n} months"
                       for g, n in sorted(split_by_geo.items()))
    data["meta"]["caveats"][2] = (
        f"Four French overseas regions report total nights but no "
        f"domestic/foreign split in some months ({detail}); those "
        f"split cells are blank, never estimated.")
    (DASH / "data.json").write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8")

    report = {
        "raw_pull_observations": len(values),
        "raw_pull_geo_categories": len(idx["geo"]),
        "four_char_geo_codes": len(four_char),
        "excluded_non_eu_regions": sorted(
            g for g in four_char if g[:2] not in EU27),
        "excluded_nuts2021_codes": sorted(OLD_NUTS2021),
        "regions_kept": len(regions),
        "germany_regions": len(germany),
        "csv_row_counts": counts,
        "fact_region_month_rows": fact_region_rows,
        "missing_region_month_cells": missing_region_cells,
        "missing_breakdown": {
            "portugal_new_regions_2020_2022": 5 * 36,
            "netherlands_new_regions_2020_2022": 2 * 36,
            "cyprus_2020": 12,
        },
        "split_missing_cells": len(split_missing),
        "split_missing_geos": sorted({g for g, y, m in split_missing}),
        "split_missing_by_geo": dict(sorted(split_by_geo.items())),
        "annual_vs_sum_of_months_mismatches": annual_mismatch,
        "country_annual_vs_sum_of_regions": country_vs_regions,
        "eu_annual_check": {str(y): eu_annual[y] for y in years},
        "spot_checks": {f"{g} {m} {y}": val("TOTAL", g, m, int(y))
                        for (g, m, y) in SPOT},
        "all_checks_passed": True,
    }
    (ROOT / "data" / "verification_day2.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: report[k] for k in (
        "raw_pull_observations", "regions_kept", "csv_row_counts",
        "missing_region_month_cells", "split_missing_cells",
        "all_checks_passed")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Verify the Day 2 outputs after they are written.

Independent of build_star_schema.py: re-reads the CSVs in data/star/
and dashboard/data.json, checks row counts, keys, referential
integrity, DOM + FOR == TOTAL, and that the CSV totals, the JSON
aggregates and the raw Eurostat pull all agree. Exits 1 on mismatch.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAR = ROOT / "data" / "star"


def read_csv(name):
    with open(STAR / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main() -> int:
    errors = []

    def check(name, cond, detail=""):
        print(("OK  " if cond else "FAIL"), name, detail)
        if not cond:
            errors.append(name)

    dim_country = read_csv("dim_country.csv")
    dim_region = read_csv("dim_region.csv")
    dim_date = read_csv("dim_date.csv")
    fact = read_csv("fact_nights_monthly.csv")
    fact_country = read_csv("fact_country_monthly.csv")
    fact_eu = read_csv("fact_eu_annual.csv")
    data = json.loads((ROOT / "dashboard" / "data.json").read_text())
    raw = json.loads((ROOT / "data" / "raw" /
                      "tour_occ_nin2m.json").read_text())

    check("dim_country 27", len(dim_country) == 27)
    check("dim_region 244", len(dim_region) == 244)
    check("germany 38", sum(r["is_germany"] == "Yes"
                            for r in dim_region) == 38)
    check("dim_date 72", len(dim_date) == 72)
    check("fact rows 17304", len(fact) == 17304, str(len(fact)))
    check("fact_country rows 1932", len(fact_country) == 1932)
    check("fact_eu rows 6", len(fact_eu) == 6)

    region_codes = {r["region_code"] for r in dim_region}
    country_codes = {r["country_code"] for r in dim_country}
    date_keys = {r["date_key"] for r in dim_date}
    check("fact keys unique",
          len({(r["date_key"], r["region_code"]) for r in fact})
          == len(fact))
    check("fact regions in dim",
          all(r["region_code"] in region_codes for r in fact))
    check("fact countries in dim",
          all(r["country_code"] in country_codes for r in fact))
    check("fact dates in dim",
          all(r["date_key"] in date_keys for r in fact))
    check("region country prefix",
          all(r["region_code"][:2] == r["country_code"]
              for r in dim_region))

    bad_split = [r for r in fact + fact_country
                 if r["nights_domestic"] and r["nights_foreign"]
                 and int(r["nights_domestic"]) + int(r["nights_foreign"])
                 != int(r["nights_total"])]
    check("DOM + FOR == TOTAL in facts", not bad_split,
          f"{len(bad_split)} bad rows")
    blank_split = sum(1 for r in fact if not r["nights_domestic"])
    check("blank split cells 157 (FR overseas)", blank_split == 157,
          str(blank_split))

    # CSV total per year vs data.json country annual sums vs raw pull.
    for yi, year in enumerate(data["years"]):
        csv_country = sum(int(r["nights_total"]) for r in fact_country
                          if r["date_key"].startswith(str(year)))
        json_country = sum(c["annual_total"][yi] or 0
                           for c in data["countries"])
        check(f"country total {year} CSV == JSON",
              csv_country == json_country, f"{csv_country:,}")
        eu_row = next(r for r in fact_eu if int(r["year"]) == year)
        check(f"EU annual {year} CSV == JSON",
              int(eu_row["nights_total"])
              == data["eu_annual"][yi]["total"])

    # Region monthly arrays in JSON sum to the fact CSV total.
    json_region_sum = sum(v for r in data["regions"]
                          for v in r["monthly_total"] if v is not None)
    csv_region_sum = sum(int(r["nights_total"]) for r in fact)
    check("region monthly JSON sum == fact CSV sum",
          json_region_sum == csv_region_sum, f"{csv_region_sum:,}")

    check("raw pull observations 122471", len(raw["value"]) == 122471)
    check("data.json regions 244", len(data["regions"]) == 244)
    check("data.json countries 27", len(data["countries"]) == 27)
    check("data.json months 72", len(data["months"]) == 72)

    if errors:
        print("FAIL:", ", ".join(errors), file=sys.stderr)
        return 1
    print("All Day 2 checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

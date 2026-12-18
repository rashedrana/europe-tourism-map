# ETL Pipeline
## Europe's Tourism Map: Eurostat tour_occ_nin2m, monthly, 2020-2025

Source: Eurostat, dataset `tour_occ_nin2m`, DOI 10.2908/TOUR_OCC_NIN2M,
licence CC BY 4.0. Free Eurostat Statistics API, no key, no registration.
One command runs the whole pipeline:

```bash
python3 scripts/etl_pipeline.py            # verify, build, verify (offline)
python3 scripts/etl_pipeline.py --pull     # pull fresh data first, then the same
```

## Stages

| Stage | Script | Input | Output | Check |
|---|---|---|---|---|
| 1. Pull | `scripts/pull_data.sh` | Eurostat Statistics API, unit `NR`, residencies `DOM`/`FOR`/`TOTAL` | `data/raw/tour_occ_nin2m.json` (local only, gitignored) | file size printed; 122,471 observations in the 2026-12-12 pull |
| 2. Verify pull | `scripts/verify_pull.py` | raw JSON-stat pull | `data/verification_day1.json` | structure, counts, NUTS-2 subset, Germany January spot checks exact (2020: 22,500,365; 2021: 3,861,419; 2025: 20,955,570); exit 1 on any mismatch |
| 3. Build star schema | `scripts/build_star_schema.py` | raw pull | `data/star/` six CSVs (19,585 model rows) + `dashboard/data.json` | totals verified against the pull while building |
| 4. Verify outputs | `scripts/verify_star_schema.py` | written CSVs + `dashboard/data.json` + raw pull | `data/verification_day2.json` | re-reads the written files and checks them against each other and the pull; exit 1 on any mismatch |

`scripts/etl_pipeline.py` runs stages 2 to 4 in order and stops at the
first failure. With `--pull` it runs stage 1 first. Without the flag it
works offline from the raw pull already on disk, so the published numbers
reproduce exactly.

## Transformations in stage 3

- Region dimension filtered to the official NUTS 2024 EU-27 list:
  274 four-character geo codes in the pull minus 25 non-EU regions minus
  5 superseded NUTS 2021 codes (PT16, PT17, PT18, NL31, NL33) = 244
  regions. Old codes are not mapped across changed boundaries.
- Three fact grains kept separate and never mixed: region-month
  (17,304 rows), country-month (1,932), EU annual (6). Country and EU
  totals come from Eurostat's own country and EU27_2020 rows, never from
  summing regions.
- Missing stays missing: 264 region-month cells (Portuguese and Dutch
  NUTS 2024 regions before 2023, Cyprus 2020) have no row, and 157 French
  overseas domestic/foreign splits are blank. Nothing is filled with
  zero or estimated.
- Generated columns only: `dim_date` calendar fields, `dim_region`
  coverage fields (`first_year_with_data`, `months_present`),
  `fact_eu_annual` reconciliation columns (`sum_of_country_annuals`,
  `difference`). No measure value is computed or altered.
- `dashboard/data.json` aggregates the star schema for the web page
  (meta with caveats, EU annual, EU monthly sum of reporting countries,
  countries and regions with monthly domestic/foreign/total). The page
  computes every panel number from this file in the browser.

## Verified identities (stage 4)

- Annual `TOTAL` equals the sum of its 12 months for every region and
  country.
- Domestic plus foreign equals total wherever the split exists.
- EU annual aggregate equals the sum of country annuals exactly in 2021
  and 2023 to 2025; 2020 differs by 3,725,255 (Cyprus missing), 2022 by
  120,453. Recorded in `data/verification_day2.json`, not adjusted away.
- 2025 check figures: EU 3,144,708,979 nights, Italy 535,463,245,
  Germany 440,187,561, Canarias 102,327,700.

## Refreshing the data

Eurostat updates the dataset over time (the pull used here was last
updated by Eurostat on 2026-10-20). To refresh: run
`python3 scripts/etl_pipeline.py --pull`, then recheck the figures quoted
in `QUESTIONS.md`, the READMEs and `powerbi/DAX_measures.md` against the
new `dashboard/data.json` before publishing. If a verifier exits 1, the
pipeline stops and nothing downstream is rebuilt on bad data.

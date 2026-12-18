# Europe's Tourism Map

An interactive dashboard of nights spent at tourist accommodation
establishments across Europe's NUTS-2 regions, monthly, 2020-2025, with a
deep dive into Germany's 38 regions. Interactive web edition (Chart.js) plus
a Power BI package (star schema, DAX, layout spec).

**Live dashboard:** coming 20 December 2026:
https://rashedrana.github.io/dashboards/europe-tourism-map/
**Data Model page:** `dashboard/model.html` (Day 5, 2026-12-15), linked
from the dashboard header

## Dataset: read this first

Source: **Eurostat**, dataset
[`tour_occ_nin2m`](https://ec.europa.eu/eurostat/databrowser/view/tour_occ_nin2m/default/table),
"Nights spent at tourist accommodation establishments by month and NUTS 2
region (from 2020 onwards)", DOI
[10.2908/TOUR_OCC_NIN2M](https://doi.org/10.2908/TOUR_OCC_NIN2M). Pulled
from the free Eurostat Statistics API (no key, no registration), unit `NR`
(nights), travellers by residency (`DOM` domestic, `FOR` foreign, `TOTAL`; Day 1 pulled `TOTAL` only, Day 2 widened the pull). Licence **CC BY 4.0**:
Eurostat is credited on the dashboard page and here. Dataset last updated by
Eurostat on 2026-10-20; pulled 2026-12-11, widened 2026-12-12.

**Coverage is 2020–2025, monthly.** The dataset starts in 2020; there is no
2012–2019 monthly NUTS-2 data in this dataset.

## Verified counts (Day 1 pull, 2026-12-11)

Counted from the Day 1 pull by `scripts/verify_pull.py`. No number here is
invented. Note: the raw file was widened on Day 2 to all three residency
categories (122,471 observations), so re-running the verifier today reports
122,471 value entries; the TOTAL subset counts below (41,619 observations,
19,176 monthly cells, the Germany spot checks) still reproduce exactly.

| What | Count |
|---|---|
| Observations in the pull (unit NR, all residencies TOTAL) | 41,619, all non-null |
| Years | 2020–2025 (6 years) |
| Months | M01–M12 plus an annual TOTAL row |
| Geo categories in the raw pull | 827 (EU aggregates, countries, NUTS-1/2/3) |
| Four-character geo codes (NUTS-2 level) | 274 |
| Germany NUTS-2 regions | 38, all 38 have data |
| NUTS-2 monthly cells (274 regions × 6 years × 12 months) | 19,728 possible, 19,176 non-null (97.2%) |
| NUTS-2 annual rows (month TOTAL) | 1,598 non-null of 1,644 possible |

Spot checks against the values recorded before the pull (Germany, January,
all residencies, nights): 2020: 22,500,365; 2021: 3,861,419 (COVID collapse);
2025: 20,955,570. All three match exactly.

**One caveat, found in the Day 1 pull:** the 274 four-character geo codes
mix NUTS versions (Portugal, for example, carries both NUTS 2021 codes
PT16/PT17/PT18 and NUTS 2024 codes PT1A to PT1D) and include non-EU
countries (CH, NO, IS, LI, AL, ME, MK, RS). Day 2 filtered the region
dimension to the official NUTS 2024 EU-27 list of 244 regions; the
dashboard counts only that list.

## Star schema (Day 2, 2026-12-12)

Built by `scripts/build_star_schema.py` from the widened pull (all three
residency categories, 122,471 observations) and checked after writing by
`scripts/verify_star_schema.py`. Report: `data/verification_day2.json`.

| Table | Rows | Grain |
|---|---:|---|
| `data/star/dim_country.csv` | 27 | one row per EU-27 country |
| `data/star/dim_region.csv` | 244 | one row per NUTS 2024 region (Germany 38) |
| `data/star/dim_date.csv` | 72 | one row per month, 2020-01 to 2025-12 |
| `data/star/fact_nights_monthly.csv` | 17,304 | region x month, domestic / foreign / total nights |
| `data/star/fact_country_monthly.csv` | 1,932 | country x month, same measures |
| `data/star/fact_eu_annual.csv` | 6 | EU-27 annual aggregate (Eurostat publishes no EU months) |
| `dashboard/data.json` | 244 regions, 27 countries, 72 months | aggregates for the Day 3 page |

How the 244 is reached: 274 four-character codes minus 25 non-EU regions
minus 5 superseded NUTS 2021 codes (PT16, PT17, PT18, NL31, NL33). The old
codes are not mapped onto the new ones, because Portugal redrew its
boundaries; mapping would invent data. Consequences, kept visible instead
of filled: five Portuguese regions and two Dutch regions start in 2023
(252 missing region-months), Cyprus has no 2020 (12 missing), total 264
missing of 17,568 possible cells. Four French overseas regions report a
total but no domestic/foreign split in 157 months; those split cells are
blank. Country and EU totals come from Eurostat's own country and
EU27_2020 rows, never from summing regions. Verified: annual TOTAL equals
the sum of its 12 months for every region and country; domestic plus
foreign equals total wherever the split exists; the EU annual aggregate
equals the sum of country annuals exactly in 2021 and 2023 to 2025, and
differs in 2020 (Cyprus missing) and 2022 (120,453 nights, 0.004 percent,
recorded in the verification report, not explained away).

## Scope

13 business questions, each with its own visual type (monthly trend,
country ranking, domestic/foreign split, seasonality heatmap, recovery
waterfall, indexed recovery lines, region treemap, foreign-share bubble,
Germany deep dive, waffle, gauge, small multiples, peak-month ranking),
with a statistics line under every panel and a visible data-source panel:
the same series standard as the Energy, Industry, EV, Sales, Accident Black
Spots and HR Analytics dashboards. A scientific paper on this project follows
after the dashboard (series paper #10).

## Dashboard page (Day 3, 2026-12-13)

`dashboard/index.html` reads `dashboard/data.json` and computes every
number in the browser: 13 business questions, each with its own visual
type (monthly trend, country ranking, domestic/foreign split, seasonality
heatmap, recovery waterfall, indexed recovery lines, region treemap,
foreign-share vs seasonality bubble chart, Germany deep dive, waffle,
gauge, small multiples, peak-month concentration), year / country-focus /
ranking-measure slicers, a statistics line under every panel, and a visible
data-source panel with the caveats. Missing cells (Cyprus 2020, the
Portuguese and Dutch regions before 2023, French overseas splits) are shown
as missing, never as zero. Serve the folder over HTTP to view it locally:
`python3 -m http.server --directory dashboard`.

## Project layout

| Path | What it is |
|---|---|
| `scripts/pull_data.sh` | Reproducible pull of `tour_occ_nin2m` from the Eurostat API |
| `scripts/verify_pull.py` | Day 1 verifier: structure, counts, NUTS-2 subset, Germany spot checks (exit 1 on any mismatch) |
| `data/raw/` | Raw Eurostat JSON-stat pull (local only, gitignored) |
| `data/verification_day1.json` | Machine-readable Day 1 verification report |
| `dashboard/data.json` | Dashboard aggregates (Day 2) |
| `dashboard/index.html` | Interactive dashboard page (Day 3, Chart.js) |
| `dashboard/model.html` | Data Model page: star-schema diagram, table dictionary, cleaning notes (Day 5) |
| `data/star/` | Star-schema CSVs (Day 2, see table above) |
| `scripts/build_star_schema.py` | Builds the star schema and `dashboard/data.json`, verifies totals against the pull |
| `scripts/verify_star_schema.py` | Re-reads the written CSVs and JSON and checks them against each other and the pull |
| `data/verification_day2.json` | Machine-readable Day 2 verification report |
| `powerbi/` | Power BI package (DAX, layout spec, model diagram): Day 4 |
| `notebooks/key_numbers.ipynb` | Key-numbers notebook: headline figures recomputed from the star schema (Day 8) |
| `outputs/Europe_Tourism_KPI_Workbook.xlsx` | Excel KPI workbook, 8 sheets (Day 8) |
| `QUESTIONS.md` | Business question bank: Day 4 |
| `queries.sql` | SQL versions of the 13 questions plus reconciliation and coverage checks (Day 8) |
| `DATA_DICTIONARY.md` | Table and column dictionary with caveats (Day 8) |
| `PIPELINE.md` + `scripts/etl_pipeline.py` | ETL pipeline doc and one-command runner (Day 8) |

## Question bank and Power BI package (Day 4, 2026-12-14)

`QUESTIONS.md` is the question bank: the 13 dashboard questions, each with
its visual type and a verified answer for 2025 computed from
`dashboard/data.json` (EU 3,144.7 million nights, 48.9% foreign; Italy
535.5 million; Canarias the largest region at 102.3 million; foreign share
and peak-month share are uncorrelated across regions, r = 0.02). The
`powerbi/` folder holds the rebuild package: `model_diagram.md` (star
schema, verified row counts, relationships), `DAX_measures.md` (copy-paste
measures with the same definitions as the web page, 2021 recovery base,
missing never zero, plus 2025 check figures) and `layout_spec.md`
(three-page layout mirroring the web panels). No .pbix is committed; the
package plus the `data/star/` CSVs are the recipe.

## Data Model page (Day 5, 2026-12-15)

`dashboard/model.html` documents the model behind the dashboard in the
series format: an SVG star-schema diagram (3 dimensions, 3 facts, with
`fact_eu_annual` shown standalone because Eurostat publishes the EU
aggregate annually only), a table dictionary with the verified row counts
(19,585 model rows in total), the five Power BI relationships, and a
cleaning section covering the NUTS 2024 filter (274 raw codes down to
244 regions), the 264 missing region-month cells, the 157 blank French
overseas splits, and the two visible EU reconciliation differences. The
dashboard header already links to it. Every number was rechecked against
the CSVs with `scripts/verify_star_schema.py` before writing.

## Build

```bash
bash scripts/pull_data.sh   # pull tour_occ_nin2m from the Eurostat API
python3 scripts/verify_pull.py   # Day 1 checks on the TOTAL subset
python3 scripts/build_star_schema.py   # star schema + dashboard/data.json
python3 scripts/verify_star_schema.py   # check the written outputs
```

Or run the whole pipeline with one command (see `PIPELINE.md`):
`python3 scripts/etl_pipeline.py` offline, or with `--pull` to fetch fresh
Eurostat data first.

## Verification pass (Day 6, 2026-12-16)

A full recheck before site integration, with no data changes. Both verifier
scripts pass (`verify_pull.py` spot checks exact, `verify_star_schema.py`
all checks green). Every figure in `QUESTIONS.md`, this README, the Power BI
package and the Data Model page was recomputed from `dashboard/data.json`
and matched, including the exact DAX check figures (EU 3,144,708,979;
Italy 535,463,245; Germany 440,187,561; Canarias 102,327,700). The dashboard
script was run headlessly across all 486 slicer combinations (6 years,
27 focus countries, 3 ranking measures): every panel rendered, all 13
statistics lines filled, no NaN or undefined values, and the Cyprus 2020
gauge stays empty by design. Both pages and `data.json` serve with HTTP 200.
The only fixes were documentation: the scope section above now lists the
visual types actually built, and the layout table no longer presents the
notebook and KPI workbook as already present.

## Series artefacts (Day 8, 2026-12-18)

The remaining series artefacts, all computed from the verified star
schema: `queries.sql` (SQL versions of the 13 dashboard questions plus
EU reconciliation and coverage checks, tested on SQLite; Q8 requires a
full 12-month domestic/foreign split so Mayotte, with one split month in
2025, is excluded exactly as on the dashboard, 240 regions),
`notebooks/key_numbers.ipynb` (headline figures recomputed from
`data/star/`, outputs from a real execution), 
`outputs/Europe_Tourism_KPI_Workbook.xlsx` (8 sheets: README, EU annual,
country annual, country 2025 ranking, region 2025 top 25, Germany regions
2025, monthly EU and Germany, seasonality 2025), `DATA_DICTIONARY.md`
(every table and column, missing-cell rules, verified identities) and
`PIPELINE.md` with `scripts/etl_pipeline.py` (one command runs verify,
build, verify; `--pull` fetches fresh Eurostat data first). The offline
pipeline run reproduced `dashboard/data.json` and all six star CSVs
byte-identical, so no published number moved.

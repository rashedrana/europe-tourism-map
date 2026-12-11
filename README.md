# Europe's Tourism Map

An interactive dashboard of nights spent at tourist accommodation
establishments across Europe's NUTS-2 regions, monthly, 2020–2025 — with a
deep dive into Germany's 38 regions. Interactive web edition (Chart.js) plus
a Power BI package (star schema, DAX, layout spec).

**Live dashboard:** coming 20 December 2026 —
https://rashedrana.github.io/dashboards/europe-tourism-map/
**Data Model page:** coming 15 December 2026

## Dataset: read this first

Source: **Eurostat**, dataset
[`tour_occ_nin2m`](https://ec.europa.eu/eurostat/databrowser/view/tour_occ_nin2m/default/table)
— "Nights spent at tourist accommodation establishments by month and NUTS 2
region (from 2020 onwards)", DOI
[10.2908/TOUR_OCC_NIN2M](https://doi.org/10.2908/TOUR_OCC_NIN2M). Pulled
from the free Eurostat Statistics API (no key, no registration), unit `NR`
(nights), travellers `TOTAL` (all residencies). Licence **CC BY 4.0** —
Eurostat is credited on the dashboard page and here. Dataset last updated by
Eurostat on 2026-10-20; pulled 2026-12-11.

**Coverage is 2020–2025, monthly.** The dataset starts in 2020; there is no
2012–2019 monthly NUTS-2 data in this dataset.

## Verified counts (Day 1 pull, 2026-12-11)

Counted from `data/raw/tour_occ_nin2m.json` by `scripts/verify_pull.py`.
No number here is invented; re-run the verifier to reproduce every figure.

| What | Count |
|---|---|
| Observations in the pull (unit NR, all residencies TOTAL) | 41,619 — all non-null |
| Years | 2020–2025 (6 years) |
| Months | M01–M12 plus an annual TOTAL row |
| Geo categories in the raw pull | 827 (EU aggregates, countries, NUTS-1/2/3) |
| Four-character geo codes (NUTS-2 level) | 274 |
| Germany NUTS-2 regions | 38 — all 38 have data |
| NUTS-2 monthly cells (274 regions × 6 years × 12 months) | 19,728 possible, 19,176 non-null (97.2%) |
| NUTS-2 annual rows (month TOTAL) | 1,598 non-null of 1,644 possible |

Spot checks against the values recorded before the pull (Germany, January,
all residencies, nights): 2020: 22,500,365; 2021: 3,861,419 (COVID collapse);
2025: 20,955,570. All three match exactly.

**One caveat, found in the Day 1 pull:** the 274 four-character geo codes
mix NUTS versions (Portugal, for example, carries both NUTS 2021 codes
PT16/PT17/PT18 and NUTS 2024 codes PT1A–PT1D) and include non-EU countries
(CH, NO, IS, LI, AL, ME, MK, RS). Day 2 filters the region dimension to the
official NUTS 2024 EU-27 list of 244 regions; the dashboard counts only that
list.

## Planned scope

Business questions, each with its own visual type (seasonal heatmaps,
regional treemap and choropleth-style ranking, COVID recovery slope chart,
top-region funnel, domestic vs foreign split, Germany deep dive, and more),
with a statistics line under every panel and a visible data-source panel —
the same series standard as the Energy, Industry, EV, Sales, Accident Black
Spots and HR Analytics dashboards. A scientific paper on this project follows
after the dashboard (series paper #10).

## Project layout

| Path | What it is |
|---|---|
| `scripts/pull_data.sh` | Reproducible pull of `tour_occ_nin2m` from the Eurostat API |
| `scripts/verify_pull.py` | Day 1 verifier: structure, counts, NUTS-2 subset, Germany spot checks (exit 1 on any mismatch) |
| `data/raw/` | Raw Eurostat JSON-stat pull (local only, gitignored) |
| `data/verification_day1.json` | Machine-readable Day 1 verification report |
| `dashboard/` | Web dashboard (`index.html`, `data.json`) — Day 3 |
| `data/star/` | Star-schema CSVs — Day 2 |
| `powerbi/` | Power BI package (DAX, layout spec, model diagram) — Day 4 |
| `notebooks/` | Key-numbers notebook — with the dashboard |
| `outputs/` | Excel KPI workbook — with the dashboard |
| `QUESTIONS.md` | Business question bank — Day 4 |

## Build

```bash
bash scripts/pull_data.sh   # pull tour_occ_nin2m from the Eurostat API
python3 scripts/verify_pull.py   # verify structure, counts and spot checks
```

The star schema, dashboard page, Power BI package, Data Model page and the
remaining series artefacts (queries.sql, notebook, KPI workbook, data
dictionary, README_DE.md) are built in stages over 11–20 December 2026;
see the stage log in the project notes.

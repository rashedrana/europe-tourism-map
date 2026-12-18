# Data Dictionary
## Europe's Tourism Map: Eurostat tour_occ_nin2m, monthly, 2020-2025

Source: Eurostat, dataset `tour_occ_nin2m`, "Nights spent at tourist
accommodation establishments by month and NUTS 2 region (from 2020
onwards)", DOI 10.2908/TOUR_OCC_NIN2M, licence CC BY 4.0. Pulled from the
free Eurostat Statistics API (no key, no registration), unit `NR` (nights),
travellers by residency (`DOM` domestic, `FOR` foreign, `TOTAL`). Dataset
last updated by Eurostat on 2026-10-20; pulled 2026-12-11, widened to all
three residency categories on 2026-12-12 (122,471 observations).

A night is one guest-night in a tourist accommodation establishment
(NACE I551 to I553: hotels, holiday and short-stay accommodation, camping
grounds). Nights measure volume, not visitors, spending or length of stay.
Domestic means residents of the same country, foreign means residents of
another country.

## Tables

Star schema in `data/star/`, built by `scripts/build_star_schema.py` and
checked by `scripts/verify_star_schema.py`. 19,585 model rows in total.
The three fact grains are never mixed inside one number: country questions
use `fact_country_monthly`, region questions use `fact_nights_monthly`,
EU questions use `fact_eu_annual`.

### dim_country (27 rows, one per EU-27 country)

| Column | Type | Meaning |
|---|---|---|
| `country_code` | text | Eurostat country code, for example `DE`, `IT`, `EL` |
| `country_name` | text | English country name as published by Eurostat |
| `nuts2_region_count` | integer | NUTS 2024 regions of the country in this model (Germany 38, Cyprus 1) |

### dim_region (244 rows, one per NUTS 2024 region)

| Column | Type | Meaning |
|---|---|---|
| `region_code` | text | Four-character NUTS 2024 code, for example `ES70` Canarias, `DE21` Oberbayern |
| `region_name` | text | Region name as published by Eurostat |
| `country_code` | text | Country the region belongs to, joins to `dim_country` |
| `country_name` | text | Country name, denormalised for convenience |
| `is_germany` | text | `Yes` for the 38 German regions, `No` otherwise |
| `first_year_with_data` | integer | First year with monthly data (2020 for 236 regions, 2021 Cyprus, 2023 for seven Portuguese and Dutch regions) |
| `last_year_with_data` | integer | Last year with monthly data (2025 for all 244) |
| `months_present` | integer | Monthly rows present of 72 possible (72, 60 or 36) |

How the 244 is reached: the raw pull carries 274 four-character geo codes.
25 belong to non-EU countries (CH, NO, IS, LI, AL, ME, MK, RS) and 5 are
superseded NUTS 2021 codes (PT16, PT17, PT18, NL31, NL33). The old codes
are not mapped onto the new NUTS 2024 codes, because Portugal redrew its
boundaries; mapping would invent data.

### dim_date (72 rows, one per month, 2020-01 to 2025-12)

| Column | Type | Meaning |
|---|---|---|
| `date_key` | integer | `YYYYMM`, for example `202508`, joins to both monthly facts |
| `year` | integer | Calendar year, 2020 to 2025 |
| `month` | integer | Calendar month, 1 to 12 |
| `month_name` | text | English month name |
| `year_month` | text | `YYYY-MM` label for axes and sorting |
| `quarter` | integer | Calendar quarter, 1 to 4 |
| `season` | text | Meteorological season of the month (Winter, Spring, Summer, Autumn) |

### fact_nights_monthly (17,304 rows, region x month)

| Column | Type | Meaning |
|---|---|---|
| `date_key` | integer | Month, joins to `dim_date` |
| `region_code` | text | NUTS 2024 region, joins to `dim_region` |
| `country_code` | text | Country of the region, joins to `dim_country` |
| `nights_domestic` | integer or blank | Nights by residents of the same country; blank where Eurostat reports no split |
| `nights_foreign` | integer or blank | Nights by residents of another country; blank where no split is reported |
| `nights_total` | integer | Total nights, always present on a row |

17,304 of 17,568 possible region-months (244 x 72). The 264 missing cells
are kept missing, never zero: five Portuguese regions (PT19, PT1A, PT1B,
PT1C, PT1D) and two Dutch regions (NL35, NL36) start in 2023 under
NUTS 2024 (252 cells), and Cyprus (CY00) has no 2020 (12 cells). Four
French overseas regions report a total but no domestic/foreign split in
157 months (FRY1 Guadeloupe 26, FRY2 Martinique 25, FRY3 Guyane 52,
FRY5 Mayotte 54); those split cells are blank, never estimated.

### fact_country_monthly (1,932 rows, country x month)

| Column | Type | Meaning |
|---|---|---|
| `date_key` | integer | Month, joins to `dim_date` |
| `country_code` | text | Country, joins to `dim_country` |
| `nights_domestic` | integer | Nights by domestic residents, Eurostat country row |
| `nights_foreign` | integer | Nights by foreign residents, Eurostat country row |
| `nights_total` | integer | Total nights, Eurostat country row |

27 countries x 72 months = 1,944 possible; 1,932 present because Cyprus
has no 2020. Country totals are Eurostat's own country rows, never a sum
of regions: summing regions differs from the France and Spain country
totals by under 0.01 percent in some years (recorded in
`data/verification_day2.json`).

### fact_eu_annual (6 rows, EU-27 annual aggregate)

| Column | Type | Meaning |
|---|---|---|
| `year` | integer | Calendar year, 2020 to 2025 |
| `nights_domestic` | integer | EU27_2020 domestic nights, Eurostat aggregate row |
| `nights_foreign` | integer | EU27_2020 foreign nights, Eurostat aggregate row |
| `nights_total` | integer | EU27_2020 total nights, Eurostat aggregate row |
| `sum_of_country_annuals` | integer | Sum of the 27 country annual totals, for reconciliation |
| `difference` | integer | `sum_of_country_annuals` minus `nights_total` |

Eurostat publishes the EU aggregate annually only, so there is no EU
monthly fact; the dashboard EU monthly line is the sum of reporting
countries and says so (in 2020 Cyprus is missing from that sum). The EU
annual aggregate equals the sum of country annuals exactly in 2021 and
2023 to 2025, differs in 2020 by 3,725,255 nights (Cyprus missing) and in
2022 by 120,453 nights (0.004 percent). Both differences stay visible in
the table, never adjusted away. This fact stands alone in the model with
no relationships, so it cannot be double-counted against the monthly
facts.

## Verified identities

Checked by `scripts/verify_star_schema.py` against the raw pull:

- Annual `TOTAL` equals the sum of its 12 months for every region and
  country.
- Domestic plus foreign equals total wherever the split exists.
- Germany January spot checks match exactly: 2020: 22,500,365;
  2021: 3,861,419 (COVID collapse); 2025: 20,955,570.
- 2025 check figures: EU 3,144,708,979 nights (48.9% foreign), Italy
  535,463,245, Germany 440,187,561 (18.9% foreign), Canarias 102,327,700.

## Reading the data honestly

- 2020 and 2021 are COVID years. Growth from those bases describes
  recovery, not normal tourism growth. The recovery base year is 2021,
  the first year in which all 27 countries report.
- Missing is missing: never read a missing cell or a blank split as zero.
- Nights are volume, not visitors, spending or length of stay.

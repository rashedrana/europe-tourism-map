# Data Model: Europe's Tourism Map

Star schema built by `scripts/build_star_schema.py` from the Eurostat
`tour_occ_nin2m` pull and checked by `scripts/verify_star_schema.py`
(report: `data/verification_day2.json`). Source: Eurostat, DOI
10.2908/TOUR_OCC_NIN2M, licence CC BY 4.0.

## Diagram

```mermaid
erDiagram
    dim_country ||--o{ fact_country_monthly : "country_code"
    dim_date    ||--o{ fact_country_monthly : "date_key"
    dim_region  ||--o{ fact_nights_monthly  : "region_code"
    dim_country ||--o{ dim_region           : "country_code"
    dim_date    ||--o{ fact_nights_monthly  : "date_key"
    fact_eu_annual {
        int year
        int nights_domestic
        int nights_foreign
        int nights_total
    }
    dim_country {
        string country_code PK
        string country_name
        int nuts2_region_count
    }
    dim_region {
        string region_code PK
        string region_name
        string country_code FK
        string country_name
        string is_germany
        int first_year_with_data
        int last_year_with_data
        int months_present
    }
    dim_date {
        int date_key PK
        int year
        int month
        string month_name
        string year_month
        int quarter
        string season
    }
    fact_country_monthly {
        int date_key FK
        string country_code FK
        int nights_domestic
        int nights_foreign
        int nights_total
    }
    fact_nights_monthly {
        int date_key FK
        string region_code FK
        string country_code
        int nights_domestic
        int nights_foreign
        int nights_total
    }
```

`fact_eu_annual` stands alone on purpose: Eurostat publishes the EU27_2020
aggregate annually only, so it has no month grain to join to `dim_date`.
Drive it with its own year slicer.

## Tables (verified row counts)

| Table | Rows | Grain | Key columns |
|---|---:|---|---|
| `dim_country` | 27 | one row per EU-27 country | `country_code` |
| `dim_region` | 244 | one row per NUTS 2024 region (Germany 38) | `region_code`, `country_code` |
| `dim_date` | 72 | one row per month, 2020-01 to 2025-12 | `date_key` (YYYYMM) |
| `fact_nights_monthly` | 17,304 | region x month | `date_key`, `region_code` |
| `fact_country_monthly` | 1,932 | country x month | `date_key`, `country_code` |
| `fact_eu_annual` | 6 | EU-27 x year | `year` |

## Relationships to create in Power BI

| From | To | Cardinality | Direction |
|---|---|---|---|
| `fact_nights_monthly[region_code]` | `dim_region[region_code]` | many to one | single |
| `fact_nights_monthly[date_key]` | `dim_date[date_key]` | many to one | single |
| `fact_country_monthly[country_code]` | `dim_country[country_code]` | many to one | single |
| `fact_country_monthly[date_key]` | `dim_date[date_key]` | many to one | single |
| `dim_region[country_code]` | `dim_country[country_code]` | many to one | single |

Keep `fact_nights_monthly[country_code]` as a plain column for convenience
filters; do not add a second active relationship from it to `dim_country`,
or Power BI will complain about ambiguous paths through `dim_region`.

## Grain and honesty rules

- Country and EU totals come from Eurostat's own country and EU27_2020
  rows. Summing regions gives a slightly different number for France and
  Spain (under 0.01%, recorded in `data/verification_day2.json`), so the
  two grains are never mixed inside one measure.
- 264 of 17,568 possible region-month cells are missing, not zero: five
  Portuguese regions and two Dutch regions start in 2023 under NUTS 2024
  (252 cells), Cyprus has no 2020 (12 cells). The superseded NUTS 2021
  codes (PT16, PT17, PT18, NL31, NL33) are excluded, not mapped, because
  the boundaries changed.
- Four French overseas regions (FRY1, FRY2, FRY3, FRY5) report total nights
  but no domestic/foreign split in 157 months. Those split cells are blank
  in the CSVs and stay blank in Power BI.
- Verified identities: annual total equals the sum of its 12 months for
  every region and country; domestic plus foreign equals total wherever
  the split exists; the EU annual aggregate equals the sum of country
  annuals exactly in 2021 and 2023 to 2025, and differs in 2020 (Cyprus
  missing) and 2022 (120,453 nights).
- `dim_region[first_year_with_data]`, `last_year_with_data` and
  `months_present` exist so slicers and tooltips can show coverage instead
  of hiding it. Use them in the Q7 and Q8 tooltips.

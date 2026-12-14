# DAX Measures: Europe's Tourism Map

Copy-paste measures for the Power BI rebuild of the web dashboard. Load the
six CSVs from `data/star/` and build the relationships in
`model_diagram.md` first. Table names below assume the CSV file names
without the extension: `dim_country`, `dim_region`, `dim_date`,
`fact_nights_monthly`, `fact_country_monthly`, `fact_eu_annual`.

Rules these measures follow, matching the web dashboard exactly:

- Country totals come from `fact_country_monthly`, region totals from
  `fact_nights_monthly`, EU annual totals from `fact_eu_annual`. Never sum
  regions to make a country total.
- Missing is blank, never zero. Every share uses `DIVIDE`, so a missing
  split (French overseas regions, Cyprus 2020) shows blank, not 0%.
- The recovery base year is 2021, the first year all 27 countries report.
- The EU monthly line is the sum of reporting countries. Eurostat publishes
  the EU aggregate annually only, so there is no EU monthly measure from
  `fact_eu_annual`.

## Base measures (country grain)

```dax
Nights Total =
SUM ( fact_country_monthly[nights_total] )

Nights Domestic =
SUM ( fact_country_monthly[nights_domestic] )

Nights Foreign =
SUM ( fact_country_monthly[nights_foreign] )

Foreign Share % =
DIVIDE ( [Nights Foreign], [Nights Total] )

Domestic Share % =
DIVIDE ( [Nights Domestic], [Nights Total] )
```

Format the two shares as percentages with one decimal. `Foreign Share %`
answers Q3, Q10 (at EU grain, see below) and Q11.

## Base measures (region grain)

```dax
Region Nights Total =
SUM ( fact_nights_monthly[nights_total] )

Region Nights Domestic =
SUM ( fact_nights_monthly[nights_domestic] )

Region Nights Foreign =
SUM ( fact_nights_monthly[nights_foreign] )

Region Foreign Share % =
DIVIDE ( [Region Nights Foreign], [Region Nights Total] )
```

Use these for Q7 (treemap), Q8 (bubble x-axis) and Q9 (Germany deep dive,
filter `dim_region[is_germany] = "Yes"`).

## EU measures

```dax
EU Nights Total (annual) =
SUM ( fact_eu_annual[nights_total] )

EU Nights Foreign (annual) =
SUM ( fact_eu_annual[nights_foreign] )

EU Foreign Share % =
DIVIDE ( [EU Nights Foreign (annual)], [EU Nights Total (annual)] )

EU Nights Monthly (sum of countries) =
SUM ( fact_country_monthly[nights_total] )
```

`EU Nights Monthly (sum of countries)` is deliberately the same sum as
`Nights Total` with no country filter: it is the Q1 EU line. Label it
"sum of reporting countries" on the visual, and note that 2020 excludes
Cyprus. `EU Foreign Share %` is the Q10 waffle value (48.9% in 2025) and
the Q11 gauge marker. `fact_eu_annual` has no month, so keep it
disconnected from `dim_date` month slicers and drive it with a year slicer
on `fact_eu_annual[year]`, or relate it to a separate year table. Do not
relate it to `dim_date[date_key]`; the grains do not match.

## Shares of EU and ranking

```dax
Share of EU % =
DIVIDE (
    [Nights Total],
    CALCULATE ( [Nights Total], REMOVEFILTERS ( dim_country ) )
)

Country Rank =
RANKX (
    ALLSELECTED ( dim_country[country_name] ),
    [Nights Total],
    ,
    DESC,
    Dense
)

Region Share of Region Sum % =
DIVIDE (
    [Region Nights Total],
    CALCULATE ( [Region Nights Total], REMOVEFILTERS ( dim_region ) )
)
```

`Share of EU %` is the Q2 statistic line (Italy 17.0% in 2025). Because the
denominator sums country rows, the 2020 shares are shares of the 26
reporting countries; the Q2 note on the web page says the same.

## Seasonality

```dax
Peak Month Nights =
MAXX (
    VALUES ( dim_date[month] ),
    CALCULATE ( [Nights Total] )
)

Peak Month Share % =
DIVIDE ( [Peak Month Nights], [Nights Total] )

Region Peak Month Nights =
MAXX (
    VALUES ( dim_date[month] ),
    CALCULATE ( [Region Nights Total] )
)

Region Peak Month Share % =
DIVIDE ( [Region Peak Month Nights], [Region Nights Total] )

Month Share of Year % =
DIVIDE (
    [Nights Total],
    CALCULATE ( [Nights Total], REMOVEFILTERS ( dim_date[month] ) )
)
```

`Peak Month Share %` answers Q13 (Croatia 28.2% in August 2025, Malta
11.3%). `Region Peak Month Share %` is the Q8 bubble y-axis; pair it with
`Region Foreign Share %` on x and `Region Nights Total` as bubble size.
Regions with no split return blank on x and drop out of the scatter, which
is the intended behaviour (240 of 244 regions plot in 2025).
`Month Share of Year %` fills the Q4 heatmap (countries by month).

## Recovery since 2021

```dax
Nights 2021 Base =
CALCULATE (
    [Nights Total],
    REMOVEFILTERS ( dim_date ),
    dim_date[year] = 2021
)

Recovery Index 2021 = 100 =
DIVIDE ( [Nights Total], [Nights 2021 Base] ) * 100

Recovery Gain Since 2021 =
[Nights Total] - [Nights 2021 Base]

Region Nights 2021 Base =
CALCULATE (
    [Region Nights Total],
    REMOVEFILTERS ( dim_date ),
    dim_date[year] = 2021
)

Region Recovery Index 2021 = 100 =
DIVIDE ( [Region Nights Total], [Region Nights 2021 Base] ) * 100
```

`Recovery Index 2021 = 100` is Q6 (Greece 211.6 in 2025, Austria 201.6,
France 145.4). `Recovery Gain Since 2021` per country is the Q5 waterfall
step (Spain +253.3 million, Italy +246.3 million to 2025). Portuguese and
Dutch regions have no 2021 base, so their region index is blank until a
2023-based variant is defined; do not substitute zero.

## Year on year

```dax
Nights Previous Year =
CALCULATE (
    [Nights Total],
    REMOVEFILTERS ( dim_date ),
    dim_date[year] = SELECTEDVALUE ( dim_date[year] ) - 1
)

Nights YoY % =
DIVIDE ( [Nights Total] - [Nights Previous Year], [Nights Previous Year] )
```

These drive the KPI cards. For 2020 the previous year does not exist in the
dataset, so the card shows blank; that is correct, not an error.

## KPI card helpers

```dax
Countries Reporting =
DISTINCTCOUNT ( fact_country_monthly[country_code] )

Regions Reporting =
DISTINCTCOUNT ( fact_nights_monthly[region_code] )

Largest Region Nights =
MAXX (
    VALUES ( dim_region[region_name] ),
    CALCULATE ( [Region Nights Total] )
)
```

`Countries Reporting` makes the Cyprus 2020 caveat visible on the page
itself: 26 in 2020, 27 from 2021 on.

## Question to measure map

| Question | Visual | Measures |
|---|---|---|
| Q1 monthly rhythm | Dual-axis line | `EU Nights Monthly (sum of countries)`, `Nights Total` (focus country) |
| Q2 country ranking | Horizontal bar | `Nights Total` / `Nights Domestic` / `Nights Foreign`, `Share of EU %`, `Country Rank` |
| Q3 domestic vs foreign | 100% stacked bar | `Domestic Share %`, `Foreign Share %` |
| Q4 seasonality heatmap | Matrix with conditional formatting | `Month Share of Year %` |
| Q5 recovery drivers | Waterfall | `Recovery Gain Since 2021` by country |
| Q6 indexed recovery | Line | `Recovery Index 2021 = 100` |
| Q7 region treemap | Treemap | `Region Nights Total`, `Region Share of Region Sum %` |
| Q8 foreign vs seasonal | Scatter (bubble) | `Region Foreign Share %`, `Region Peak Month Share %`, `Region Nights Total` |
| Q9 Germany deep dive | Stacked horizontal bar | `Region Nights Domestic`, `Region Nights Foreign`, filter `is_germany = "Yes"` |
| Q10 EU waffle | Waffle (custom visual) or 100% bar | `EU Foreign Share %` |
| Q11 focus gauge | Gauge | `Foreign Share %` (focus), `EU Foreign Share %` (target) |
| Q12 small multiples | Small multiples line | `Nights Total` by month, one panel per top-6 country |
| Q13 peak concentration | Horizontal bar | `Peak Month Share %` |

## Checks after pasting

Set the year slicer to 2025 and confirm, before formatting anything:
EU annual total 3,144,708,979; Italy 535,463,245; Germany 440,187,561 with
foreign share 18.9%; Canarias 102,327,700; EU foreign share 48.9%; Greece
recovery index 211.6. If any figure differs, a relationship or a filter is
wrong; fix that first. Source credit for the report footer: Eurostat,
`tour_occ_nin2m`, DOI 10.2908/TOUR_OCC_NIN2M, CC BY 4.0.

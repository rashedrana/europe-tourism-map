# Layout Spec: Europe's Tourism Map (Power BI)

Rebuild spec that mirrors the web dashboard (`dashboard/index.html`) panel
for panel, so the .pbix and the web page tell the same story with the same
definitions. Measures are defined in `DAX_measures.md`, questions and
verified answers in `../QUESTIONS.md`, relationships in
`model_diagram.md`.

## Page setup

- Canvas 16:9 (1280 x 720), three pages: **Overview** (Q1 to Q6),
  **Regions** (Q7 to Q9), **Shares and Season** (Q10 to Q13). The web page
  is one scrolling page; Power BI splits it so no visual is squeezed.
- Slicers on every page, synced: Year (`dim_date[year]`, single select,
  default 2025), Country focus (`dim_country[country_name]`, single
  select, default Germany), Ranking measure (field parameter over
  `Nights Total`, `Nights Domestic`, `Nights Foreign`, default total).
  The focus country is a highlight, not a filter: ranking visuals keep all
  countries visible and colour the focus bar differently. Implement with a
  disconnected focus table plus a conditional-format measure, or with
  bookmarks per focus country if field parameters are unavailable.
- KPI cards across the top of Overview: EU nights (`EU Nights Total
  (annual)`), EU foreign share, focus country nights and rank, largest
  region, peak month nights, countries reporting. The last card is a
  honesty feature: it shows 26 for 2020 because Cyprus has no 2020 data.
- Footer on every page: "Source: Eurostat tour_occ_nin2m, DOI
  10.2908/TOUR_OCC_NIN2M, CC BY 4.0. Missing cells are blank, never zero."
- Every visual carries a one-line statistics subtitle with the headline
  number for the current slicer choice, matching the web page statlines.

## Page 1: Overview

| Panel | Visual | Fields | Notes |
|---|---|---|---|
| Q1 monthly rhythm | Line chart, secondary axis | X `dim_date[year_month]` (all 72 months, ignore year slicer), Y `EU Nights Monthly (sum of countries)`, secondary Y `Nights Total` for focus country | Label the EU line "sum of reporting countries"; annotate Apr 2020 trough 9.78 m and Aug 2025 peak 511.9 m |
| Q2 country ranking | Horizontal bar | Y `country_name`, X ranking measure, sorted descending | Focus country bar in accent colour; data label = value, tooltip = `Share of EU %` and `Country Rank` |
| Q3 domestic vs foreign | 100% stacked horizontal bar | Y top 12 countries, X `Domestic Share %` and `Foreign Share %` | Sort by foreign share descending so Malta/Cyprus/Croatia sit at the top |
| Q4 seasonality heatmap | Matrix, conditional formatting | Rows top 12 countries, columns `dim_date[month_name]`, values `Month Share of Year %` | Colour scale light to dark blue; month names sorted by month number, not alphabetically |
| Q5 recovery drivers | Waterfall | Category `country_name` (top contributors plus Other), Y `Recovery Gain Since 2021` | Start total = 2021 EU nights, end total = selected year; if 2020 or 2021 is selected, show 2021 to 2025 like the web page |
| Q6 indexed recovery | Line chart | X `dim_date[year]`, Y `Recovery Index 2021 = 100`, legend top 8 countries | Reference line at 100 labelled "2021 level" |

## Page 2: Regions

| Panel | Visual | Fields | Notes |
|---|---|---|---|
| Q7 region treemap | Treemap | Group `dim_region[region_name]`, values `Region Nights Total`, top 14 | Tooltip: country, nights, `Region Share of Region Sum %`, `first_year_with_data` |
| Q8 foreign vs seasonal | Scatter chart | X `Region Foreign Share %`, Y `Region Peak Month Share %`, size `Region Nights Total`, legend focus-country regions vs rest | Blank foreign share drops the four French overseas regions; subtitle states how many of 244 regions plot (240 in 2025) and the correlation r = 0.02 |
| Q9 Germany deep dive | Stacked horizontal bar | Y top 15 regions with `is_germany = "Yes"`, X `Region Nights Domestic` + `Region Nights Foreign` | Sort by total descending; tooltip shows foreign share (Berlin 41.4%, Mecklenburg-Vorpommern 3.2% in 2025) |

## Page 3: Shares and Season

| Panel | Visual | Fields | Notes |
|---|---|---|---|
| Q10 EU waffle | Waffle custom visual, fallback 100% stacked bar | `EU Foreign Share %` | 49 of 100 squares foreign in 2025; label both shares |
| Q11 focus gauge | Gauge | Value `Foreign Share %` (focus country), target `EU Foreign Share %`, max 100% | Cyprus with year 2020 shows blank; add the text "No 2020 data for Cyprus" as a conditional subtitle, never a zero needle |
| Q12 small multiples | Line chart with small multiples | X month, Y `Nights Total`, small multiples = top 6 countries | Same month axis on every panel; annual total in each panel title |
| Q13 peak concentration | Horizontal bar | Y `country_name`, X `Peak Month Share %`, sorted descending | Croatia 28.2% at the top, Malta 11.3% at the bottom (2025) |

## Formatting

- Nights in millions with one decimal on axes (535.5 m), full integers in
  tooltips and KPI cards. Shares as percentages with one decimal.
- One accent colour for the focus country, one neutral blue family for
  everything else, matching the web page. No rainbow palettes; the heatmap
  is a single-hue scale.
- Country and region names exactly as in the dimension tables (Eurostat
  names, including diacritics). Do not translate region names.
- Sort orders are part of the spec: rankings descending by the measure,
  months January to December, years ascending. Check the month sort after
  loading; Power BI sorts `month_name` alphabetically by default, so sort
  it by `dim_date[month]`.

## Build order

1. Load the six CSVs from `data/star/`, set types (nights and keys as whole
   numbers, shares later as percentages), create the five relationships in
   `model_diagram.md`.
2. Paste the measures from `DAX_measures.md` into a measures table.
3. Run the checks at the end of `DAX_measures.md` for 2025 before placing
   any visual.
4. Build the three pages panel by panel from the tables above, sync the
   slicers, add the footer and statline subtitles.
5. Test the honesty cases: year 2020 with Cyprus focus (gauge blank,
   countries reporting 26), year 2022 region treemap (no Portuguese or
   Dutch NUTS 2024 regions), Q8 region count 240 in 2025.

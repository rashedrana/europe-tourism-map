-- Europe's Tourism Map: SQL question bank
-- Source: Eurostat tour_occ_nin2m, nights spent at tourist accommodation
-- establishments by month and NUTS 2 region, DOI 10.2908/TOUR_OCC_NIN2M,
-- licence CC BY 4.0. Tables are the star schema in data/star/ (dim_country
-- 27 rows, dim_region 244, dim_date 72, fact_nights_monthly 17,304,
-- fact_country_monthly 1,932, fact_eu_annual 6).
-- Dialect: standard SQL, tested on SQLite; runs on PostgreSQL with the
-- same table and column names. Missing cells are missing rows or NULL
-- splits, never zero: Cyprus has no 2020, five Portuguese and two Dutch
-- regions start in 2023, four French overseas regions have NULL
-- domestic/foreign splits in 157 months. The recovery base year is 2021,
-- the first year all 27 countries report. Country and EU totals use
-- Eurostat's own country and EU rows, never a sum of regions.

-- Q1. EU monthly rhythm 2020-2025 (sum of reporting countries; Eurostat
-- publishes the EU aggregate annually only, Cyprus missing in 2020).
SELECT d.year_month,
       SUM(f.nights_total) AS eu_nights_sum_of_countries,
       COUNT(*) AS reporting_countries
FROM fact_country_monthly f
JOIN dim_date d ON d.date_key = f.date_key
GROUP BY d.year_month
ORDER BY d.year_month;

-- Q2. Country ranking 2025 with EU share.
SELECT c.country_name,
       SUM(f.nights_total) AS nights_2025,
       ROUND(100.0 * SUM(f.nights_total) /
             (SELECT nights_total FROM fact_eu_annual WHERE year = 2025), 1)
             AS pct_of_eu
FROM fact_country_monthly f
JOIN dim_country c ON c.country_code = f.country_code
JOIN dim_date d ON d.date_key = f.date_key
WHERE d.year = 2025
GROUP BY c.country_name
ORDER BY nights_2025 DESC;

-- Q3. Domestic vs foreign split by country, 2025.
SELECT c.country_name,
       SUM(f.nights_domestic) AS domestic_2025,
       SUM(f.nights_foreign) AS foreign_2025,
       ROUND(100.0 * SUM(f.nights_foreign) / SUM(f.nights_total), 1)
             AS foreign_pct
FROM fact_country_monthly f
JOIN dim_country c ON c.country_code = f.country_code
JOIN dim_date d ON d.date_key = f.date_key
WHERE d.year = 2025
GROUP BY c.country_name
ORDER BY foreign_pct DESC;

-- Q4. Seasonality: month share of the year, top 12 countries, 2025.
WITH annual AS (
  SELECT f.country_code, SUM(f.nights_total) AS year_total
  FROM fact_country_monthly f
  JOIN dim_date d ON d.date_key = f.date_key
  WHERE d.year = 2025
  GROUP BY f.country_code
  ORDER BY year_total DESC
  LIMIT 12
)
SELECT c.country_name, d.month, d.month_name,
       ROUND(100.0 * f.nights_total / a.year_total, 1) AS pct_of_year
FROM fact_country_monthly f
JOIN annual a ON a.country_code = f.country_code
JOIN dim_country c ON c.country_code = f.country_code
JOIN dim_date d ON d.date_key = f.date_key
WHERE d.year = 2025
ORDER BY a.year_total DESC, d.month;

-- Q5. Recovery contributions 2021 to 2025 by country (waterfall inputs).
SELECT c.country_name,
       SUM(CASE WHEN d.year = 2021 THEN f.nights_total END) AS nights_2021,
       SUM(CASE WHEN d.year = 2025 THEN f.nights_total END) AS nights_2025,
       SUM(CASE WHEN d.year = 2025 THEN f.nights_total END)
         - SUM(CASE WHEN d.year = 2021 THEN f.nights_total END)
             AS gain_2021_to_2025
FROM fact_country_monthly f
JOIN dim_country c ON c.country_code = f.country_code
JOIN dim_date d ON d.date_key = f.date_key
WHERE d.year IN (2021, 2025)
GROUP BY c.country_name
ORDER BY gain_2021_to_2025 DESC;

-- Q6. Indexed recovery, annual nights with 2021 = 100, top 8 of 2025.
WITH top8 AS (
  SELECT f.country_code
  FROM fact_country_monthly f
  JOIN dim_date d ON d.date_key = f.date_key
  WHERE d.year = 2025
  GROUP BY f.country_code
  ORDER BY SUM(f.nights_total) DESC
  LIMIT 8
),
annual AS (
  SELECT f.country_code, d.year, SUM(f.nights_total) AS nights
  FROM fact_country_monthly f
  JOIN dim_date d ON d.date_key = f.date_key
  JOIN top8 t ON t.country_code = f.country_code
  GROUP BY f.country_code, d.year
)
SELECT c.country_name, a.year,
       ROUND(100.0 * a.nights / b.nights, 1) AS index_2021_100
FROM annual a
JOIN annual b ON b.country_code = a.country_code AND b.year = 2021
JOIN dim_country c ON c.country_code = a.country_code
ORDER BY c.country_name, a.year;

-- Q7. Largest regions 2025 (treemap inputs, top 14).
SELECT r.region_code, r.region_name, r.country_name,
       SUM(f.nights_total) AS nights_2025
FROM fact_nights_monthly f
JOIN dim_region r ON r.region_code = f.region_code
JOIN dim_date d ON d.date_key = f.date_key
WHERE d.year = 2025
GROUP BY r.region_code, r.region_name, r.country_name
ORDER BY nights_2025 DESC
LIMIT 14;

-- Q8. Region foreign share vs peak-month share, 2025 (bubble inputs).
-- Regions with a NULL split (French overseas) drop out of the foreign
-- share; they are excluded, not plotted at zero.
WITH region_year AS (
  SELECT f.region_code,
         SUM(f.nights_total) AS year_total,
         SUM(f.nights_foreign) AS year_foreign,
         MAX(f.nights_total) AS peak_month_nights,
         COUNT(*) AS months_present,
         COUNT(f.nights_foreign) AS split_months_present
  FROM fact_nights_monthly f
  JOIN dim_date d ON d.date_key = f.date_key
  WHERE d.year = 2025
  GROUP BY f.region_code
)
SELECT r.region_code, r.region_name, r.country_name,
       y.year_total,
       ROUND(100.0 * y.year_foreign / y.year_total, 1) AS foreign_pct,
       ROUND(100.0 * y.peak_month_nights / y.year_total, 1)
             AS peak_month_pct
FROM region_year y
JOIN dim_region r ON r.region_code = y.region_code
WHERE y.months_present = 12 AND y.split_months_present = 12
ORDER BY y.year_total DESC;

-- Q9. Germany deep dive: top 15 of the 38 regions, 2025, stacked split.
SELECT r.region_code, r.region_name,
       SUM(f.nights_domestic) AS domestic_2025,
       SUM(f.nights_foreign) AS foreign_2025,
       SUM(f.nights_total) AS total_2025,
       ROUND(100.0 * SUM(f.nights_foreign) / SUM(f.nights_total), 1)
             AS foreign_pct
FROM fact_nights_monthly f
JOIN dim_region r ON r.region_code = f.region_code
JOIN dim_date d ON d.date_key = f.date_key
WHERE d.year = 2025 AND r.is_germany = 'Yes'
GROUP BY r.region_code, r.region_name
ORDER BY total_2025 DESC
LIMIT 15;

-- Q10. EU foreign share per year (waffle inputs).
SELECT year, nights_domestic, nights_foreign, nights_total,
       ROUND(100.0 * nights_foreign / nights_total, 1) AS foreign_pct
FROM fact_eu_annual
ORDER BY year;

-- Q11. Focus country foreign share against the EU average, 2025.
-- Change 'DE' to any country_code; Cyprus 2020 returns no row by design.
SELECT c.country_name,
       ROUND(100.0 * SUM(f.nights_foreign) / SUM(f.nights_total), 1)
             AS country_foreign_pct,
       (SELECT ROUND(100.0 * nights_foreign / nights_total, 1)
        FROM fact_eu_annual WHERE year = 2025) AS eu_foreign_pct
FROM fact_country_monthly f
JOIN dim_country c ON c.country_code = f.country_code
JOIN dim_date d ON d.date_key = f.date_key
WHERE d.year = 2025 AND f.country_code = 'DE'
GROUP BY c.country_name;

-- Q12. Monthly profile of the six biggest destinations, 2025
-- (small multiples inputs).
WITH top6 AS (
  SELECT f.country_code
  FROM fact_country_monthly f
  JOIN dim_date d ON d.date_key = f.date_key
  WHERE d.year = 2025
  GROUP BY f.country_code
  ORDER BY SUM(f.nights_total) DESC
  LIMIT 6
)
SELECT c.country_name, d.month, f.nights_total
FROM fact_country_monthly f
JOIN top6 t ON t.country_code = f.country_code
JOIN dim_country c ON c.country_code = f.country_code
JOIN dim_date d ON d.date_key = f.date_key
WHERE d.year = 2025
ORDER BY c.country_name, d.month;

-- Q13. Peak-month concentration by country, 2025.
WITH monthly AS (
  SELECT f.country_code, d.month, f.nights_total,
         SUM(f.nights_total) OVER (PARTITION BY f.country_code)
             AS year_total
  FROM fact_country_monthly f
  JOIN dim_date d ON d.date_key = f.date_key
  WHERE d.year = 2025
)
SELECT c.country_name, m.month AS peak_month,
       ROUND(100.0 * m.nights_total / m.year_total, 1) AS peak_month_pct
FROM monthly m
JOIN dim_country c ON c.country_code = m.country_code
WHERE m.nights_total = (SELECT MAX(m2.nights_total) FROM monthly m2
                        WHERE m2.country_code = m.country_code)
ORDER BY peak_month_pct DESC;

-- Reconciliation: EU annual aggregate against the sum of country annuals.
-- Exact in 2021 and 2023 to 2025; 2020 differs by Cyprus missing and
-- 2022 by 120,453 nights. Kept visible, never adjusted away.
SELECT year, nights_total AS eu_aggregate, sum_of_country_annuals,
       difference
FROM fact_eu_annual
ORDER BY year;

-- Coverage check: missing region-months by region (264 of 17,568 cells).
SELECT r.region_code, r.region_name, r.country_name,
       r.first_year_with_data, r.months_present,
       72 - r.months_present AS missing_months
FROM dim_region r
WHERE r.months_present < 72
ORDER BY missing_months DESC, r.region_code;

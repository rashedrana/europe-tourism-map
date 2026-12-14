# Business Questions and Chart Problem-Solving
## Europe's Tourism Map: 13 questions, 13 visual types

Dataset: Eurostat `tour_occ_nin2m`, nights spent at tourist accommodation
establishments by month and NUTS 2 region, DOI 10.2908/TOUR_OCC_NIN2M,
licence CC BY 4.0. Star schema in `data/star/`: 244 NUTS 2024 regions in
27 countries (Germany 38), 72 months (2020-01 to 2025-12), 17,304
region-month rows, 1,932 country-month rows, 6 EU annual rows. Every answer
below is computed from `dashboard/data.json`, which
`scripts/verify_star_schema.py` checks against the raw Eurostat pull.
Answers are stated for 2025, the dashboard default year; the year, country
focus and ranking measure slicers recompute every panel for other choices.

**Definitions used throughout.** A night is one guest-night in a tourist
accommodation establishment. Domestic means residents of the same country,
foreign means residents of another country. Country and EU totals use
Eurostat's own country and EU27_2020 rows, never a sum of regions. The EU
monthly line is the sum of reporting countries, because Eurostat publishes
the EU aggregate annually only; in 2020 Cyprus is missing from that sum.
Missing cells are missing, never zero: Cyprus has no 2020, five Portuguese
regions (PT19, PT1A, PT1B, PT1C, PT1D) and two Dutch regions (NL35, NL36)
start in 2023 under NUTS 2024, and four French overseas regions report a
total but no domestic/foreign split in 157 months. The recovery base year
is 2021, the first year in which all 27 countries report.

---

**Q1. How did the monthly rhythm of European tourism collapse and recover, 2020-2025?**
Visual: **Dual-axis line chart** (EU monthly nights, sum of reporting
countries, against the focus country on the second axis).
Answer: The trough is **April 2020 at 9.78 million nights** for the whole
reporting EU, against a peak of **511.9 million in August 2025**, a ratio
of about 52 to 1. The summer peak returns every year from 2022 on, and the
2025 EU annual total is **3,144.7 million nights**.

**Q2. Which countries host the most tourist nights in the selected year?**
Visual: **Horizontal bar ranking** (all 27 countries, measure slicer:
total, domestic or foreign).
Answer (2025, total): **Italy 535.5 million (17.0% of the EU), Spain 512.9
million (16.3%), France 471.7 million (15.0%)**. The top three hold 48.3%
of all EU nights. **Germany is fourth with 440.2 million (14.0%)**, then a
large gap to Greece at 156.3 million.

**Q3. How much of each top destination is domestic, and how much is foreign?**
Visual: **100% stacked bar** (domestic vs foreign share, top countries).
Answer (2025): The extremes are **Malta 94.3% foreign, Cyprus 92.8%,
Croatia 90.3%** at one end and **Romania 17.9% foreign, Germany 18.9%,
Poland 19.3%** at the other. France (32.0% foreign) is domestic-led despite
its size, while Spain (64.1%) and Italy (56.3%) lean foreign.

**Q4. When does each top country fill up? Month share of the selected year**
Visual: **Heatmap** (top 12 countries by month, cell = share of that
country's year).
Answer (2025): August is the peak month for every one of the six biggest
destinations, but the concentration differs: **Greece puts 21.7% of its
year into August and only 1.1% into January**, France 19.3% against 3.9%
in November, while Germany is the flattest of the six at 12.4% in August
and 4.8% in January.

**Q5. Which countries drove the EU recovery since 2021?**
Visual: **Waterfall chart** (2021 EU total, country contributions, selected
year EU total).
Answer: The EU grew from **1,833.2 million nights in 2021 to 3,144.7
million in 2025, a gain of 1,311.5 million**. The largest contributors are
Spain (+253.3 million), Italy (+246.3 million), Germany (+174.1 million)
and France (+147.3 million). Together those four supply about 63% of the
whole EU gain.

**Q6. How fast did the big destinations grow back? Annual nights, 2021 = 100**
Visual: **Indexed line chart** (top 8 countries, 2021 set to 100).
Answer: By 2025 **Greece stands at 211.6 and Austria at 201.6**, so both
have more than doubled their 2021 nights. Spain is at 197.6 and Italy at
185.2. France (145.4) and the Netherlands (144.9) recovered slowest among
the top eight, because their 2021 base was already less depressed.

**Q7. Which regions carry European tourism in the selected year?**
Visual: **Treemap** (top 14 regions, area = nights).
Answer (2025): **Canarias (ES70) is the largest region in Europe at 102.3
million nights**, ahead of Ile de France (90.4 million), Cataluna (89.8
million) and Jadranska Hrvatska (89.4 million). The top 14 regions together
hold 31.2% of all region-summed nights. Oberbayern (43.5 million) is the
only German region in the top 14, at rank 15 it just misses the panel and
appears in Q9 instead.

**Q8. Are foreign-led regions also the most seasonal? One bubble per region**
Visual: **Bubble scatter** (x = foreign share, y = peak-month share, bubble
= annual nights, one point per region).
Answer (2025): No. Across the **240 regions** with a domestic/foreign split
and a full year, the Pearson correlation between foreign share and
peak-month share is **r = 0.02**, effectively zero. Kriti is the most
foreign-led region at 94.6% foreign nights, while Sud-Est in Romania is
the most seasonal, with 34.9% of its year in one month. The four French
overseas regions without a split are excluded, not plotted at zero.

**Q9. Germany deep dive: which of the 38 regions lead?**
Visual: **Stacked horizontal bar** (top 15 German regions, domestic and
foreign stacked).
Answer (2025): **Oberbayern leads with 43.5 million nights**, then
Schleswig-Holstein (34.8 million), Mecklenburg-Vorpommern (30.0 million)
and Berlin (29.2 million). The top 15 hold 68.0% of Germany's 440.2
million nights. The coastal regions are almost purely domestic
(Mecklenburg-Vorpommern 3.2% foreign, Schleswig-Holstein 5.7%), while
Berlin is 41.4% foreign, the most international of the leaders.

**Q10. Out of every 100 EU tourist nights, how many are foreign?**
Visual: **Waffle chart** (100 squares, foreign vs domestic).
Answer (2025): **49 of every 100 EU nights are foreign** (1,538.7 million
of 3,144.7 million, 48.9%). The split is close to even at EU level, which
hides the wide country spread in Q3.

**Q11. How foreign-led is the focus country, against the EU average?**
Visual: **Gauge** (focus country foreign share, EU share as the marker).
Answer (2025, default focus Germany): **Germany is 18.9% foreign against
an EU average of 48.9%**, so German tourism is domestic-led to a degree
only Romania exceeds. With Cyprus selected for 2020 the gauge is empty by
design, because Cyprus has no 2020 data; it never shows a fake zero.

**Q12. What does the season look like in the six biggest destinations?**
Visual: **Small multiples** (one monthly profile per top-6 country, same
shape language, own scale).
Answer (2025): All six peak in August. Greece and France have the sharpest
summer spike, Germany and the Netherlands the broadest season, and Italy
and Spain sit between. The shapes, not the sizes, are the comparison here;
each card is labelled with its annual total so scale is not lost.

**Q13. Which countries are most concentrated in a single peak month?**
Visual: **Horizontal bar ranking** (peak-month share of the year, all
countries).
Answer (2025): **Croatia is the most concentrated, with 28.2% of its year
in August**, then Bulgaria (22.3%) and Greece (21.7%). Malta is the least
concentrated at 11.3% in its peak month, followed by Germany (12.4%) and
Austria (13.3%), the two flattest large destinations.

---

## How to read these answers honestly

- 2020 and 2021 are COVID years. Growth rates from those bases describe
  recovery, not normal tourism growth, and the dashboard says so on the
  recovery panels.
- Region sums and country rows differ by under 0.01% for France and Spain
  in some years (recorded in `data/verification_day2.json`). Country
  questions use country rows, region questions use region rows, and the two
  are never mixed inside one number.
- Nights measure volume, not visitors, spending or length of stay. A region
  can rank high on nights with fewer, longer-staying guests.
- The Power BI package in `powerbi/` reproduces these 13 questions with the
  same definitions; `powerbi/DAX_measures.md` is the measure-by-measure map.

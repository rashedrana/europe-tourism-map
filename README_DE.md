# Europe's Tourism Map (Deutsch)

Ein interaktives Dashboard zu Übernachtungen in Beherbergungsbetrieben in
den NUTS-2-Regionen Europas, monatlich, 2020–2025 — mit einem Schwerpunkt auf
Deutschlands 38 Regionen. Interaktive Webversion (Chart.js) plus ein
Power-BI-Paket (Star-Schema, DAX, Layout-Spezifikation).

**Live-Dashboard:** ab 20. Dezember 2026 —
https://rashedrana.github.io/dashboards/europe-tourism-map/

## Datensatz

Quelle: **Eurostat**, Datensatz
[`tour_occ_nin2m`](https://ec.europa.eu/eurostat/databrowser/view/tour_occ_nin2m/default/table)
— „Nights spent at tourist accommodation establishments by month and NUTS 2
region (from 2020 onwards)", DOI
[10.2908/TOUR_OCC_NIN2M](https://doi.org/10.2908/TOUR_OCC_NIN2M). Bezogen
über die kostenlose Eurostat Statistics API (ohne Schlüssel, ohne
Registrierung), Einheit `NR` (Nächte), Reisende `TOTAL` (alle Herkünfte).
Lizenz **CC BY 4.0** — Eurostat wird auf der Dashboard-Seite und hier genannt.
Datensatz zuletzt von Eurostat aktualisiert am 2026-10-20; abgerufen am
2026-12-11.

**Abdeckung: 2020–2025, monatlich.** Der Datensatz beginnt 2020; monatliche
NUTS-2-Daten für 2012–2019 gibt es in diesem Datensatz nicht.

## Geprüfte Zahlen (Abruf Tag 1, 2026-12-11)

Gezählt aus `data/raw/tour_occ_nin2m.json` mit `scripts/verify_pull.py`.
Keine Zahl ist erfunden; der Prüfer reproduziert jede Zahl.

| Was | Anzahl |
|---|---|
| Beobachtungen im Abruf (Einheit NR, alle Herkünfte TOTAL) | 41.619 — alle vorhanden |
| Jahre | 2020–2025 (6 Jahre) |
| Monate | M01–M12 plus eine Jahreszeile TOTAL |
| Geo-Kategorien im Rohabruf | 827 (EU-Aggregate, Länder, NUTS-1/2/3) |
| Vierstellige Geo-Codes (NUTS-2-Ebene) | 274 |
| NUTS-2-Regionen in Deutschland | 38 — alle 38 mit Daten |
| Monatliche NUTS-2-Zellen (274 Regionen × 6 Jahre × 12 Monate) | 19.728 möglich, 19.176 vorhanden (97,2 %) |
| Jährliche NUTS-2-Zeilen (Monat TOTAL) | 1.598 von 1.644 möglich vorhanden |

Stichproben (Deutschland, Januar, alle Herkünfte, Nächte): 2020: 22.500.365;
2021: 3.861.419 (COVID-Einbruch); 2025: 20.955.570. Alle drei stimmen exakt.

**Ein Hinweis aus dem Abruf an Tag 1:** Die 274 vierstelligen Geo-Codes
mischen NUTS-Versionen (Portugal führt z. B. sowohl NUTS-2021-Codes
PT16/PT17/PT18 als auch NUTS-2024-Codes PT1A–PT1D) und enthalten Nicht-EU-
Länder (CH, NO, IS, LI, AL, ME, MK, RS). An Tag 2 wird die Regionsdimension
auf die offizielle NUTS-2024-Liste der EU-27 mit 244 Regionen gefiltert;
das Dashboard zählt nur diese Liste.

## Geplanter Umfang

Geschäftsfragen, jede mit eigenem Visualisierungstyp (saisonale Heatmaps,
regionales Treemap und Ranking, COVID-Erholungskurve, Top-Regionen-Funnel,
Aufteilung Inland/Ausland, Deutschland-Vertiefung u. v. m.), mit einer
Statistikzeile unter jedem Panel und einem sichtbaren Datenquellen-Panel —
derselbe Serienstandard wie die Dashboards Energy, Industry, EV, Sales,
Accident Black Spots und HR Analytics. Eine wissenschaftliche Arbeit zu
diesem Projekt folgt nach dem Dashboard (Serienpaper Nr. 10).

## Projektstruktur

| Pfad | Was es ist |
|---|---|
| `scripts/pull_data.sh` | Reproduzierbarer Abruf von `tour_occ_nin2m` über die Eurostat-API |
| `scripts/verify_pull.py` | Prüfer für Tag 1: Struktur, Zahlen, NUTS-2-Teilmenge, Deutschland-Stichproben (Exit 1 bei jeder Abweichung) |
| `data/raw/` | Roher Eurostat-JSON-stat-Abruf (nur lokal, gitignored) |
| `data/verification_day1.json` | Maschinenlesbarer Prüfbericht für Tag 1 |
| `dashboard/` | Web-Dashboard (`index.html`, `data.json`) — Tag 3 |
| `data/star/` | Star-Schema-CSVs — Tag 2 |
| `powerbi/` | Power-BI-Paket (DAX, Layout-Spezifikation, Modelldiagramm) — Tag 4 |
| `notebooks/` | Kennzahlen-Notebook — mit dem Dashboard |
| `outputs/` | Excel-KPI-Arbeitsmappe — mit dem Dashboard |
| `QUESTIONS.md` | Fragenkatalog — Tag 4 |

## Build

```bash
bash scripts/pull_data.sh   # tour_occ_nin2m von der Eurostat-API abrufen
python3 scripts/verify_pull.py   # Struktur, Zahlen und Stichproben prüfen
```

Star-Schema, Dashboard-Seite, Power-BI-Paket, Datenmodell-Seite und die
übrigen Serien-Artefakte (queries.sql, Notebook, KPI-Arbeitsmappe,
Datenwörterbuch) entstehen stufenweise vom 11. bis 20. Dezember 2026.

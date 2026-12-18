# Europe's Tourism Map (Deutsch)

Ein interaktives Dashboard zu Übernachtungen in Beherbergungsbetrieben in
den NUTS-2-Regionen Europas, monatlich, 2020-2025, mit einem Schwerpunkt auf
Deutschlands 38 Regionen. Interaktive Webversion (Chart.js) plus ein
Power-BI-Paket (Star-Schema, DAX, Layout-Spezifikation).

**Live-Dashboard:** ab 20. Dezember 2026:
https://rashedrana.github.io/dashboards/europe-tourism-map/
**Datenmodell-Seite:** `dashboard/model.html` (Tag 5, 15.12.2026), aus dem
Dashboard-Kopf verlinkt

## Datensatz

Quelle: **Eurostat**, Datensatz
[`tour_occ_nin2m`](https://ec.europa.eu/eurostat/databrowser/view/tour_occ_nin2m/default/table),
„Nights spent at tourist accommodation establishments by month and NUTS 2
region (from 2020 onwards)", DOI
[10.2908/TOUR_OCC_NIN2M](https://doi.org/10.2908/TOUR_OCC_NIN2M). Bezogen
über die kostenlose Eurostat Statistics API (ohne Schlüssel, ohne
Registrierung), Einheit `NR` (Nächte), Reisende nach Herkunft (`DOM` Inland, `FOR` Ausland, `TOTAL`; Tag 1 nur `TOTAL`, Tag 2 erweitert).
Lizenz **CC BY 4.0**: Eurostat wird auf der Dashboard-Seite und hier genannt.
Datensatz zuletzt von Eurostat aktualisiert am 2026-10-20; abgerufen am
2026-12-11, erweitert am 2026-12-12.

**Abdeckung: 2020–2025, monatlich.** Der Datensatz beginnt 2020; monatliche
NUTS-2-Daten für 2012–2019 gibt es in diesem Datensatz nicht.

## Geprüfte Zahlen (Abruf Tag 1, 2026-12-11)

Gezählt aus dem Abruf von Tag 1 mit `scripts/verify_pull.py`. Keine Zahl ist
erfunden. Hinweis: Die Rohdatei wurde an Tag 2 auf alle drei
Herkunftskategorien erweitert (122.471 Beobachtungen); der Prüfer meldet
heute also 122.471 Werte. Die TOTAL-Zahlen unten (41.619 Beobachtungen,
19.176 monatliche Zellen, die Deutschland-Stichproben) reproduzieren sich
weiterhin exakt.

| Was | Anzahl |
|---|---|
| Beobachtungen im Abruf (Einheit NR, alle Herkünfte TOTAL) | 41.619, alle vorhanden |
| Jahre | 2020–2025 (6 Jahre) |
| Monate | M01–M12 plus eine Jahreszeile TOTAL |
| Geo-Kategorien im Rohabruf | 827 (EU-Aggregate, Länder, NUTS-1/2/3) |
| Vierstellige Geo-Codes (NUTS-2-Ebene) | 274 |
| NUTS-2-Regionen in Deutschland | 38, alle 38 mit Daten |
| Monatliche NUTS-2-Zellen (274 Regionen × 6 Jahre × 12 Monate) | 19.728 möglich, 19.176 vorhanden (97,2 %) |
| Jährliche NUTS-2-Zeilen (Monat TOTAL) | 1.598 von 1.644 möglich vorhanden |

Stichproben (Deutschland, Januar, alle Herkünfte, Nächte): 2020: 22.500.365;
2021: 3.861.419 (COVID-Einbruch); 2025: 20.955.570. Alle drei stimmen exakt.

**Ein Hinweis aus dem Abruf an Tag 1:** Die 274 vierstelligen Geo-Codes
mischen NUTS-Versionen (Portugal führt z. B. sowohl NUTS-2021-Codes
PT16/PT17/PT18 als auch NUTS-2024-Codes PT1A bis PT1D) und enthalten
Nicht-EU-Länder (CH, NO, IS, LI, AL, ME, MK, RS). An Tag 2 wurde die
Regionsdimension auf die offizielle NUTS-2024-Liste der EU-27 mit 244
Regionen gefiltert; das Dashboard zählt nur diese Liste.

## Star-Schema (Tag 2, 2026-12-12)

Gebaut mit `scripts/build_star_schema.py` aus dem erweiterten Abruf (alle
drei Herkunftskategorien, 122.471 Beobachtungen), danach geprüft mit
`scripts/verify_star_schema.py`. Bericht: `data/verification_day2.json`.

| Tabelle | Zeilen | Ebene |
|---|---:|---|
| `data/star/dim_country.csv` | 27 | ein Land der EU-27 pro Zeile |
| `data/star/dim_region.csv` | 244 | eine NUTS-2024-Region pro Zeile (Deutschland 38) |
| `data/star/dim_date.csv` | 72 | ein Monat pro Zeile, 2020-01 bis 2025-12 |
| `data/star/fact_nights_monthly.csv` | 17.304 | Region x Monat, Nächte Inland / Ausland / gesamt |
| `data/star/fact_country_monthly.csv` | 1.932 | Land x Monat, gleiche Maße |
| `data/star/fact_eu_annual.csv` | 6 | EU-27-Jahresaggregat (Eurostat veröffentlicht keine EU-Monate) |
| `dashboard/data.json` | 244 Regionen, 27 Länder, 72 Monate | Aggregate für die Seite an Tag 3 |

So entstehen die 244: 274 vierstellige Codes minus 25 Nicht-EU-Regionen
minus 5 abgelöste NUTS-2021-Codes (PT16, PT17, PT18, NL31, NL33). Die alten
Codes werden nicht auf die neuen abgebildet, weil Portugal seine Grenzen
neu gezogen hat; eine Abbildung würde Daten erfinden. Folgen, sichtbar
statt aufgefüllt: fünf portugiesische und zwei niederländische Regionen
beginnen erst 2023 (252 fehlende Region-Monate), Zypern hat kein 2020
(12 fehlende), zusammen 264 von 17.568 möglichen Zellen. Vier französische
Überseeregionen melden eine Gesamtzahl, aber in 157 Monaten keine
Aufteilung Inland/Ausland; diese Zellen bleiben leer. Länder- und
EU-Gesamtwerte stammen aus Eurostats eigenen Länder- und EU27_2020-Zeilen,
nie aus der Summe der Regionen. Geprüft: Die Jahreszeile TOTAL entspricht
für jede Region und jedes Land der Summe ihrer 12 Monate; Inland plus
Ausland entspricht der Gesamtzahl, wo die Aufteilung existiert; das
EU-Jahresaggregat entspricht 2021 und 2023 bis 2025 exakt der Summe der
Länderjahre und weicht 2020 (Zypern fehlt) und 2022 (120.453 Nächte,
0,004 Prozent, im Prüfbericht festgehalten) ab.

## Umfang

13 Geschäftsfragen, jede mit eigenem Visualisierungstyp (Monatstrend,
Länderranking, Aufteilung Inland/Ausland, Saisonalitäts-Heatmap,
Erholungs-Wasserfall, indexierte Erholungslinien, Regionen-Treemap,
Auslandsanteil-Bubble, Deutschland-Vertiefung, Waffle, Gauge, Small
Multiples, Peak-Monats-Ranking), mit einer Statistikzeile unter jedem Panel
und einem sichtbaren Datenquellen-Panel: derselbe Serienstandard wie die
Dashboards Energy, Industry, EV, Sales, Accident Black Spots und HR
Analytics. Eine wissenschaftliche Arbeit zu diesem Projekt folgt nach dem
Dashboard (Serienpaper Nr. 10).

## Projektstruktur

| Pfad | Was es ist |
|---|---|
| `scripts/pull_data.sh` | Reproduzierbarer Abruf von `tour_occ_nin2m` über die Eurostat-API |
| `scripts/verify_pull.py` | Prüfer für Tag 1: Struktur, Zahlen, NUTS-2-Teilmenge, Deutschland-Stichproben (Exit 1 bei jeder Abweichung) |
| `data/raw/` | Roher Eurostat-JSON-stat-Abruf (nur lokal, gitignored) |
| `data/verification_day1.json` | Maschinenlesbarer Prüfbericht für Tag 1 |
| `dashboard/data.json` | Dashboard-Aggregate (Tag 2) |
| `dashboard/index.html` | Interaktive Dashboard-Seite (Tag 3, Chart.js) |
| `dashboard/model.html` | Datenmodell-Seite: Star-Schema-Diagramm, Tabellenverzeichnis, Bereinigungsnotizen (Tag 5) |
| `data/star/` | Star-Schema-CSVs (Tag 2, siehe Tabelle oben) |
| `scripts/build_star_schema.py` | Baut Star-Schema und `dashboard/data.json`, prüft Summen gegen den Abruf |
| `scripts/verify_star_schema.py` | Liest die geschriebenen CSVs und JSON erneut und prüft sie gegeneinander und gegen den Abruf |
| `data/verification_day2.json` | Maschinenlesbarer Prüfbericht für Tag 2 |
| `powerbi/` | Power-BI-Paket (DAX, Layout-Spezifikation, Modelldiagramm): Tag 4 |
| `notebooks/key_numbers.ipynb` | Kennzahlen-Notebook: Kernzahlen aus dem Star-Schema neu berechnet (Tag 8) |
| `outputs/Europe_Tourism_KPI_Workbook.xlsx` | Excel-KPI-Arbeitsmappe, 8 Blätter (Tag 8) |
| `QUESTIONS.md` | Fragenkatalog: Tag 4 |
| `queries.sql` | SQL-Versionen der 13 Fragen plus Abgleich- und Abdeckungsprüfungen (Tag 8) |
| `DATA_DICTIONARY.md` | Tabellen- und Spaltenwörterbuch mit Hinweisen (Tag 8) |
| `PIPELINE.md` + `scripts/etl_pipeline.py` | ETL-Pipeline-Doku und Ein-Befehl-Läufer (Tag 8) |

## Dashboard-Seite (Tag 3, 2026-12-13)

`dashboard/index.html` liest `dashboard/data.json` und berechnet jede Zahl
im Browser: 13 Geschäftsfragen, jede mit eigenem Diagrammtyp, Slicer für
Jahr, Länderfokus und Ranking-Maß, eine Statistikzeile unter jedem Panel
und ein sichtbares Datenquellen-Panel mit allen Einschränkungen. Fehlende
Zellen werden als fehlend gezeigt, nie als null.

## Fragenkatalog und Power-BI-Paket (Tag 4, 2026-12-14)

`QUESTIONS.md` ist der Fragenkatalog: die 13 Dashboard-Fragen, jede mit
Diagrammtyp und geprüfter Antwort für 2025 aus `dashboard/data.json`
(EU 3.144,7 Mio. Übernachtungen, 48,9 % ausländisch; Italien 535,5 Mio.;
Kanaren größte Region mit 102,3 Mio.). Der Ordner `powerbi/` enthält das
Nachbau-Paket: `model_diagram.md`, `DAX_measures.md` (kopierfertige
Measures, Basisjahr 2021, fehlend nie null) und `layout_spec.md`
(Drei-Seiten-Layout wie die Web-Seite). Keine .pbix im Repo; Paket plus
CSVs in `data/star/` sind das Rezept.

## Datenmodell-Seite (Tag 5, 15.12.2026)

`dashboard/model.html` dokumentiert das Modell hinter dem Dashboard im
Serienformat: SVG-Diagramm des Star-Schemas (3 Dimensionen, 3 Fakten,
`fact_eu_annual` eigenständig, weil Eurostat das EU-Aggregat nur jährlich
veröffentlicht), Tabellenverzeichnis mit den geprüften Zeilenzahlen
(19.585 Modellzeilen insgesamt), die fünf Power-BI-Beziehungen und ein
Bereinigungsabschnitt zum NUTS-2024-Filter (274 Rohcodes auf 244 Regionen),
den 264 fehlenden Regions-Monats-Zellen, den 157 leeren Aufteilungen der
französischen Überseeregionen und den zwei sichtbaren
EU-Abgleichsdifferenzen. Der Dashboard-Kopf verlinkt bereits darauf. Jede
Zahl wurde vor dem Schreiben mit `scripts/verify_star_schema.py` gegen
die CSVs geprüft.

## Build

```bash
bash scripts/pull_data.sh   # tour_occ_nin2m von der Eurostat-API abrufen
python3 scripts/verify_pull.py   # Prüfungen von Tag 1 auf der TOTAL-Teilmenge
python3 scripts/build_star_schema.py   # Star-Schema + dashboard/data.json
python3 scripts/verify_star_schema.py   # geschriebene Ausgaben prüfen
```

Oder die ganze Pipeline mit einem Befehl (siehe `PIPELINE.md`):
`python3 scripts/etl_pipeline.py` offline, mit `--pull` zuerst frische
Eurostat-Daten abrufen.

## Prüfungsdurchlauf (Tag 6, 2026-12-16)

Eine vollständige Nachprüfung vor der Site-Integration, ohne
Datenänderungen. Beide Prüfer laufen grün (`verify_pull.py` mit exakten
Stichproben, `verify_star_schema.py` mit allen Checks). Jede Zahl in
`QUESTIONS.md`, dieser README, dem Power-BI-Paket und der
Datenmodell-Seite wurde aus `dashboard/data.json` neu berechnet und stimmte
überein, auch die exakten DAX-Prüfzahlen (EU 3.144.708.979; Italien
535.463.245; Deutschland 440.187.561; Canarias 102.327.700). Das
Dashboard-Skript lief headless über alle 486 Slicer-Kombinationen (6 Jahre,
27 Fokusländer, 3 Ranking-Maße): Jedes Panel rendert, alle 13
Statistikzeilen sind gefüllt, keine NaN- oder undefined-Werte, und das
Zypern-Gauge für 2020 bleibt absichtlich leer. Beide Seiten und `data.json`
antworten mit HTTP 200. Die einzigen Korrekturen waren dokumentarisch: Der
Umfangsabschnitt nennt jetzt die tatsächlich gebauten Visualisierungstypen,
und die Struktur-Tabelle stellt Notebook und KPI-Arbeitsmappe nicht mehr als
bereits vorhanden dar.

## Serien-Artefakte (Tag 8, 2026-12-18)

Die übrigen Serien-Artefakte, alle aus dem geprüften Star-Schema
berechnet: `queries.sql` (SQL-Versionen der 13 Dashboard-Fragen plus
EU-Abgleich und Abdeckungsprüfung, auf SQLite getestet; Q8 verlangt eine
vollständige 12-monatige Inlands-/Auslandsaufteilung, sodass Mayotte mit
einem aufgeteilten Monat 2025 wie auf dem Dashboard ausgeschlossen ist,
240 Regionen), `notebooks/key_numbers.ipynb` (Kernzahlen aus `data/star/`
neu berechnet, Ausgaben aus einer echten Ausführung),
`outputs/Europe_Tourism_KPI_Workbook.xlsx` (8 Blätter: README, EU
jährlich, Land jährlich, Länder-Ranking 2025, Top 25 Regionen 2025,
deutsche Regionen 2025, monatlich EU und Deutschland, Saisonalität 2025),
`DATA_DICTIONARY.md` (jede Tabelle und Spalte, Regeln für fehlende Zellen,
geprüfte Identitäten) und `PIPELINE.md` mit `scripts/etl_pipeline.py`
(ein Befehl: prüfen, bauen, prüfen; `--pull` ruft zuerst frische
Eurostat-Daten ab). Der Offline-Lauf erzeugte `dashboard/data.json` und
alle sechs Star-CSVs byte-identisch, keine veröffentlichte Zahl hat sich
bewegt.

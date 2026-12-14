# Power BI Package: Europe's Tourism Map

Everything needed to rebuild the web dashboard in Power BI Desktop on a
Windows PC, by drag-and-drop and copy-paste. No .pbix is committed; the
package is the recipe, and the CSVs in `../data/star/` are the ingredients.

| File | What it is |
|---|---|
| `model_diagram.md` | Star schema diagram, verified row counts, relationships to create |
| `DAX_measures.md` | Copy-paste DAX measures, question to measure map, 2025 check figures |
| `layout_spec.md` | Three-page layout mirroring the web dashboard panel for panel |

Start with `model_diagram.md`, then paste measures, run the 2025 checks in
`DAX_measures.md`, then build pages from `layout_spec.md`. The business
questions and verified answers are in `../QUESTIONS.md`.

Data: Eurostat `tour_occ_nin2m`, DOI 10.2908/TOUR_OCC_NIN2M, CC BY 4.0.
Coverage 2020-2025 monthly, 244 NUTS 2024 regions, 27 countries. Missing
cells are blank, never zero: Cyprus has no 2020, five Portuguese and two
Dutch regions start in 2023, four French overseas regions have no
domestic/foreign split in 157 months.

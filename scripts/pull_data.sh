#!/usr/bin/env bash
# Pull Eurostat tour_occ_nin2m (monthly nights, NUTS-2), unit NR, all
# residency categories (DOM, FOR, TOTAL). Day 1 pulled TOTAL only;
# Day 2 widened the pull so the domestic vs foreign question has data.
# Free Eurostat Statistics API, no key, no registration. Re-run any
# time to refresh data/raw/tour_occ_nin2m.json, then run
# python3 scripts/build_star_schema.py and
# python3 scripts/verify_star_schema.py.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p data/raw
curl -s --max-time 300 \
  "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/tour_occ_nin2m?format=JSON&lang=en&unit=NR" \
  -o data/raw/tour_occ_nin2m.json
echo "saved data/raw/tour_occ_nin2m.json ($(stat -c%s data/raw/tour_occ_nin2m.json) bytes)"

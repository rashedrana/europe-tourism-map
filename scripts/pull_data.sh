#!/usr/bin/env bash
# Day 1 pull: Eurostat tour_occ_nin2m (monthly nights, NUTS-2), unit NR,
# travellers TOTAL. Free Eurostat Statistics API, no key, no registration.
# Re-run any time to refresh data/raw/tour_occ_nin2m.json, then run
# python3 scripts/verify_pull.py to check the pull.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p data/raw
curl -s --max-time 300 \
  "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/tour_occ_nin2m?format=JSON&lang=en&unit=NR&c_resid=TOTAL" \
  -o data/raw/tour_occ_nin2m.json
echo "saved data/raw/tour_occ_nin2m.json ($(stat -c%s data/raw/tour_occ_nin2m.json) bytes)"

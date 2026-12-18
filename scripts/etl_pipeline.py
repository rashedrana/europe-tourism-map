#!/usr/bin/env python3
"""Run the Europe's Tourism Map ETL pipeline end to end.

Stages (see PIPELINE.md):
  1. pull            scripts/pull_data.sh        (only with --pull)
  2. verify pull     scripts/verify_pull.py
  3. build           scripts/build_star_schema.py
  4. verify outputs  scripts/verify_star_schema.py

Without --pull the pipeline works offline from data/raw/tour_occ_nin2m.json
already on disk, so the published numbers reproduce exactly. It stops at
the first failing stage and exits with that stage's exit code; nothing
downstream is rebuilt on bad data.

Usage:
  python3 scripts/etl_pipeline.py           # offline: verify, build, verify
  python3 scripts/etl_pipeline.py --pull    # pull fresh Eurostat data first
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

STAGES = [
    ("verify pull", [sys.executable, "scripts/verify_pull.py"]),
    ("build star schema + dashboard/data.json",
     [sys.executable, "scripts/build_star_schema.py"]),
    ("verify outputs", [sys.executable, "scripts/verify_star_schema.py"]),
]


def run(name: str, cmd: list[str]) -> int:
    print(f"\n=== stage: {name} ===")
    print("$", " ".join(cmd))
    result = subprocess.run(cmd, cwd=ROOT)
    if result.returncode != 0:
        print(f"stage failed: {name} (exit {result.returncode}); stopping")
    return result.returncode


def main() -> int:
    stages = list(STAGES)
    if "--pull" in sys.argv[1:]:
        stages.insert(0, ("pull Eurostat tour_occ_nin2m",
                          ["bash", "scripts/pull_data.sh"]))
    elif not (ROOT / "data/raw/tour_occ_nin2m.json").exists():
        print("data/raw/tour_occ_nin2m.json is missing; "
              "run with --pull to fetch it from Eurostat first")
        return 1
    for name, cmd in stages:
        code = run(name, cmd)
        if code != 0:
            return code
    print("\npipeline complete: all stages passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())

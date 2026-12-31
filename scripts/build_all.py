"""One-command full build pipeline for the tmacker/College repository.

Runs:
  1. fetch_scorecard.py --seed-from-yaml  (preserves any live API entries)
  2. score_and_rank.py                    (validates all YAMLs + writes rankings_summary.md)
  3. build_dossiers.py                    (renders all dossiers/*.md)
  4. build_tracker_xlsx.py                (builds 6-tab Music_College_Application_Tracker_2028.xlsx)
  5. build_dashboard.py                   (builds self-contained dashboard/index.html)
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_dashboard
import build_dossiers
import build_tracker_xlsx
import fetch_scorecard
import score_and_rank


def main() -> None:
    print("== 1/5 Seeding College Scorecard cache ==")
    fetch_scorecard.seed_from_yaml()

    print("\n== 2/5 Validating YAML profiles & computing weighted rankings ==")
    score_and_rank.build_rankings_summary()

    print("\n== 3/5 Rendering Markdown dossiers ==")
    build_dossiers.build_all_dossiers()

    print("\n== 4/5 Building 6-tab Excel workbook ==")
    build_tracker_xlsx.build_workbook()

    print("\n== 5/5 Building interactive HTML dashboard ==")
    build_dashboard.build_dashboard()

    print("\nAll deliverables rebuilt successfully.")


if __name__ == "__main__":
    main()

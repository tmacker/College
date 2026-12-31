"""Fetch U.S. Dept. of Education College Scorecard data or seed cache from YAML profiles.

Usage:
  # Seed/refresh local cache from verified YAML scorecard snapshots (works offline):
  python3 scripts/fetch_scorecard.py --seed-from-yaml

  # Pull live updates from the federal College Scorecard API (requires free api.data.gov key):
  export DATA_GOV_API_KEY="your_key"
  python3 scripts/fetch_scorecard.py
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path
from typing import Any

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import RAW_DIR, SCORECARD_CACHE_PATH, load_all_schools

API_URL = "https://api.data.gov/ed/collegescorecard/v1/schools"
API_FIELDS = ",".join(
    [
        "id",
        "school.name",
        "latest.completion.rate_suppressed.overall",
        "latest.cost.avg_net_price.overall",
        "latest.cost.tuition.in_state",
        "latest.cost.tuition.out_of_state",
        "latest.programs.cip_4_digit",
    ]
)


def extract_music_program_metrics(programs: list[dict[str, Any]] | None) -> tuple[int | None, int | None]:
    """Extract Bachelor's Music (CIP 5009, cred_level=3) median debt & 4-yr earnings."""
    if not programs:
        return None, None
    for prog in programs:
        if str(prog.get("code")) == "5009" and prog.get("credential", {}).get("level") == 3:
            debt = (
                prog.get("debt", {})
                .get("staff_grad_plus", {})
                .get("all", {})
                .get("eval_inst", {})
                .get("median")
            )
            if debt is None:
                debt = (
                    prog.get("debt", {})
                    .get("parent_plus", {})
                    .get("all", {})
                    .get("eval_inst", {})
                    .get("median")
                )
            earnings = (
                prog.get("earnings", {})
                .get("highest", {})
                .get("4_yr", {})
                .get("overall_median_earnings")
            )
            if earnings is None:
                earnings = (
                    prog.get("earnings", {})
                    .get("highest", {})
                    .get("1_yr", {})
                    .get("overall_median_earnings")
                )
            return debt, earnings
    return None, None


def seed_from_yaml() -> dict[str, Any]:
    schools = load_all_schools(validate=False)
    existing: dict[str, Any] = {}
    if SCORECARD_CACHE_PATH.exists():
        with SCORECARD_CACHE_PATH.open("r", encoding="utf-8") as f:
            existing = json.load(f)

    today = dt.date.today().isoformat()
    cache = dict(existing)
    for s in schools:
        ipeds = str(s.get("ipeds_id", "")).strip()
        if not ipeds:
            continue
        # Do not overwrite live API pull with snapshot unless missing
        if ipeds in cache and cache[ipeds].get("source_mode") == "live_api":
            continue
        sc = s.get("scorecard") or {}
        cache[ipeds] = {
            "slug": s["slug"],
            "school_name": s["name"],
            "ipeds_id": ipeds,
            "grad_rate_pct": sc.get("grad_rate_pct"),
            "avg_net_price_usd": sc.get("avg_net_price_usd"),
            "music_median_debt_usd": sc.get("music_median_debt_usd"),
            "music_earnings_4yr_usd": sc.get("music_earnings_4yr_usd"),
            "scorecard_url": sc.get("scorecard_url") or f"https://collegescorecard.ed.gov/school/?{ipeds}",
            "source_mode": "verified_snapshot",
            "updated_at": today,
        }

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    with SCORECARD_CACHE_PATH.open("w", encoding="utf-8") as f:
        json.dump(cache, f, indent=2, sort_keys=True)
    print(f"Seeded {SCORECARD_CACHE_PATH} with {len(cache)} institutions.")
    return cache


def fetch_live(api_key: str) -> dict[str, Any]:
    schools = load_all_schools(validate=False)
    cache = seed_from_yaml()
    today = dt.date.today().isoformat()
    updated = 0

    for s in schools:
        ipeds = str(s.get("ipeds_id", "")).strip()
        if not ipeds or not ipeds.isdigit():
            continue
        try:
            resp = requests.get(
                API_URL,
                params={"api_key": api_key, "id": ipeds, "fields": API_FIELDS},
                timeout=20,
            )
            resp.raise_for_status()
            results = resp.json().get("results", [])
            if not results:
                continue
            r = results[0]
            grad = r.get("latest.completion.rate_suppressed.overall")
            net_price = r.get("latest.cost.avg_net_price.overall")
            debt, earnings = extract_music_program_metrics(r.get("latest.programs.cip_4_digit"))

            entry = cache.get(ipeds, {})
            if grad is not None:
                entry["grad_rate_pct"] = round(float(grad) * 100.0, 1)
            if net_price is not None:
                entry["avg_net_price_usd"] = int(round(float(net_price)))
            if debt is not None:
                entry["music_median_debt_usd"] = int(round(float(debt)))
            if earnings is not None:
                entry["music_earnings_4yr_usd"] = int(round(float(earnings)))
            entry["scorecard_url"] = f"https://collegescorecard.ed.gov/school/?{ipeds}"
            entry["source_mode"] = "live_api"
            entry["updated_at"] = today
            cache[ipeds] = entry
            updated += 1
        except Exception as exc:
            print(f"[WARN] Failed live Scorecard fetch for {s['name']} ({ipeds}): {exc}")

    with SCORECARD_CACHE_PATH.open("w", encoding="utf-8") as f:
        json.dump(cache, f, indent=2, sort_keys=True)
    print(f"Live College Scorecard refresh complete: {updated}/{len(schools)} updated.")
    return cache


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch or seed College Scorecard data.")
    parser.add_argument(
        "--seed-from-yaml",
        action="store_true",
        help="Populate scorecard_cache.json from verified snapshots inside data/schools/*.yaml",
    )
    args = parser.parse_args()

    api_key = os.environ.get("DATA_GOV_API_KEY", "").strip()
    if args.seed_from_yaml or not api_key:
        if not args.seed_from_yaml and not api_key:
            print("DATA_GOV_API_KEY not set — seeding scorecard_cache.json from verified YAML snapshots.")
            print("To refresh live from api.data.gov, register free at https://api.data.gov/signup/ and set DATA_GOV_API_KEY.")
        seed_from_yaml()
    else:
        fetch_live(api_key)


if __name__ == "__main__":
    main()

"""Shared loaders, schema validation, and weighted scoring utilities."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = REPO_ROOT / "config"
SCHOOLS_DIR = REPO_ROOT / "data" / "schools"
RAW_DIR = REPO_ROOT / "data" / "raw"
DOSSIERS_DIR = REPO_ROOT / "dossiers"
OUTPUTS_DIR = REPO_ROOT / "outputs"
DASHBOARD_DIR = REPO_ROOT / "dashboard"
SCORECARD_CACHE_PATH = RAW_DIR / "scorecard_cache.json"

DIMENSION_KEYS = [
    "jazz_trumpet_studio",
    "composition_depth",
    "play_write_synergy",
    "academic_science_breadth",
    "outcomes_network",
    "net_cost_ca_value",
]


def load_weights_config() -> dict[str, Any]:
    with (CONFIG_DIR / "weights.yaml").open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_timeline_config() -> dict[str, Any]:
    with (CONFIG_DIR / "timeline_2028.yaml").open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_scorecard_cache() -> dict[str, Any]:
    if not SCORECARD_CACHE_PATH.exists():
        return {}
    with SCORECARD_CACHE_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def validate_school(data: dict[str, Any], path: Path) -> list[str]:
    errors: list[str] = []
    top_required = [
        "slug",
        "name",
        "short_name",
        "city",
        "state",
        "region",
        "institution_type",
        "track_category",
        "admissions_tier",
        "ipeds_id",
        "website",
        "programs",
        "admissions_2028",
        "faculty",
        "outcomes",
        "financials",
        "scores",
        "score_rationales",
        "sources",
    ]
    for k in top_required:
        if k not in data or data[k] in (None, ""):
            errors.append(f"{path.name}: missing required top-level key '{k}'")

    scores = data.get("scores", {}) or {}
    for d in DIMENSION_KEYS:
        val = scores.get(d)
        if not isinstance(val, (int, float)) or not (1.0 <= float(val) <= 5.0):
            errors.append(f"{path.name}: score '{d}' must be number between 1.0 and 5.0 (got {val!r})")

    sources = data.get("sources", []) or []
    if len(sources) < 3:
        errors.append(f"{path.name}: expected at least 3 cited sources, found {len(sources)}")
    for idx, src in enumerate(sources):
        if not src.get("url") or not str(src["url"]).startswith("http"):
            errors.append(f"{path.name}: source[{idx}] missing valid http(s) url")

    return errors


def load_all_schools(validate: bool = True) -> list[dict[str, Any]]:
    scorecard_cache = load_scorecard_cache()
    schools: list[dict[str, Any]] = []
    all_errors: list[str] = []

    for path in sorted(SCHOOLS_DIR.glob("*.yaml")):
        if path.name.startswith("_"):
            continue
        with path.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        if validate:
            all_errors.extend(validate_school(data, path))

        # Merge cached Scorecard data if present (cache wins if live API refreshed, else YAML block)
        ipeds = str(data.get("ipeds_id", "")).strip()
        yaml_sc = data.get("scorecard") or {}
        cache_sc = scorecard_cache.get(ipeds) or scorecard_cache.get(data.get("slug", "")) or {}
        merged_sc = {
            "grad_rate_pct": cache_sc.get("grad_rate_pct", yaml_sc.get("grad_rate_pct")),
            "avg_net_price_usd": cache_sc.get("avg_net_price_usd", yaml_sc.get("avg_net_price_usd")),
            "music_median_debt_usd": cache_sc.get("music_median_debt_usd", yaml_sc.get("music_median_debt_usd")),
            "music_earnings_4yr_usd": cache_sc.get("music_earnings_4yr_usd", yaml_sc.get("music_earnings_4yr_usd")),
            "scorecard_url": cache_sc.get(
                "scorecard_url",
                yaml_sc.get("scorecard_url") or (f"https://collegescorecard.ed.gov/school/?{ipeds}" if ipeds else ""),
            ),
            "source_mode": cache_sc.get("source_mode", "verified_snapshot"),
        }
        data["scorecard"] = merged_sc
        schools.append(data)

    if validate and all_errors:
        raise ValueError("Schema validation errors:\n" + "\n".join(f"  - {e}" for e in all_errors))

    return schools


def compute_weighted_score(scores: dict[str, float], weights: dict[str, float]) -> float:
    total_w = sum(weights[d] for d in DIMENSION_KEYS)
    if total_w <= 0:
        return 0.0
    weighted = sum(float(scores[d]) * float(weights[d]) for d in DIMENSION_KEYS) / total_w
    return round(weighted, 2)


def rank_schools(schools: list[dict[str, Any]], weights: dict[str, float]) -> list[dict[str, Any]]:
    enriched = []
    for s in schools:
        item = dict(s)
        item["weighted_score"] = compute_weighted_score(s["scores"], weights)
        enriched.append(item)
    enriched.sort(
        key=lambda x: (
            -x["weighted_score"],
            -float(x["scores"]["jazz_trumpet_studio"]),
            -float(x["scores"]["composition_depth"]),
            x["name"],
        )
    )
    for idx, item in enumerate(enriched, start=1):
        item["rank"] = idx
    return enriched


def fmt_currency(val: Any) -> str:
    if val is None or val == "":
        return "N/A"
    try:
        return f"${int(round(float(val))):,}"
    except (ValueError, TypeError):
        return str(val)


def fmt_pct(val: Any) -> str:
    if val is None or val == "":
        return "N/A"
    try:
        num = float(val)
        if 0 < num <= 1.0:
            num *= 100.0
        return f"{num:.0f}%"
    except (ValueError, TypeError):
        return str(val)

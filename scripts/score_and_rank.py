"""Validate all school YAML files, compute weighted rankings, and render outputs/rankings_summary.md."""

from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (
    DIMENSION_KEYS,
    OUTPUTS_DIR,
    fmt_currency,
    load_all_schools,
    load_weights_config,
    rank_schools,
)


def build_rankings_summary() -> list[dict]:
    weights_cfg = load_weights_config()
    schools = load_all_schools(validate=True)
    default_preset_key = weights_cfg["default_preset"]
    default_weights = weights_cfg["presets"][default_preset_key]["weights"]
    ranked = rank_schools(schools, default_weights)

    lines: list[str] = []
    lines.append("# Music College Rankings Summary — Jazz Trumpet & Composition (Class of 2028)")
    lines.append("")
    lines.append(
        f"> Generated automatically on **{dt.date.today().isoformat()}** from `{len(schools)}` verified school profiles in `data/schools/*.yaml` using `config/weights.yaml`."
    )
    lines.append("> Customize weights anytime in `config/weights.yaml`, in `dashboard/index.html`, or in the `Weighted Rankings` tab of `outputs/Music_College_Application_Tracker_2028.xlsx`.")
    lines.append("")

    # Default weights table
    lines.append("## Active Default Weights (`balanced_explorer`)")
    lines.append("")
    lines.append("| Dimension | Weight | What It Measures |")
    lines.append("|---|---:|---|")
    for k in DIMENSION_KEYS:
        meta = weights_cfg["dimensions"][k]
        lines.append(f"| **{meta['label']}** | {default_weights[k]}% | {meta['description']} |")
    lines.append("")

    # Full 30-school ranked table
    lines.append("## Full 30-School Ranking (Balanced Explorer Preset)")
    lines.append("")
    lines.append(
        "| Rank | School | State | Track | Tier | Score | Trumpet | Comp | Synergy | Science | Outcomes | CA Value | Est. COA | Science Minor |"
    )
    lines.append("|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    for s in ranked:
        sc = s["scores"]
        fin = s["financials"]
        prog = s["programs"]
        link = f"[{s['short_name']}](../dossiers/{s['slug']}.md)"
        lines.append(
            f"| {s['rank']} | {link} | {s['state']} | {s['track_category']} | {s['admissions_tier']} "
            f"| **{s['weighted_score']:.2f}** | {sc['jazz_trumpet_studio']:.1f} | {sc['composition_depth']:.1f} "
            f"| {sc['play_write_synergy']:.1f} | {sc['academic_science_breadth']:.1f} | {sc['outcomes_network']:.1f} "
            f"| {sc['net_cost_ca_value']:.1f} | {fmt_currency(fin.get('est_coa_sticker'))} | {prog['science_minor_feasibility']} |"
        )
    lines.append("")

    # Preset Top-10 comparisons
    lines.append("## How Rankings Shift by Family Priority Preset")
    lines.append("")
    for pkey, pmeta in weights_cfg["presets"].items():
        pranked = rank_schools(schools, pmeta["weights"])
        lines.append(f"### {pmeta['name']}")
        lines.append(f"*{pmeta['description']}*")
        lines.append("")
        lines.append("| Rank | School | Score | Tier | Track | Tuition Type | Science Minor |")
        lines.append("|---:|---|---:|---|---|---|---|")
        for s in pranked[:10]:
            lines.append(
                f"| {s['rank']} | [{s['short_name']}](../dossiers/{s['slug']}.md) | **{s['weighted_score']:.2f}** "
                f"| {s['admissions_tier']} | {s['track_category']} | {s['financials']['tuition_type']} "
                f"| {s['programs']['science_minor_feasibility']} |"
            )
        lines.append("")

    # Balanced application portfolio builder
    lines.append("## Balanced Tier Distribution Across All 30 Schools")
    lines.append("")
    tier_groups: dict[str, list[dict]] = {}
    for s in ranked:
        tier_groups.setdefault(s["admissions_tier"], []).append(s)
    for tier in ["Far Reach", "Reach", "Reach / Target", "Target", "Target / Likely", "Likely / High Value"]:
        members = tier_groups.get(tier, [])
        if not members:
            continue
        names = ", ".join(f"[{m['short_name']}](../dossiers/{m['slug']}.md) ({m['weighted_score']:.2f})" for m in members)
        lines.append(f"- **{tier} ({len(members)}):** {names}")
    lines.append("")

    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUTPUTS_DIR / "rankings_summary.md"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {out_path} ({len(ranked)} schools ranked).")
    return ranked


if __name__ == "__main__":
    build_rankings_summary()

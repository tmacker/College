"""Generate traceable Markdown dossiers in dossiers/<slug>.md from YAML + Scorecard data."""

from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (
    DIMENSION_KEYS,
    DOSSIERS_DIR,
    fmt_currency,
    fmt_pct,
    load_all_schools,
    load_weights_config,
    rank_schools,
)


def render_dossier(s: dict[str, Any], weights_cfg: dict[str, Any], total_schools: int) -> str:
    prog = s["programs"]
    adm = s["admissions_2028"]
    fac = s["faculty"]
    out = s["outcomes"]
    fin = s["financials"]
    sc_data = s.get("scorecard") or {}
    scores = s["scores"]
    rationales = s["score_rationales"]
    default_weights = weights_cfg["presets"][weights_cfg["default_preset"]]["weights"]

    lines: list[str] = []
    lines.append(f"# {s['name']}")
    lines.append("")
    lines.append(
        f"**{s['city']}, {s['state']}** | **{s['institution_type']}** | **{s['track_category']}** | "
        f"**Admissions Tier:** `{s['admissions_tier']}` | **Rank:** `#{s['rank']} of {total_schools}` (Score: **{s['weighted_score']:.2f} / 5.00**)"
    )
    lines.append("")
    lines.append(f"- **Official Program Website:** {s['website']}")
    lines.append(f"- **NASM Accredited:** {s.get('nasm_accredited', 'See catalog')} | **IPEDS ID:** `{s['ipeds_id']}`")
    lines.append(f"- **Science Minor Feasibility:** `{prog['science_minor_feasibility']}` | **Tuition Type (CA Resident):** `{fin['tuition_type']}`")
    lines.append("")

    # 1. Program & Degree Fit
    lines.append("## 1. Degree & Track Fit (Jazz Trumpet + Composition + Science)")
    lines.append("")
    lines.append(f"- **Primary Jazz Performance / Studies Degree:** {prog['primary_jazz_degree']}")
    lines.append(f"- **Primary Composition / Arranging Degree:** {prog['primary_comp_degree']}")
    lines.append(f"- **Recommended Application Path:** {prog['recommended_path']}")
    lines.append(f"- **Classical vs. Jazz Composition Nuance:** {prog['classical_vs_jazz_note']}")
    lines.append(f"- **Science Minor / Academic Breadth (`{prog['science_minor_feasibility']}`):** {prog['science_minor_details']}")
    lines.append("")

    # 2. Weighted Score Breakdown
    lines.append("## 2. Strengths & Weighted Score Breakdown")
    lines.append("")
    lines.append("| Dimension | Default Weight | Score (1–5) | Evidence-Backed Rationale |")
    lines.append("|---|---:|---:|---|")
    for d in DIMENSION_KEYS:
        label = weights_cfg["dimensions"][d]["label"]
        w = default_weights[d]
        lines.append(f"| **{label}** | {w}% | **{scores[d]:.1f}** | {rationales[d]} |")
    lines.append(f"| **Weighted Composite (Balanced Explorer)** | **100%** | **{s['weighted_score']:.2f}** | Computed via `config/weights.yaml` |")
    lines.append("")

    # Pros & Watchouts
    lines.append("### Key Pros")
    for p in s.get("pros", []):
        lines.append(f"- {p}")
    lines.append("")
    lines.append("### Watchouts & Trade-offs")
    for w_item in s.get("watchouts", []):
        lines.append(f"- {w_item}")
    lines.append("")

    # 3. Target Faculty
    lines.append("## 3. Key Faculty to Research & Contact for Trial Lessons")
    lines.append("")
    lines.append("### Jazz Trumpet Studio")
    for f in fac.get("jazz_trumpet", []):
        url_part = f" — [Faculty Bio]({f['url']})" if f.get("url") else ""
        lines.append(f"- **{f['name']}** ({f.get('role', 'Jazz Trumpet')}){url_part}")
    lines.append("")
    lines.append("### Jazz Composition / Arranging & Composition")
    for f in fac.get("composition_arranging", []):
        url_part = f" — [Faculty Bio]({f['url']})" if f.get("url") else ""
        lines.append(f"- **{f['name']}** ({f.get('role', 'Composition / Arranging')}){url_part}")
    lines.append("")

    # 4. Admissions & Audition Requirements (Class of 2028)
    lines.append("## 4. Class of 2028 Admissions, Audition & Portfolio Matrix")
    lines.append("")
    lines.append("| Field | Details |")
    lines.append("|---|---|")
    lines.append(f"| **Application Portal** | {adm['application_portal']} |")
    lines.append(f"| **Early Action / ED** | {adm['ea_ed_deadline']} |")
    lines.append(f"| **Main / Priority Deadline** | **{adm['main_deadline']}** |")
    lines.append(f"| **Prescreening Required?** | {adm['prescreening_required']} |")
    lines.append(f"| **Audition / Interview Window** | {adm['audition_window']} |")
    lines.append(f"| **Jazz Trumpet Audition Notes** | {adm['trumpet_audition_notes']} |")
    lines.append(f"| **Composition Portfolio Notes** | {adm['composition_portfolio_notes']} |")
    lines.append("")
    lines.append("> *Verify exact Fall 2028 prescreening repertoire and upload specs when portals refresh in August–September 2027.*")
    lines.append("")

    # 5. Recent Success Outcomes
    lines.append("## 5. Recent Success Outcomes & Career Ecosystem")
    lines.append("")
    lines.append("### Traceable Recent Highlights (Awards, Competitions & Alumni)")
    for h in out.get("recent_highlights", []):
        lines.append(f"- {h}")
    lines.append("")
    lines.append(f"**Local Scene & Career Ecosystem:** {out['career_ecosystem']}")
    lines.append("")
    lines.append("### U.S. College Scorecard Snapshot (Institutional & Music CIP `5009`)")
    lines.append("")
    lines.append("| Metric | Value |")
    lines.append("|---|---:|")
    lines.append(f"| **Overall Graduation Rate** | {fmt_pct(sc_data.get('grad_rate_pct'))} |")
    lines.append(f"| **Average Annual Net Price (Federal)** | {fmt_currency(sc_data.get('avg_net_price_usd'))} |")
    lines.append(f"| **Music Bachelor's Median Debt (CIP 5009)** | {fmt_currency(sc_data.get('music_median_debt_usd'))} |")
    lines.append(f"| **Music Bachelor's Median Earnings (4-yr, CIP 5009)** | {fmt_currency(sc_data.get('music_earnings_4yr_usd'))} |")
    if sc_data.get("scorecard_url"):
        lines.append(f"| **Official Scorecard Profile** | [View on CollegeScorecard.ed.gov]({sc_data['scorecard_url']}) |")
    lines.append("")
    if out.get("scorecard_notes"):
        lines.append(f"*{out['scorecard_notes']}*")
        lines.append("")

    # 6. Financial Aid & CA Value
    lines.append("## 6. Cost, Financial Aid & California Resident Value")
    lines.append("")
    lines.append("| Financial Factor | Details |")
    lines.append("|---|---|")
    lines.append(f"| **Tuition Category (CA Resident)** | {fin['tuition_type']} |")
    lines.append(f"| **Est. Annual Tuition (Sticker)** | {fmt_currency(fin.get('est_tuition_sticker'))} |")
    lines.append(f"| **Est. Annual Full Cost of Attendance (COA)** | {fmt_currency(fin.get('est_coa_sticker'))} |")
    lines.append(f"| **Aid Model** | {fin['aid_model']} |")
    lines.append(f"| **California Advantage / Value Notes** | {fin['ca_value_notes']} |")
    lines.append(f"| **Required Aid Forms** | {fin['aid_forms']} |")
    lines.append(f"| **Net Price Calculator** | [Run Official Net Price Calculator]({fin['net_price_calculator_url']}) |")
    lines.append("")

    # 7. Family Visit & Trial Lesson Log
    lines.append("## 7. Family Campus Visit & Trial Lesson Log")
    lines.append("")
    lines.append("- **Campus Visit Date:** _TBD_")
    lines.append("- **Trial Lesson(s) Completed:** _TBD_")
    lines.append("- **Student Impressions (Studio Vibe / Ensembles / Campus):** _Add notes here_")
    lines.append("- **Estimated Personalized Net Cost (from NPC):** _Add NPC figure here_")
    lines.append("")

    # 8. Traceable Sources
    lines.append("## 8. Verified Sources & Traceable Links")
    lines.append("")
    lines.append("| Category | Source | URL | Verified |")
    lines.append("|---|---|---|---|")
    for src in s.get("sources", []):
        cat = src.get("category", "Reference")
        label = src.get("label", src["url"])
        url = src["url"]
        vdate = src.get("verified_date", dt.date.today().isoformat())
        lines.append(f"| {cat} | {label} | {url} | {vdate} |")
    lines.append("")

    return "\n".join(lines)


def build_all_dossiers() -> int:
    weights_cfg = load_weights_config()
    schools = load_all_schools(validate=True)
    default_weights = weights_cfg["presets"][weights_cfg["default_preset"]]["weights"]
    ranked = rank_schools(schools, default_weights)

    DOSSIERS_DIR.mkdir(parents=True, exist_ok=True)
    # Remove stale dossiers not matching current slugs
    valid_names = {f"{s['slug']}.md" for s in ranked}
    for old in DOSSIERS_DIR.glob("*.md"):
        if old.name not in valid_names:
            old.unlink()

    for s in ranked:
        content = render_dossier(s, weights_cfg, len(ranked))
        (DOSSIERS_DIR / f"{s['slug']}.md").write_text(content, encoding="utf-8")

    print(f"Generated {len(ranked)} Markdown dossiers in {DOSSIERS_DIR}/.")
    return len(ranked)


if __name__ == "__main__":
    build_all_dossiers()

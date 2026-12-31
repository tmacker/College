# College Research Hub — Jazz Trumpet & Music Composition (Class of 2028)

An organized, traceable, data-driven college research repository built for a **California Class of 2028** high school student pursuing **Jazz Trumpet Performance**, **Music Composition / Arranging**, and potential **Science Minors / Dual Degrees**.

This repository builds directly off the original [`Music_Composition_Application_Tracker.xlsx`](data/raw/Music_Composition_Application_Tracker.xlsx), shifting the timeline to **Fall 2028 entry**, expanding to **30 balanced schools** across **Conservatory**, **University-Conservatory**, and **California / WUE Public** tracks, and generating synchronized dossiers, rankings, an enhanced 6-tab Excel workbook, and an interactive web dashboard from one single source of truth.

---

## Quick Start

### 1. Open the Deliverables Right Away (No Code Needed)
- **Live Mobile & Web Dashboard (GitHub Pages):** https://tmacker.github.io/College/ — works on iPhone, Android, tablet, and desktop (tip: tap **Share → Add to Home Screen** on your phone to save it like an app!). Adjust ranking weight sliders live, switch priority presets, filter by region/tier/science-minor feasibility, and compare schools side by side. *(Also available offline locally at [`dashboard/index.html`](dashboard/index.html).)*
- **Enhanced Excel Application Tracker:** Open [`outputs/Music_College_Application_Tracker_2028.xlsx`](outputs/Music_College_Application_Tracker_2028.xlsx) — 6 formula-driven sheets (`School Overview`, `Weighted Rankings`, `Master Checklist (2028)`, `Financial Aid & ROI`, `Faculty & Trial Lessons`, `Audition & Portfolio Matrix`).
- **Rankings Summary Table:** Read [`outputs/rankings_summary.md`](outputs/rankings_summary.md) for a quick side-by-side overview of all 30 programs across presets.
- **Individual School Dossiers:** Browse [`dossiers/`](dossiers/) for full citation-backed profiles (e.g., [`dossiers/sfcm.md`](dossiers/sfcm.md), [`dossiers/ucla.md`](dossiers/ucla.md), [`dossiers/msm.md`](dossiers/msm.md)).
- **Parent & Student Playbooks:** Start with [`guides/music_admissions_101.md`](guides/music_admissions_101.md), [`guides/portfolio_and_audition_prep.md`](guides/portfolio_and_audition_prep.md), and [`guides/research_tools_and_sources.md`](guides/research_tools_and_sources.md).

### 2. Rebuild Everything After Editing Weights or Schools
```bash
pip install -r requirements.txt

# Rebuild dossiers, rankings, 6-tab Excel workbook, and interactive HTML dashboard:
python3 scripts/build_all.py

# Check every cited URL across all 30 schools for broken links:
python3 scripts/verify_links.py

# Optional: refresh federal College Scorecard metrics live (free key from api.data.gov/signup):
export DATA_GOV_API_KEY="your_free_key_here"
python3 scripts/fetch_scorecard.py
python3 scripts/build_all.py
```

---

## Repository Structure

```text
College/
├── README.md                                  # You are here
├── requirements.txt                           # openpyxl, PyYAML, requests
├── config/
│   ├── weights.yaml                           # Editable scoring weights & priority presets
│   └── timeline_2028.yaml                     # Master Class of 2028 milestones (Spring 2027 → May 2028)
├── data/
│   ├── raw/
│   │   ├── Music_Composition_Application_Tracker.xlsx  # Original uploaded spreadsheet (preserved untouched)
│   │   └── scorecard_cache.json               # U.S. College Scorecard metrics (IPEDS / CIP 5009 Music)
│   └── schools/
│       ├── _schema.yaml                       # Field reference & citation rules
│       └── *.yaml                             # 30 school profiles (single source of truth)
├── dossiers/                                  # 30 auto-generated Markdown dossiers with verified links
├── guides/
│   ├── music_admissions_101.md                # Plain-English parent guide to music school admissions
│   ├── portfolio_and_audition_prep.md         # Jazz trumpet & composition portfolio prep + Summer 2027 camps
│   └── research_tools_and_sources.md          # External tools (NASM, College Scorecard, DownBeat, WUE, Acceptd)
├── scripts/
│   ├── build_all.py                           # One-command pipeline orchestrator
│   ├── fetch_scorecard.py                     # Pulls U.S. Dept. of Education College Scorecard API data
│   ├── score_and_rank.py                      # Validates YAML schema & calculates weighted rankings
│   ├── build_dossiers.py                      # Renders dossiers/*.md from YAML + Scorecard cache
│   ├── build_tracker_xlsx.py                  # Builds 6-tab formula-driven Excel tracker
│   ├── build_dashboard.py                     # Builds self-contained interactive dashboard/index.html
│   └── verify_links.py                        # Audits HTTP status of every source URL
├── outputs/
│   ├── Music_College_Application_Tracker_2028.xlsx
│   ├── rankings_summary.md
│   └── link_audit_report.md
└── dashboard/
    └── index.html                             # Offline-ready interactive ranking & dossier explorer
```

---

## How the 30 Schools Are Organized

The roster balances **Reach**, **Target**, and **Likely / High-Value** options across three structural tracks (excluding Berklee and The New School per family preference):

- **Conservatory (5):** San Francisco Conservatory of Music (SFCM — RJAM), Manhattan School of Music (MSM), New England Conservatory (NEC), The Juilliard School, California Institute of the Arts (CalArts).
- **University-Conservatory (16):** USC Thornton, Eastman (U of Rochester), Oberlin Conservatory & College, Peabody (Johns Hopkins), University of Michigan (SMTD), Northwestern (Bienen), University of Miami (Frost), Indiana University (Jacobs), Michigan State University, Temple University (Boyer), University of North Texas (UNT), UT Austin (Butler), CU Boulder (Thompson), University of Washington, University of Oregon, William Paterson University. *(Note: CU Boulder, UW Seattle, and University of Oregon do not currently participate in WUE for California residents.)*
- **CA & WUE Public (9):** UCLA Herb Alpert, UC Berkeley, UC San Diego, CSU Northridge (CSUN), CSU Long Beach (Bob Cole), San Diego State (SDSU), San José State (SJSU), University of Northern Colorado (UNC — automatic WUE), University of Nevada, Reno (UNR — WUE + stackable merit starting Fall 2027).

*(Note: Curtis Institute of Music from the original spreadsheet's Financial Aid tab is classical-only with no jazz trumpet track, so it is omitted from the 30-school active roster.)*

---

## How to Customize & Extend

1. **Change Ranking Weights:** Edit `config/weights.yaml` (or use the live sliders in `dashboard/index.html` or `Weighted Rankings` tab in Excel) and re-run `python3 scripts/build_all.py`.
2. **Add a 31st School:** Copy any file in `data/schools/` (following `data/schools/_schema.yaml`), fill in verified links and scores, and run `python3 scripts/build_all.py`. Every dossier, Excel tab, summary table, and dashboard chart updates automatically.
3. **Record Visits & Trial Lessons:** Add notes directly in the `Faculty & Trial Lessons` Excel tab or inside a school's `dossiers/<slug>.md` visit log.
4. **Keep Links & Deadlines Fresh (Aug–Sep 2027):** Fall 2028 audition and portfolio requirements publish in late summer 2027. Re-run `python3 scripts/verify_links.py` and verify Acceptd/portal specs in August 2027.

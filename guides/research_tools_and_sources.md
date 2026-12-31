# Music College Research Tools & Verified Data Sources

Unlike traditional majors, U.S. News does **not** publish reliable undergraduate rankings for Jazz Studies or Music Composition. Instead, informed families triangulate **four independent layers of evidence**: federal outcomes data, accreditation/catalog verification, jazz-industry recognition, and direct faculty/net-cost research.

---

## 1. Federal & Financial Quantitative Tools

| Tool | URL | What It Provides | How This Repo Uses It |
|---|---|---|---|
| **U.S. Dept. of Education College Scorecard** | https://collegescorecard.ed.gov/ | Official graduation rates, average net price by family income, and program-level **Music (CIP `5009`)** median debt & 1-yr / 4-yr post-grad earnings. | Automated via `scripts/fetch_scorecard.py` into `data/raw/scorecard_cache.json` and embedded into every dossier & Excel ROI tab. |
| **College Scorecard REST API** | https://collegescorecard.ed.gov/data/api-documentation/ | Programmatic JSON access by IPEDS UnitID (`api.data.gov/ed/collegescorecard/v1/schools`). Free API key at https://api.data.gov/signup/. | Set `export DATA_GOV_API_KEY=...` and run `python3 scripts/fetch_scorecard.py` to refresh live federal numbers anytime. |
| **WUE Savings Finder (WICHE)** | https://www.wiche.edu/tuition-savings/wue/ | Official Western Undergraduate Exchange directory confirming which Western public universities grant CA residents ≤150% in-state tuition (e.g., UNC, UNR). | Flagged in every school YAML (`tuition_type: WUE Eligible`) and Financial Aid tab. |
| **School Net Price Calculators (NPCs)** | Individual school URLs (in each dossier) | Personalized family net cost estimate accounting for income, assets, and institutional need/merit formulas. | Direct clickable NPC link stored in every school dossier and Excel `Financial Aid & ROI` sheet. |
| **FAFSA & CSS Profile** | https://studentaid.gov/ & https://cssprofile.collegeboard.org/ | Federal aid (opens Oct 1, 2027) and private institutional need-based aid forms. | Tracked in `config/timeline_2028.yaml` and `Master Checklist (2028)`. |

---

## 2. Music Program Discovery & Accreditation Directories

| Tool | URL | Best Used For |
|---|---|---|
| **NASM Accredited Institutions Directory** | https://nasm.arts-accredit.org/directory-lists/accredited-institutions/ | Verifying National Association of Schools of Music accreditation and exact approved undergraduate degree titles (BM vs. BA vs. BFA). |
| **StageReady** | https://stageready.com/ | Performing-arts-focused school profiles comparing music degree structures, estimated net prices, and audition specs. |
| **MajoringInMusic.com** | https://majoringinmusic.com/schools-search/ | Plain-English articles for parents new to music school admissions, plus searchable lists by major (Jazz Studies, Composition, Dual Degree). |
| **Acceptd** | https://www.getacceptd.com/ | The primary portal where music prescreening videos and composition portfolios are actually uploaded (e.g., UCLA, USC, Eastman, Michigan, Oberlin, Frost, Peabody). Specs update every Aug–Sep. |
| **SlideRoom** | https://www.slideroom.com/ | Secondary arts-supplement platform used by several university music departments (paired with Common App). |

---

## 3. Jazz Trumpet & Composition Outcome Signals (Traceable Evidence)

Because federal Music earnings mix orchestral, jazz, education, and commercial graduates together, we pair College Scorecard data with **jazz- and trumpet-specific outcome benchmarks**:

- **DownBeat Student Music Awards (Annual, published in DownBeat Magazine):** https://downbeat.com/ — The gold-standard benchmark for collegiate jazz big bands, small combos, jazz soloists, original jazz compositions, and jazz arrangements. Schools like UNT, Frost, UNC, Michigan State, MSM, NEC, Eastman, IU, and CSUN appear repeatedly.
- **ASCAP Foundation Herb Alpert Young Jazz Composer Awards:** https://www.ascapfoundation.org/ — Annual national awards recognizing outstanding young jazz composers (ages 18–30), heavily populated by undergrad/grad students from Juilliard, MSM, NEC, SFCM, USC, Oberlin, Frost, and UNT.
- **BMI Future Jazz Master & Student Composer Awards:** https://bmifoundation.org/ — Prestigious national jazz and concert composition fellowships/prizes.
- **National Trumpet Competition (NTC) — Jazz Division:** https://www.nationaltrumpetcomp.org/ — Annual national collegiate jazz trumpet solo competition; finalists and winners directly reflect trumpet studio vitality.
- **International Trumpet Guild (ITG) Jazz Improvisation Competition:** https://www.trumpetguild.org/ — International benchmark for collegiate jazz trumpeters.
- **Jazz Education Network (JEN) Conference:** https://jazzednet.org/ — Annual January conference where top collegiate big bands, combos, and student composers perform and network directly with college recruiters.

---

## 4. Recommended Creative & Application Prep Tools (for the Student)

- **Score Engraving:** [MuseScore Studio 4](https://musescore.org/) (free, great sounds), [Steinberg Dorico](https://www.steinberg.net/dorico/) (modern industry favorite), or [Avid Sibelius](https://www.avid.com/sibelius).
- **Audio / Video Hosting:** Unlisted YouTube playlists (for prescreening clips and faculty outreach links) + SoundCloud or clean Google Drive folders (for composition MP3 + PDF pairings).
- **Practice & Repertoire:** iReal Pro (for practicing changes—*not* recommended for final prescreening recordings if a live rhythm section is possible), Transcribe! or Amazing Slow Downer (for transcribing trumpet solos & big band voicings).

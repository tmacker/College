"""Build a self-contained, offline-ready interactive HTML comparison & ranking dashboard.

Output: dashboard/index.html
"""

from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (
    DASHBOARD_DIR,
    DIMENSION_KEYS,
    load_all_schools,
    load_weights_config,
    rank_schools,
)

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
<meta name="apple-mobile-web-app-capable" content="yes" />
<meta name="apple-mobile-web-app-title" content="College Hub" />
<meta name="theme-color" content="#0f2544" />
<title>Jazz Trumpet &amp; Music Composition — College Research Dashboard (Class of 2028)</title>
<style>
  :root {
    --navy: #0f2544;
    --navy-light: #1e3a5f;
    --brass: #b45309;
    --brass-bg: #fef3c7;
    --bg: #f4f6fa;
    --card: #ffffff;
    --text: #0f172a;
    --muted: #475569;
    --border: #dbe3ee;
    --green: #047857;
    --green-bg: #d1fae5;
    --blue: #1d4ed8;
    --blue-bg: #dbeafe;
    --rose: #be123c;
    --rose-bg: #ffe4e6;
    --purple: #6d28d9;
    --purple-bg: #ede9fe;
  }
  * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.45;
  }
  header {
    background: linear-gradient(135deg, var(--navy) 0%, #17345e 65%, #234674 100%);
    color: #fff;
    padding: 20px 26px;
    border-bottom: 4px solid #d97706;
  }
  header h1 { margin: 0 0 6px; font-size: 21px; font-weight: 700; letter-spacing: -0.01em; }
  header p { margin: 0; font-size: 13px; color: #cbd5e1; max-width: 960px; }
  .wrap { max-width: 1480px; margin: 0 auto; padding: 18px 20px 48px; }
  .panel {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 15px 18px;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
    margin-bottom: 14px;
  }
  .panel-title {
    font-size: 13.5px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--navy);
    margin: 0 0 12px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }
  .toggle-btn {
    display: none;
    border: 1px solid var(--border);
    background: #f8fafc;
    color: var(--navy);
    border-radius: 8px;
    padding: 5px 10px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
  }
  .presets { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }
  .preset-btn {
    border: 1px solid var(--border);
    background: #f8fafc;
    color: var(--text);
    padding: 8px 12px;
    border-radius: 999px;
    font-size: 12.5px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }
  .preset-btn:hover { border-color: var(--navy); background: #eff6ff; }
  .preset-btn.active { background: var(--navy); color: #fff; border-color: var(--navy); }
  .sliders {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 12px 16px;
  }
  .slider-box label {
    display: flex;
    justify-content: space-between;
    font-size: 12.5px;
    font-weight: 600;
    color: var(--text);
    margin-bottom: 4px;
  }
  .slider-box span.pct { color: var(--brass); font-variant-numeric: tabular-nums; }
  .slider-box input[type=range] { width: 100%; accent-color: var(--navy); cursor: pointer; height: 24px; }
  .filters {
    display: grid;
    grid-template-columns: 1.5fr repeat(4, 1fr) auto;
    gap: 10px;
    align-items: end;
  }
  @media (max-width: 1024px) { .filters { grid-template-columns: 1fr 1fr; } }
  .filter-field label { display: block; font-size: 11.5px; font-weight: 600; color: var(--muted); margin-bottom: 4px; }
  .filter-field input, .filter-field select {
    width: 100%;
    padding: 9px 10px;
    border: 1px solid var(--border);
    border-radius: 8px;
    font-size: 14px;
    background: #fff;
  }
  .reset-btn {
    padding: 9px 13px;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: #f8fafc;
    font-size: 12.5px;
    font-weight: 600;
    cursor: pointer;
  }
  .reset-btn:hover { background: #e2e8f0; }

  .kpis {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 10px;
    margin-bottom: 14px;
  }
  .kpi {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 12px 14px;
  }
  .kpi .k-label { font-size: 11px; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); font-weight: 600; }
  .kpi .k-val { font-size: 19px; font-weight: 800; color: var(--navy); margin-top: 3px; }
  .kpi .k-sub { font-size: 11.5px; color: var(--muted); margin-top: 2px; }

  .main-grid {
    display: grid;
    grid-template-columns: 1.55fr 1fr;
    gap: 16px;
    align-items: start;
  }
  @media (max-width: 1160px) { .main-grid { grid-template-columns: 1fr; } }

  .table-wrap { overflow-x: auto; -webkit-overflow-scrolling: touch; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th {
    text-align: left;
    padding: 9px 7px;
    border-bottom: 2px solid var(--navy);
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    color: var(--navy);
    white-space: nowrap;
    cursor: pointer;
    user-select: none;
  }
  td { padding: 9px 7px; border-bottom: 1px solid #e9eef5; vertical-align: middle; }
  tbody tr:hover { background: #f1f6fd; }
  .rank-pill {
    display: inline-flex; align-items: center; justify-content: center;
    width: 26px; height: 26px; border-radius: 999px;
    background: #e2e8f0; color: var(--navy); font-weight: 700; font-size: 12px;
  }
  .rank-pill.top3 { background: var(--brass-bg); color: #92400e; border: 1px solid #f59e0b; }
  .school-btn {
    background: none; border: none; padding: 0; text-align: left;
    color: var(--navy); font-weight: 700; font-size: 13.5px; cursor: pointer;
  }
  .school-btn:hover { color: var(--blue); text-decoration: underline; }
  .sub-loc { font-size: 11.5px; color: var(--muted); }
  .mob-meta { display: none; margin-top: 4px; gap: 4px; flex-wrap: wrap; }
  .badge {
    display: inline-block; padding: 2px 7px; border-radius: 999px;
    font-size: 11px; font-weight: 600; white-space: nowrap;
  }
  .b-green { background: var(--green-bg); color: var(--green); }
  .b-blue { background: var(--blue-bg); color: var(--blue); }
  .b-amber { background: var(--brass-bg); color: #92400e; }
  .b-rose { background: var(--rose-bg); color: var(--rose); }
  .b-purple { background: var(--purple-bg); color: var(--purple); }
  .score-bar-wrap { display: flex; align-items: center; gap: 7px; min-width: 92px; }
  .score-num { font-weight: 800; color: var(--navy); font-variant-numeric: tabular-nums; width: 34px; }
  .bar-bg { flex: 1; height: 8px; background: #e2e8f0; border-radius: 999px; overflow: hidden; }
  .bar-fill { height: 100%; background: linear-gradient(90deg, #1e3a5f, #d97706); border-radius: 999px; }

  /* Scatter plot */
  .chart-box { position: relative; }
  .scatter-legend { display: flex; flex-wrap: wrap; gap: 12px; font-size: 11.5px; margin-bottom: 8px; color: var(--muted); }
  .legend-dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 4px; vertical-align: middle; }
  .tooltip {
    position: absolute; pointer-events: none; background: rgba(15, 37, 68, 0.95);
    color: #fff; padding: 8px 10px; border-radius: 8px; font-size: 12px;
    box-shadow: 0 6px 18px rgba(0,0,0,0.2); display: none; z-index: 20; max-width: 240px;
  }

  /* Compare panel */
  .cmp-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 10px; margin-bottom: 12px; }
  .cmp-card {
    border: 1px solid var(--border); border-radius: 9px; padding: 10px; background: #fafcff;
    font-size: 12px;
  }
  .cmp-card h4 { margin: 0 0 4px; font-size: 13px; color: var(--navy); }
  .cmp-dim { margin-bottom: 7px; }
  .cmp-dim-label { font-size: 11.5px; font-weight: 600; color: var(--muted); margin-bottom: 3px; }
  .cmp-bars { display: flex; flex-direction: column; gap: 3px; }
  .cmp-row { display: flex; align-items: center; gap: 6px; font-size: 11px; }
  .cmp-name { width: 78px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-weight: 600; }

  /* Drawer modal */
  .drawer-backdrop {
    position: fixed; inset: 0; background: rgba(15, 23, 42, 0.45);
    display: none; justify-content: flex-end; z-index: 50;
  }
  .drawer-backdrop.open { display: flex; }
  .drawer {
    width: min(720px, 100vw); height: 100%; background: #fff; overflow-y: auto;
    -webkit-overflow-scrolling: touch;
    padding: 0 24px 44px; box-shadow: -8px 0 30px rgba(0,0,0,0.2);
  }
  .drawer-head {
    position: sticky; top: 0; background: #fff; z-index: 5;
    display: flex; justify-content: space-between; align-items: flex-start; gap: 12px;
    border-bottom: 2px solid var(--navy); padding: 18px 0 12px; margin-bottom: 16px;
  }
  .drawer-head h2 { margin: 0 0 4px; font-size: 19px; color: var(--navy); }
  .close-btn {
    border: 1px solid var(--border); background: #f8fafc; border-radius: 8px;
    padding: 8px 13px; font-weight: 700; cursor: pointer; font-size: 13px; flex-shrink: 0;
  }
  .d-section { margin-bottom: 18px; }
  .d-section h3 {
    margin: 0 0 8px; font-size: 13px; text-transform: uppercase;
    letter-spacing: 0.04em; color: var(--navy); border-bottom: 1px solid var(--border); padding-bottom: 4px;
  }
  .kv-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px 14px; font-size: 12.5px; }
  @media (max-width: 640px) { .kv-grid { grid-template-columns: 1fr; } }
  .kv-box { background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 8px 10px; }
  .kv-box .kl { font-size: 11px; font-weight: 700; color: var(--muted); text-transform: uppercase; }
  .d-list { margin: 4px 0 0 18px; padding: 0; font-size: 13px; }
  .d-list li { margin-bottom: 5px; }
  a { color: var(--blue); }

  /* Mobile Phone Optimization */
  @media (max-width: 720px) {
    header { padding: 15px 14px; }
    header h1 { font-size: 17.5px; }
    header p { font-size: 12px; }
    .wrap { padding: 10px 10px 36px; }
    .panel { padding: 12px 12px; border-radius: 10px; }
    .toggle-btn { display: inline-block; }
    .mob-collapsed { display: none !important; }
    .filters { grid-template-columns: 1fr; }
    .kpis { grid-template-columns: 1fr 1fr; gap: 8px; }
    .kpi { padding: 10px 11px; }
    .kpi .k-val { font-size: 16px; }
    .col-hide-mob { display: none; }
    .mob-meta { display: flex; }
    .score-bar-wrap { min-width: 58px; }
    .bar-bg { display: none; }
    .drawer { padding: 0 14px 40px; }
    .drawer-head h2 { font-size: 17px; }
    input.cmp-chk { width: 18px; height: 18px; }
  }
</style>
</head>
<body>
<header>
  <h1>Jazz Trumpet &amp; Music Composition — College Research Dashboard</h1>
  <p>California Class of 2028 Explorer · 30 Verified Programs · Tap any school for full faculty, outcomes &amp; net-price dossier · Updated __GENERATED_DATE__</p>
</header>

<div class="wrap">
  <!-- Weights & Presets -->
  <div class="panel">
    <div class="panel-title">
      <span>1. Priority Presets &amp; Weights</span>
      <div style="display:flex;gap:6px;align-items:center;">
        <span id="weightSumBadge" class="badge b-green">Total: 100%</span>
        <button class="toggle-btn" id="toggleWeightsBtn" type="button">Sliders ▾</button>
      </div>
    </div>
    <div class="presets" id="presetButtons"></div>
    <div class="sliders mob-collapsed" id="weightSliders"></div>
  </div>

  <!-- Filters -->
  <div class="panel">
    <div class="panel-title" style="margin-bottom:8px;">
      <span>Filters &amp; Search</span>
      <button class="toggle-btn" id="toggleFiltersBtn" type="button">More Filters ▾</button>
    </div>
    <div class="filters">
      <div class="filter-field">
        <label for="qSearch">Search school, city, faculty, or degree</label>
        <input id="qSearch" type="text" placeholder="e.g., SFCM, UCLA, trumpet, WUE..." />
      </div>
      <div class="filter-field mob-filter-extra mob-collapsed">
        <label for="fTrack">Program Track</label>
        <select id="fTrack"><option value="">All Tracks</option></select>
      </div>
      <div class="filter-field mob-filter-extra mob-collapsed">
        <label for="fTier">Admissions Tier</label>
        <select id="fTier"><option value="">All Tiers</option></select>
      </div>
      <div class="filter-field mob-filter-extra mob-collapsed">
        <label for="fRegion">Region</label>
        <select id="fRegion"><option value="">All Regions</option></select>
      </div>
      <div class="filter-field mob-filter-extra mob-collapsed">
        <label for="fScience">Science Minor</label>
        <select id="fScience"><option value="">Any Feasibility</option></select>
      </div>
      <button class="reset-btn mob-filter-extra mob-collapsed" id="resetFiltersBtn">Reset Filters</button>
    </div>
  </div>

  <!-- KPIs -->
  <div class="kpis" id="kpiRow"></div>

  <!-- Main 2-column grid -->
  <div class="main-grid">
    <div class="panel">
      <div class="panel-title">
        <span>2. Ranked Schools (Tap for Dossier)</span>
        <span style="font-size:11.5px;font-weight:500;color:var(--muted);">Check up to 3 to compare</span>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th title="Select up to 3 to compare">Cmp</th>
              <th data-sort="rank">#</th>
              <th data-sort="name">School</th>
              <th data-sort="score">Score</th>
              <th data-sort="tier" class="col-hide-mob">Tier</th>
              <th data-sort="science" class="col-hide-mob">Science</th>
              <th data-sort="coa">COA</th>
              <th data-sort="tuition_type" class="col-hide-mob">CA Cost</th>
            </tr>
          </thead>
          <tbody id="schoolTbody"></tbody>
        </table>
      </div>
    </div>

    <div>
      <div class="panel chart-box">
        <div class="panel-title"><span>3. Score vs. Full Cost of Attendance (COA)</span></div>
        <div class="scatter-legend">
          <span><span class="legend-dot" style="background:#b45309"></span>Conservatory</span>
          <span><span class="legend-dot" style="background:#1d4ed8"></span>University-Conservatory</span>
          <span><span class="legend-dot" style="background:#047857"></span>CA &amp; WUE Public</span>
        </div>
        <svg id="scatterSvg" viewBox="0 0 520 300" style="width:100%;height:auto;display:block;"></svg>
        <div class="tooltip" id="scatterTip"></div>
      </div>

      <div class="panel">
        <div class="panel-title">
          <span>4. Side-by-Side Comparison (Up to 3)</span>
          <button class="reset-btn" id="defaultCmpBtn" style="padding:4px 9px;font-size:11px;">SFCM vs MSM vs UCLA</button>
        </div>
        <div id="compareArea"></div>
      </div>
    </div>
  </div>
</div>

<!-- Dossier Slide-Out Drawer -->
<div class="drawer-backdrop" id="drawerBackdrop">
  <div class="drawer" id="drawerContent"></div>
</div>

<script>
const APP_DATA = __APP_DATA_JSON__;
const DIMS = APP_DATA.dimensions;
const DIM_KEYS = Object.keys(DIMS);
const PRESETS = APP_DATA.presets;
const SCHOOLS = APP_DATA.schools;

let activePreset = APP_DATA.default_preset;
let weights = { ...PRESETS[activePreset].weights };
let sortState = { key: "rank", dir: 1 };
let compareSlugs = ["sfcm", "msm", "ucla"].filter(sl => SCHOOLS.some(s => s.slug === sl));
if (compareSlugs.length === 0) compareSlugs = SCHOOLS.slice(0, 3).map(s => s.slug);

const TRACK_COLORS = {
  "Conservatory": "#b45309",
  "University-Conservatory": "#1d4ed8",
  "CA & WUE Public": "#047857"
};
const CMP_COLORS = ["#0f2544", "#b45309", "#047857"];

function fmtMoney(v) {
  if (v === null || v === undefined || v === "") return "N/A";
  return "$" + Math.round(Number(v)).toLocaleString("en-US");
}
function fmtPct(v) {
  if (v === null || v === undefined || v === "") return "N/A";
  let n = Number(v);
  if (n > 0 && n <= 1) n *= 100;
  return Math.round(n) + "%";
}
function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, c => ({ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }[c]));
}
function tierBadge(t) {
  const l = t.toLowerCase();
  const cls = l.includes("likely") ? "b-green" : (l.includes("far reach") ? "b-rose" : (l.includes("target") && !l.includes("reach") ? "b-blue" : "b-amber"));
  return `<span class="badge ${cls}">${esc(t)}</span>`;
}
function sciBadge(f) {
  const l = f.toLowerCase();
  const cls = l.startsWith("high") ? "b-green" : (l.startsWith("medium") || l.includes("partner") ? "b-blue" : "b-rose");
  return `<span class="badge ${cls}">${esc(f)}</span>`;
}

function computeScore(school) {
  const tot = DIM_KEYS.reduce((a, k) => a + Number(weights[k] || 0), 0);
  if (tot <= 0) return 0;
  const sum = DIM_KEYS.reduce((a, k) => a + Number(school.scores[k] || 0) * Number(weights[k] || 0), 0);
  return Math.round((sum / tot) * 100) / 100;
}

function getRankedSchools() {
  const arr = SCHOOLS.map(s => ({ ...s, live_score: computeScore(s) }));
  arr.sort((a, b) =>
    b.live_score - a.live_score ||
    b.scores.jazz_trumpet_studio - a.scores.jazz_trumpet_studio ||
    b.scores.composition_depth - a.scores.composition_depth ||
    a.name.localeCompare(b.name)
  );
  arr.forEach((s, i) => s.live_rank = i + 1);
  return arr;
}

function initControls() {
  // Presets
  const pWrap = document.getElementById("presetButtons");
  pWrap.innerHTML = Object.entries(PRESETS).map(([k, p]) =>
    `<button class="preset-btn ${k === activePreset ? "active" : ""}" data-preset="${k}" title="${esc(p.description)}">${esc(p.name)}</button>`
  ).join("");
  pWrap.querySelectorAll("button").forEach(btn => {
    btn.addEventListener("click", () => {
      activePreset = btn.dataset.preset;
      weights = { ...PRESETS[activePreset].weights };
      renderSliders();
      renderAll();
    });
  });

  // Filter dropdowns
  const fillSelect = (id, vals) => {
    const el = document.getElementById(id);
    vals.forEach(v => {
      const opt = document.createElement("option");
      opt.value = v; opt.textContent = v;
      el.appendChild(opt);
    });
    el.addEventListener("change", renderAll);
  };
  fillSelect("fTrack", [...new Set(SCHOOLS.map(s => s.track_category))].sort());
  fillSelect("fTier", ["Far Reach", "Reach", "Reach / Target", "Target", "Target / Likely", "Likely / High Value"].filter(t => SCHOOLS.some(s => s.admissions_tier === t)));
  fillSelect("fRegion", [...new Set(SCHOOLS.map(s => s.region))].sort());
  fillSelect("fScience", ["High", "Medium", "Via Partner Consortium", "Limited / None"].filter(f => SCHOOLS.some(s => s.programs.science_minor_feasibility === f)));

  document.getElementById("qSearch").addEventListener("input", renderAll);
  document.getElementById("resetFiltersBtn").addEventListener("click", () => {
    ["qSearch","fTrack","fTier","fRegion","fScience"].forEach(id => document.getElementById(id).value = "");
    renderAll();
  });
  document.getElementById("defaultCmpBtn").addEventListener("click", () => {
    compareSlugs = ["sfcm", "msm", "ucla"].filter(sl => SCHOOLS.some(s => s.slug === sl));
    renderAll();
  });

  // Table sort headers
  document.querySelectorAll("th[data-sort]").forEach(th => {
    th.addEventListener("click", () => {
      const k = th.dataset.sort;
      if (sortState.key === k) sortState.dir *= -1;
      else { sortState.key = k; sortState.dir = k === "score" ? -1 : 1; }
      renderAll();
    });
  });

  // Drawer close
  const bd = document.getElementById("drawerBackdrop");
  bd.addEventListener("click", e => { if (e.target === bd) bd.classList.remove("open"); });
  document.addEventListener("keydown", e => { if (e.key === "Escape") bd.classList.remove("open"); });

  // Mobile collapsible toggles
  const tw = document.getElementById("toggleWeightsBtn");
  const ws = document.getElementById("weightSliders");
  tw.addEventListener("click", () => {
    const collapsed = ws.classList.toggle("mob-collapsed");
    tw.textContent = collapsed ? "Sliders ▾" : "Sliders ▴";
  });
  const tf = document.getElementById("toggleFiltersBtn");
  tf.addEventListener("click", () => {
    const extras = document.querySelectorAll(".mob-filter-extra");
    let collapsed = true;
    extras.forEach(el => { collapsed = el.classList.toggle("mob-collapsed"); });
    tf.textContent = collapsed ? "More Filters ▾" : "Hide Filters ▴";
  });

  renderSliders();
}

function renderSliders() {
  document.querySelectorAll("#presetButtons button").forEach(b => {
    b.classList.toggle("active", b.dataset.preset === activePreset);
  });
  const tot = DIM_KEYS.reduce((a, k) => a + Number(weights[k] || 0), 0);
  const badge = document.getElementById("weightSumBadge");
  badge.textContent = `Weight Sum: ${tot}% (auto-normalized)`;
  badge.className = "badge " + (tot === 100 ? "b-green" : "b-amber");

  const wrap = document.getElementById("weightSliders");
  wrap.innerHTML = DIM_KEYS.map(k => {
    const eff = tot > 0 ? Math.round((weights[k] / tot) * 100) : 0;
    return `
      <div class="slider-box">
        <label><span>${esc(DIMS[k].short_label)}</span><span class="pct">${weights[k]}% (eff ${eff}%)</span></label>
        <input type="range" min="0" max="50" step="1" value="${weights[k]}" data-dim="${k}" />
      </div>`;
  }).join("");
  wrap.querySelectorAll("input[type=range]").forEach(inp => {
    inp.addEventListener("input", () => {
      activePreset = "";
      weights[inp.dataset.dim] = Number(inp.value);
      renderSliders();
      renderAll();
    });
  });
}

function getFiltered(ranked) {
  const q = document.getElementById("qSearch").value.trim().toLowerCase();
  const track = document.getElementById("fTrack").value;
  const tier = document.getElementById("fTier").value;
  const region = document.getElementById("fRegion").value;
  const sci = document.getElementById("fScience").value;

  return ranked.filter(s => {
    if (track && s.track_category !== track) return false;
    if (tier && s.admissions_tier !== tier) return false;
    if (region && s.region !== region) return false;
    if (sci && s.programs.science_minor_feasibility !== sci) return false;
    if (q) {
      const facNames = [
        ...(s.faculty.jazz_trumpet || []).map(f => f.name),
        ...(s.faculty.composition_arranging || []).map(f => f.name)
      ].join(" ");
      const hay = [
        s.name, s.short_name, s.city, s.state, s.region, s.track_category, s.admissions_tier,
        s.programs.primary_jazz_degree, s.programs.primary_comp_degree, s.programs.recommended_path,
        s.financials.tuition_type, s.financials.ca_value_notes, facNames
      ].join(" ").toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
}

function renderKPIs(filtered) {
  const top = filtered[0];
  const coas = filtered.map(s => s.financials.est_coa_sticker).filter(v => typeof v === "number").sort((a,b) => a - b);
  const medCoa = coas.length ? coas[Math.floor(coas.length / 2)] : null;
  const highSci = filtered.filter(s => s.programs.science_minor_feasibility === "High").length;
  const caWue = filtered.filter(s => ["CA In-State", "WUE Eligible"].includes(s.financials.tuition_type)).length;

  document.getElementById("kpiRow").innerHTML = `
    <div class="kpi"><div class="k-label">Schools Shown</div><div class="k-val">${filtered.length} / ${SCHOOLS.length}</div><div class="k-sub">${caWue} CA In-State or WUE Eligible</div></div>
    <div class="kpi"><div class="k-label">#1 Under Active Weights</div><div class="k-val">${top ? esc(top.short_name) : "—"}</div><div class="k-sub">${top ? `Score ${top.live_score.toFixed(2)} · ${esc(top.admissions_tier)}` : "Adjust filters"}</div></div>
    <div class="kpi"><div class="k-label">Median Sticker COA</div><div class="k-val">${fmtMoney(medCoa)}</div><div class="k-sub">Before merit/need aid &amp; Cal Grant</div></div>
    <div class="kpi"><div class="k-label">High Science-Minor Fit</div><div class="k-val">${highSci} schools</div><div class="k-sub">Full university STEM departments</div></div>
  `;
}

function renderTable(filtered) {
  const rows = [...filtered];
  const { key, dir } = sortState;
  rows.sort((a, b) => {
    if (key === "rank") return (a.live_rank - b.live_rank) * dir;
    if (key === "score") return (a.live_score - b.live_score) * dir;
    if (key === "name") return a.short_name.localeCompare(b.short_name) * dir;
    if (key === "tier") return a.admissions_tier.localeCompare(b.admissions_tier) * dir;
    if (key === "science") return a.programs.science_minor_feasibility.localeCompare(b.programs.science_minor_feasibility) * dir;
    if (key === "coa") return ((a.financials.est_coa_sticker || 999999) - (b.financials.est_coa_sticker || 999999)) * dir;
    if (key === "tuition_type") return a.financials.tuition_type.localeCompare(b.financials.tuition_type) * dir;
    return 0;
  });

  const tbody = document.getElementById("schoolTbody");
  tbody.innerHTML = rows.map(s => {
    const checked = compareSlugs.includes(s.slug) ? "checked" : "";
    const pct = Math.min(100, Math.round((s.live_score / 5) * 100));
    const caBadge = ["CA In-State", "WUE Eligible"].includes(s.financials.tuition_type) ? "b-green" : "b-purple";
    return `
      <tr>
        <td><input type="checkbox" class="cmp-chk" data-slug="${s.slug}" ${checked} /></td>
        <td><span class="rank-pill ${s.live_rank <= 3 ? "top3" : ""}">${s.live_rank}</span></td>
        <td>
          <button class="school-btn" data-open="${s.slug}">${esc(s.short_name)}</button>
          <div class="sub-loc">${esc(s.city)}, ${esc(s.state)} · ${esc(s.track_category)}</div>
          <div class="mob-meta">${tierBadge(s.admissions_tier)} ${sciBadge("Sci: " + s.programs.science_minor_feasibility)} <span class="badge ${caBadge}">${esc(s.financials.tuition_type)}</span></div>
        </td>
        <td>
          <div class="score-bar-wrap">
            <span class="score-num">${s.live_score.toFixed(2)}</span>
            <div class="bar-bg"><div class="bar-fill" style="width:${pct}%"></div></div>
          </div>
        </td>
        <td class="col-hide-mob">${tierBadge(s.admissions_tier)}</td>
        <td class="col-hide-mob">${sciBadge(s.programs.science_minor_feasibility)}</td>
        <td style="font-variant-numeric:tabular-nums;font-weight:600;">${fmtMoney(s.financials.est_coa_sticker)}</td>
        <td class="col-hide-mob"><span class="badge ${caBadge}">${esc(s.financials.tuition_type)}</span></td>
      </tr>`;
  }).join("");

  tbody.querySelectorAll("button[data-open]").forEach(btn => {
    btn.addEventListener("click", () => openDossier(btn.dataset.open));
  });
  tbody.querySelectorAll("input.cmp-chk").forEach(chk => {
    chk.addEventListener("change", () => {
      const slug = chk.dataset.slug;
      if (chk.checked) {
        if (!compareSlugs.includes(slug)) {
          if (compareSlugs.length >= 3) compareSlugs.shift();
          compareSlugs.push(slug);
        }
      } else {
        compareSlugs = compareSlugs.filter(x => x !== slug);
      }
      renderAll();
    });
  });
}

function renderScatter(filtered) {
  const svg = document.getElementById("scatterSvg");
  const tip = document.getElementById("scatterTip");
  const W = 520, H = 300, padL = 48, padR = 20, padT = 18, padB = 38;
  const minX = 20000, maxX = 100000, minY = 2.5, maxY = 5.0;
  const sx = v => padL + ((Math.max(minX, Math.min(maxX, v)) - minX) / (maxX - minX)) * (W - padL - padR);
  const sy = v => H - padB - ((Math.max(minY, Math.min(maxY, v)) - minY) / (maxY - minY)) * (H - padT - padB);

  let html = "";
  // Grid lines
  for (let y = 2.5; y <= 5.01; y += 0.5) {
    const py = sy(y);
    html += `<line x1="${padL}" y1="${py}" x2="${W-padR}" y2="${py}" stroke="#e2e8f0" stroke-width="1"/>`;
    html += `<text x="${padL-7}" y="${py+4}" text-anchor="end" font-size="10" fill="#64748b">${y.toFixed(1)}</text>`;
  }
  for (let x = 20000; x <= 100000; x += 20000) {
    const px = sx(x);
    html += `<line x1="${px}" y1="${padT}" x2="${px}" y2="${H-padB}" stroke="#e2e8f0" stroke-width="1"/>`;
    html += `<text x="${px}" y="${H-padB+15}" text-anchor="middle" font-size="10" fill="#64748b">$${x/1000}k</text>`;
  }
  html += `<text x="${(padL+W-padR)/2}" y="${H-6}" text-anchor="middle" font-size="11" font-weight="600" fill="#334155">Est. Annual Full Cost of Attendance (Sticker COA) ← Lower Cost Better</text>`;
  html += `<text x="14" y="${(padT+H-padB)/2}" transform="rotate(-90 14 ${(padT+H-padB)/2})" text-anchor="middle" font-size="11" font-weight="600" fill="#334155">Weighted Score</text>`;

  filtered.forEach(s => {
    const coa = s.financials.est_coa_sticker || 55000;
    const cx = sx(coa), cy = sy(s.live_score);
    const col = TRACK_COLORS[s.track_category] || "#475569";
    const isCmp = compareSlugs.includes(s.slug);
    html += `<circle cx="${cx}" cy="${cy}" r="${isCmp ? 7.5 : 5.8}" fill="${col}" fill-opacity="0.86" stroke="${isCmp ? "#0f172a" : "#fff"}" stroke-width="${isCmp ? 2.2 : 1.4}" style="cursor:pointer" data-dot="${s.slug}"/>`;
    if (s.live_rank <= 5 || isCmp) {
      html += `<text x="${cx+8}" y="${cy+3}" font-size="9.5" font-weight="600" fill="#1e293b">${esc(s.short_name)}</text>`;
    }
  });
  svg.innerHTML = html;

  svg.querySelectorAll("circle[data-dot]").forEach(dot => {
    const s = filtered.find(x => x.slug === dot.dataset.dot);
    dot.addEventListener("mouseenter", e => {
      tip.style.display = "block";
      tip.innerHTML = `<strong>#${s.live_rank} ${esc(s.short_name)}</strong><br/>Score: <strong>${s.live_score.toFixed(2)}</strong> · ${esc(s.admissions_tier)}<br/>COA: ${fmtMoney(s.financials.est_coa_sticker)} (${esc(s.financials.tuition_type)})<br/>Science Minor: ${esc(s.programs.science_minor_feasibility)}`;
    });
    dot.addEventListener("mousemove", e => {
      const rect = svg.parentElement.getBoundingClientRect();
      tip.style.left = Math.min(rect.width - 230, Math.max(8, e.clientX - rect.left + 12)) + "px";
      tip.style.top = Math.max(8, e.clientY - rect.top - 10) + "px";
    });
    dot.addEventListener("mouseleave", () => { tip.style.display = "none"; });
    dot.addEventListener("click", () => openDossier(s.slug));
  });
}

function renderCompare(ranked) {
  const area = document.getElementById("compareArea");
  const picked = compareSlugs.map(sl => ranked.find(s => s.slug === sl)).filter(Boolean);
  if (!picked.length) {
    area.innerHTML = `<p style="font-size:12.5px;color:var(--muted);">Check 1–3 schools in the table on the left to compare them side by side.</p>`;
    return;
  }
  const cards = picked.map((s, i) => `
    <div class="cmp-card" style="border-top:3px solid ${CMP_COLORS[i % CMP_COLORS.length]}">
      <h4>#${s.live_rank} ${esc(s.short_name)}</h4>
      <div><strong>${s.live_score.toFixed(2)}</strong> / 5.00 · ${esc(s.admissions_tier)}</div>
      <div style="margin-top:4px;color:var(--muted);">COA: <strong>${fmtMoney(s.financials.est_coa_sticker)}</strong> (${esc(s.financials.tuition_type)})</div>
      <div style="margin-top:3px;">Science: ${sciBadge(s.programs.science_minor_feasibility)}</div>
    </div>`).join("");

  const dimsHtml = DIM_KEYS.map(k => {
    const bars = picked.map((s, i) => {
      const val = s.scores[k];
      const pct = (val / 5) * 100;
      return `
        <div class="cmp-row">
          <span class="cmp-name" title="${esc(s.short_name)}">${esc(s.short_name)}</span>
          <div class="bar-bg"><div style="height:100%;width:${pct}%;background:${CMP_COLORS[i % CMP_COLORS.length]};border-radius:999px;"></div></div>
          <span style="width:24px;text-align:right;font-weight:700;">${val.toFixed(1)}</span>
        </div>`;
    }).join("");
    return `<div class="cmp-dim"><div class="cmp-dim-label">${esc(DIMS[k].short_label)}</div><div class="cmp-bars">${bars}</div></div>`;
  }).join("");

  area.innerHTML = `<div class="cmp-grid">${cards}</div>${dimsHtml}`;
}

function openDossier(slug) {
  const ranked = getRankedSchools();
  const s = ranked.find(x => x.slug === slug);
  if (!s) return;
  const sc = s.scorecard || {};
  const facHtml = (arr) => (arr || []).map(f =>
    `<li><strong>${esc(f.name)}</strong> (${esc(f.role)})${f.url ? ` — <a href="${esc(f.url)}" target="_blank" rel="noopener">Faculty Bio ↗</a>` : ""}</li>`
  ).join("");

  const scoreRows = DIM_KEYS.map(k => `
    <tr>
      <td><strong>${esc(DIMS[k].short_label)}</strong></td>
      <td style="text-align:center;font-weight:800;">${s.scores[k].toFixed(1)}</td>
      <td>${esc(s.score_rationales[k])}</td>
    </tr>`).join("");

  const srcRows = (s.sources || []).map(src =>
    `<li><span class="badge b-blue">${esc(src.category)}</span> <a href="${esc(src.url)}" target="_blank" rel="noopener">${esc(src.label)} ↗</a> <span style="color:var(--muted);font-size:11px;">(${esc(src.verified_date)})</span></li>`
  ).join("");

  document.getElementById("drawerContent").innerHTML = `
    <div class="drawer-head">
      <div>
        <h2>${esc(s.name)}</h2>
        <div style="font-size:13px;color:var(--muted);">${esc(s.city)}, ${esc(s.state)} · ${esc(s.institution_type)} · Rank <strong>#${s.live_rank}</strong> (Score <strong>${s.live_score.toFixed(2)}</strong>)</div>
        <div style="margin-top:7px;display:flex;gap:6px;flex-wrap:wrap;">
          ${tierBadge(s.admissions_tier)} ${sciBadge("Science: " + s.programs.science_minor_feasibility)}
          <span class="badge b-purple">${esc(s.financials.tuition_type)}</span>
          <a href="${esc(s.website)}" target="_blank" rel="noopener" style="font-size:12px;font-weight:600;margin-left:4px;">Official Site ↗</a>
        </div>
      </div>
      <button class="close-btn" id="closeDrawerBtn">Close ✕</button>
    </div>

    <div class="d-section">
      <h3>Degree &amp; Track Fit</h3>
      <div class="kv-grid">
        <div class="kv-box"><div class="kl">Jazz Degree</div>${esc(s.programs.primary_jazz_degree)}</div>
        <div class="kv-box"><div class="kl">Composition Degree</div>${esc(s.programs.primary_comp_degree)}</div>
        <div class="kv-box"><div class="kl">Recommended Path</div>${esc(s.programs.recommended_path)}</div>
        <div class="kv-box"><div class="kl">Science Minor / Dual Degree</div>${esc(s.programs.science_minor_details)}</div>
      </div>
      <p style="font-size:12.5px;margin:8px 0 0;color:var(--muted);"><strong>Classical vs. Jazz Nuance:</strong> ${esc(s.programs.classical_vs_jazz_note)}</p>
    </div>

    <div class="d-section">
      <h3>Key Faculty (Trial Lesson Targets)</h3>
      <div style="font-size:12.5px;"><strong>Jazz Trumpet:</strong><ul class="d-list">${facHtml(s.faculty.jazz_trumpet)}</ul></div>
      <div style="font-size:12.5px;margin-top:8px;"><strong>Composition / Arranging:</strong><ul class="d-list">${facHtml(s.faculty.composition_arranging)}</ul></div>
    </div>

    <div class="d-section">
      <h3>Class of 2028 Admissions &amp; Audition Specs</h3>
      <div class="kv-grid">
        <div class="kv-box"><div class="kl">Portal &amp; Main Deadline</div>${esc(s.admissions_2028.application_portal)}<br/><strong>${esc(s.admissions_2028.main_deadline)}</strong> (EA/ED: ${esc(s.admissions_2028.ea_ed_deadline)})</div>
        <div class="kv-box"><div class="kl">Prescreening &amp; Window</div>${esc(s.admissions_2028.prescreening_required)}<br/>${esc(s.admissions_2028.audition_window)}</div>
        <div class="kv-box"><div class="kl">Trumpet Audition</div>${esc(s.admissions_2028.trumpet_audition_notes)}</div>
        <div class="kv-box"><div class="kl">Composition Portfolio</div>${esc(s.admissions_2028.composition_portfolio_notes)}</div>
      </div>
    </div>

    <div class="d-section">
      <h3>Recent Success Outcomes &amp; College Scorecard</h3>
      <ul class="d-list">${(s.outcomes.recent_highlights || []).map(h => `<li>${esc(h)}</li>`).join("")}</ul>
      <p style="font-size:12.5px;margin:8px 0;"><strong>Ecosystem:</strong> ${esc(s.outcomes.career_ecosystem)}</p>
      <div class="kv-grid">
        <div class="kv-box"><div class="kl">Overall Grad Rate</div><strong>${fmtPct(sc.grad_rate_pct)}</strong></div>
        <div class="kv-box"><div class="kl">Scorecard Avg Net Price</div><strong>${fmtMoney(sc.avg_net_price_usd)}</strong></div>
        <div class="kv-box"><div class="kl">Music Median Debt (CIP 5009)</div><strong>${fmtMoney(sc.music_median_debt_usd)}</strong></div>
        <div class="kv-box"><div class="kl">Music 4-Yr Earnings (CIP 5009)</div><strong>${fmtMoney(sc.music_earnings_4yr_usd)}</strong></div>
      </div>
      ${sc.scorecard_url ? `<p style="font-size:12px;margin:6px 0 0;"><a href="${esc(sc.scorecard_url)}" target="_blank" rel="noopener">View Federal College Scorecard Profile ↗</a></p>` : ""}
    </div>

    <div class="d-section">
      <h3>Cost, Financial Aid &amp; California Value</h3>
      <div class="kv-grid">
        <div class="kv-box"><div class="kl">Est. Tuition / Full COA</div>${fmtMoney(s.financials.est_tuition_sticker)} tuition · <strong>${fmtMoney(s.financials.est_coa_sticker)} COA</strong></div>
        <div class="kv-box"><div class="kl">Aid Model &amp; Forms</div>${esc(s.financials.aid_model)} (${esc(s.financials.aid_forms)})</div>
      </div>
      <p style="font-size:12.5px;margin:8px 0;"><strong>CA Value Notes:</strong> ${esc(s.financials.ca_value_notes)}</p>
      <a href="${esc(s.financials.net_price_calculator_url)}" target="_blank" rel="noopener" style="font-size:13px;font-weight:700;">Run Official Net Price Calculator ↗</a>
    </div>

    <div class="d-section">
      <h3>Dimension Score Rationales</h3>
      <table><thead><tr><th>Dimension</th><th>Score</th><th>Rationale</th></tr></thead><tbody>${scoreRows}</tbody></table>
    </div>

    <div class="d-section">
      <h3>Pros &amp; Watchouts</h3>
      <div class="kv-grid">
        <div class="kv-box"><div class="kl" style="color:var(--green);">Key Pros</div><ul class="d-list">${(s.pros || []).map(p => `<li>${esc(p)}</li>`).join("")}</ul></div>
        <div class="kv-box"><div class="kl" style="color:var(--rose);">Watchouts</div><ul class="d-list">${(s.watchouts || []).map(w => `<li>${esc(w)}</li>`).join("")}</ul></div>
      </div>
    </div>

    <div class="d-section">
      <h3>Verified Sources (${(s.sources || []).length})</h3>
      <ul class="d-list">${srcRows}</ul>
    </div>
  `;
  document.getElementById("closeDrawerBtn").addEventListener("click", () => {
    document.getElementById("drawerBackdrop").classList.remove("open");
  });
  document.getElementById("drawerBackdrop").classList.add("open");
}

function renderAll() {
  const ranked = getRankedSchools();
  const filtered = getFiltered(ranked);
  renderKPIs(filtered);
  renderTable(filtered);
  renderScatter(filtered);
  renderCompare(ranked);
}

initControls();
renderAll();
</script>
</body>
</html>
"""


def build_dashboard() -> Path:
    weights_cfg = load_weights_config()
    schools = load_all_schools(validate=True)
    default_weights = weights_cfg["presets"][weights_cfg["default_preset"]]["weights"]
    ranked = rank_schools(schools, default_weights)

    payload = {
        "default_preset": weights_cfg["default_preset"],
        "dimensions": {k: weights_cfg["dimensions"][k] for k in DIMENSION_KEYS},
        "presets": weights_cfg["presets"],
        "schools": ranked,
    }
    json_str = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    html = HTML_TEMPLATE.replace("__GENERATED_DATE__", dt.date.today().isoformat()).replace(
        "__APP_DATA_JSON__", json_str
    )

    DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
    out_path = DASHBOARD_DIR / "index.html"
    out_path.write_text(html, encoding="utf-8")

    # Root redirect + .nojekyll so GitHub Pages opens directly into the dashboard
    repo_root = DASHBOARD_DIR.parent
    redirect_html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta http-equiv="refresh" content="0; url=./dashboard/" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Jazz Trumpet &amp; Music Composition — College Research Hub</title>
<script>window.location.replace("./dashboard/");</script>
</head>
<body style="font-family:system-ui,sans-serif;padding:32px;text-align:center;">
  <p>Opening the College Research Dashboard… <a href="./dashboard/">Tap here if not redirected</a>.</p>
</body>
</html>
"""
    (repo_root / "index.html").write_text(redirect_html, encoding="utf-8")
    (repo_root / ".nojekyll").write_text("", encoding="utf-8")

    print(f"Wrote interactive HTML dashboard: {out_path} ({len(ranked)} schools embedded).")
    return out_path


if __name__ == "__main__":
    build_dashboard()

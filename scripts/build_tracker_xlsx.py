"""Generate the enhanced 6-tab Excel workbook built off the original application tracker.

Output: outputs/Music_College_Application_Tracker_2028.xlsx
Tabs:
  1. School Overview
  2. Weighted Rankings (live SUMPRODUCT & RANK formulas with editable weights)
  3. Master Checklist (2028)
  4. Financial Aid & ROI (with Spring 2028 4-Year Net Cost Offer Comparator formulas)
  5. Faculty & Trial Lessons
  6. Audition & Portfolio Matrix
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (
    DIMENSION_KEYS,
    OUTPUTS_DIR,
    load_all_schools,
    load_timeline_config,
    load_weights_config,
    rank_schools,
)

# Palette — clean editorial navy/slate/amber/emerald
NAVY = "1B365D"
SLATE_HEADER = "2C4A73"
SUBHEADER_BG = "E8EEF5"
ZEBRA_BG = "F7F9FC"
WHITE = "FFFFFF"
GOLD_BG = "FFF7DF"
GREEN_BG = "E6F4EA"
BLUE_BG = "E8F0FE"
AMBER_BG = "FEF3C7"
ROSE_BG = "FCE8E6"
BORDER_COLOR = "CBD5E1"

THIN_SIDE = Side(style="thin", color=BORDER_COLOR)
MED_NAVY = Side(style="medium", color=NAVY)
CELL_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)

FONT_TITLE = Font(name="Calibri", size=14, bold=True, color=WHITE)
FONT_SUBTITLE = Font(name="Calibri", size=10, italic=True, color="334155")
FONT_HEADER = Font(name="Calibri", size=10, bold=True, color=WHITE)
FONT_BOLD = Font(name="Calibri", size=10, bold=True, color="0F172A")
FONT_BODY = Font(name="Calibri", size=10, color="1E293B")
FONT_LINK = Font(name="Calibri", size=10, color="1D4ED8", underline="single")
FONT_NOTE = Font(name="Calibri", size=9.5, italic=True, color="7C2D12")

FILL_TITLE = PatternFill("solid", fgColor=NAVY)
FILL_HEADER = PatternFill("solid", fgColor=SLATE_HEADER)
FILL_SUB = PatternFill("solid", fgColor=SUBHEADER_BG)
FILL_ZEBRA = PatternFill("solid", fgColor=ZEBRA_BG)
FILL_WHITE = PatternFill("solid", fgColor=WHITE)
FILL_GOLD = PatternFill("solid", fgColor=GOLD_BG)
FILL_GREEN = PatternFill("solid", fgColor=GREEN_BG)
FILL_BLUE = PatternFill("solid", fgColor=BLUE_BG)
FILL_AMBER = PatternFill("solid", fgColor=AMBER_BG)
FILL_ROSE = PatternFill("solid", fgColor=ROSE_BG)


def style_title_banner(ws, max_col: int, title: str, subtitle: str) -> None:
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    c1 = ws.cell(1, 1, title)
    c1.font = FONT_TITLE
    c1.fill = FILL_TITLE
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 30

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    c2 = ws.cell(2, 1, subtitle)
    c2.font = FONT_SUBTITLE
    c2.fill = FILL_SUB
    c2.alignment = Alignment(horizontal="left", vertical="center", indent=1, wrap_text=True)
    ws.row_dimensions[2].height = 22


def style_header_row(ws, row_idx: int, headers: list[str]) -> None:
    ws.row_dimensions[row_idx].height = 28
    for col_idx, text in enumerate(headers, start=1):
        cell = ws.cell(row_idx, col_idx, text)
        cell.font = FONT_HEADER
        cell.fill = FILL_HEADER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = CELL_BORDER


def set_col_widths(ws, widths: list[float]) -> None:
    for idx, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w


def tier_fill(tier: str) -> PatternFill:
    t = tier.lower()
    if "likely" in t:
        return FILL_GREEN
    if "target" in t and "reach" not in t:
        return FILL_BLUE
    if "far reach" in t:
        return FILL_ROSE
    return FILL_AMBER


def science_fill(feas: str) -> PatternFill:
    f = feas.lower()
    if f.startswith("high"):
        return FILL_GREEN
    if f.startswith("medium") or "partner" in f:
        return FILL_BLUE
    return FILL_ROSE


def build_weighted_rankings_sheet(wb: openpyxl.Workbook, ranked: list[dict[str, Any]], weights_cfg: dict[str, Any]) -> None:
    ws = wb.create_sheet("Weighted Rankings")
    ws.views.sheetView[0].showGridLines = True

    default_weights = weights_cfg["presets"][weights_cfg["default_preset"]]["weights"]
    headers = [
        "Live Rank",
        "School",
        "State",
        "Track",
        "Tier",
        "Trumpet Studio",
        "Composition",
        "Play+Write Synergy",
        "Science Minor",
        "Outcomes & Network",
        "CA Value / ROI",
        "Weighted Score",
        "Est. COA",
        "Science Minor Feasibility",
    ]
    style_title_banner(
        ws,
        len(headers),
        "Weighted Program Rankings — Editable Model (Class of 2028)",
        "Edit the yellow weight cells in Row 4 (must total 100%) to dynamically recalculate every school's Weighted Score & Live Rank.",
    )

    # Row 3: Weight labels; Row 4: Editable weights
    ws.cell(3, 2, "EDITABLE WEIGHTS →").font = FONT_BOLD
    ws.cell(4, 2, "Active Weight (%)").font = FONT_BOLD
    ws.cell(4, 2).fill = FILL_GOLD
    ws.cell(4, 2).border = CELL_BORDER

    weight_cols = [6, 7, 8, 9, 10, 11]  # F..K
    for col_idx, dkey in zip(weight_cols, DIMENSION_KEYS):
        lbl = ws.cell(3, col_idx, weights_cfg["dimensions"][dkey]["short_label"])
        lbl.font = FONT_BOLD
        lbl.alignment = Alignment(horizontal="center", vertical="center")
        lbl.fill = FILL_SUB
        lbl.border = CELL_BORDER

        wcell = ws.cell(4, col_idx, default_weights[dkey] / 100.0)
        wcell.font = FONT_BOLD
        wcell.fill = FILL_GOLD
        wcell.number_format = "0%"
        wcell.alignment = Alignment(horizontal="center", vertical="center")
        wcell.border = CELL_BORDER

    tot_lbl = ws.cell(3, 12, "Total Weight")
    tot_lbl.font = FONT_BOLD
    tot_lbl.fill = FILL_SUB
    tot_lbl.alignment = Alignment(horizontal="center", vertical="center")
    tot_lbl.border = CELL_BORDER

    tot_cell = ws.cell(4, 12, "=SUM(F4:K4)")
    tot_cell.font = FONT_BOLD
    tot_cell.fill = FILL_GREEN
    tot_cell.number_format = "0%"
    tot_cell.alignment = Alignment(horizontal="center", vertical="center")
    tot_cell.border = CELL_BORDER

    ws.row_dimensions[3].height = 20
    ws.row_dimensions[4].height = 22
    ws.row_dimensions[5].height = 8

    header_row = 6
    style_header_row(ws, header_row, headers)
    ws.freeze_panes = "C7"
    ws.auto_filter.ref = f"A6:{get_column_letter(len(headers))}{6 + len(ranked)}"

    first_data = 7
    last_data = first_data + len(ranked) - 1
    for idx, s in enumerate(ranked):
        r = first_data + idx
        row_fill = FILL_ZEBRA if idx % 2 == 1 else FILL_WHITE
        ws.row_dimensions[r].height = 22

        c_rank = ws.cell(r, 1, f"=RANK(L{r},$L${first_data}:$L${last_data})")
        c_name = ws.cell(r, 2, s["short_name"])
        c_state = ws.cell(r, 3, s["state"])
        c_track = ws.cell(r, 4, s["track_category"])
        c_tier = ws.cell(r, 5, s["admissions_tier"])

        sc = s["scores"]
        for col_idx, dkey in zip(weight_cols, DIMENSION_KEYS):
            cell = ws.cell(r, col_idx, float(sc[dkey]))
            cell.number_format = "0.0"
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.font = FONT_BODY
            cell.fill = row_fill
            cell.border = CELL_BORDER

        c_wscore = ws.cell(r, 12, f"=SUMPRODUCT($F$4:$K$4,F{r}:K{r})/SUM($F$4:$K$4)")
        c_coa = ws.cell(r, 13, s["financials"].get("est_coa_sticker"))
        c_sci = ws.cell(r, 14, s["programs"]["science_minor_feasibility"])

        for col_idx, cell in [
            (1, c_rank),
            (2, c_name),
            (3, c_state),
            (4, c_track),
            (5, c_tier),
            (12, c_wscore),
            (13, c_coa),
            (14, c_sci),
        ]:
            cell.border = CELL_BORDER
            cell.fill = row_fill
            cell.font = FONT_BOLD if col_idx in (1, 2, 12) else FONT_BODY
            cell.alignment = Alignment(
                horizontal="left" if col_idx in (2, 4) else "center",
                vertical="center",
            )

        c_tier.fill = tier_fill(s["admissions_tier"])
        c_sci.fill = science_fill(s["programs"]["science_minor_feasibility"])
        c_wscore.number_format = "0.00"
        c_wscore.fill = FILL_GOLD
        if c_coa.value is not None:
            c_coa.number_format = "$#,##0"

    set_col_widths(ws, [10, 26, 7, 22, 18, 13, 13, 15, 13, 15, 13, 14, 13, 21])


def build_dropdown_lists_sheet(wb: openpyxl.Workbook, ranked: list[dict[str, Any]]) -> dict[str, str]:
    """Create a hidden sheet holding standardized chronologically sortable dropdown options.

    Using a sheet range for DataValidation avoids Excel's 255-char inline formula limit
    and imports cleanly into Google Sheets as native Dropdown chips.
    """
    ws = wb.create_sheet("_DropdownLists")
    ws.sheet_state = "hidden"

    ea_dates = sorted(
        {
            "Yes — 2027-10-15",
            "Yes — 2027-11-01",
            "Yes — 2027-11-15",
            "Yes — 2027-12-01",
            "Yes — 2028-01-01",
            "Yes — 2028-01-05",
            *(
                s["admissions_2028"]["ea_ed_dropdown"]
                for s in ranked
                if s["admissions_2028"].get("ea_ed_dropdown", "No") != "No"
            ),
        }
    )
    ea_options = ["No"] + ea_dates

    def date_options(field: str) -> list[str]:
        dates = sorted(
            {
                s["admissions_2028"][field]
                for s in ranked
                if s["admissions_2028"].get(field, "None") not in ("None", "", None)
            }
        )
        return ["None"] + dates

    lists = [
        ("ea_ed", "EA / ED Options", ea_options),
        ("priority_early", "Priority / Early Options", date_options("priority_early_deadline")),
        ("regular_decision", "Regular Decision Options", date_options("regular_decision_deadline")),
        ("other_prescreen", "Other / Prescreen / Portfolio Options", date_options("other_prescreen_portfolio_deadline")),
    ]

    refs: dict[str, str] = {}
    for col_idx, (key, header, opts) in enumerate(lists, start=1):
        col_letter = get_column_letter(col_idx)
        ws.cell(1, col_idx, header).font = FONT_BOLD
        for row_idx, val in enumerate(opts, start=2):
            c = ws.cell(row_idx, col_idx, val)
            c.number_format = "@"  # force plain text so YYYY-MM-DD stays consistent
        refs[key] = f"='_DropdownLists'!${col_letter}$2:${col_letter}${1 + len(opts)}"
        ws.column_dimensions[col_letter].width = 24

    return refs


def build_school_overview_sheet(
    wb: openpyxl.Workbook,
    ranked: list[dict[str, Any]],
    dv_refs: dict[str, str],
) -> None:
    ws = wb.active
    ws.title = "School Overview"
    ws.views.sheetView[0].showGridLines = True

    headers = [
        "Rank",
        "Score",
        "School",
        "Location",
        "Track",
        "Tier",
        "Recommended Degree(s)",
        "Science Minor?",
        "EA / ED",
        "EA / ED Notes",
        "Priority / Early Deadline",
        "Regular Decision Deadline",
        "Other / Prescreen / Portfolio Deadline",
        "Deadline Notes",
        "Prescreening",
        "Audition Window",
        "Financial Aid & CA Highlights",
        "Applied",
        "Portfolio / Prescreen",
        "Audition Done",
        "Aid Filed",
        "Status",
    ]
    style_title_banner(
        ws,
        len(headers),
        "Jazz Trumpet & Music Composition Application Tracker — Class of 2028 (30 Schools)",
        "Rank & Score link live to Weighted Rankings. Standardized YYYY-MM-DD dropdowns in Cols I & K–M sort chronologically in Excel and import as Google Sheets Dropdown chips.",
    )
    style_header_row(ws, 3, headers)
    ws.freeze_panes = "D4"

    last_row = 3 + len(ranked)
    ws.auto_filter.ref = f"A3:{get_column_letter(len(headers))}{last_row}"

    # Attach range-backed list dropdowns (convert to native Google Sheets Dropdown chips on import)
    dropdown_specs = [
        ("I", dv_refs["ea_ed"], "EA / ED", "Select 'No' or 'Yes — YYYY-MM-DD'"),
        ("K", dv_refs["priority_early"], "Priority / Early Deadline", "Select 'None' or 'YYYY-MM-DD'"),
        ("L", dv_refs["regular_decision"], "Regular Decision Deadline", "Select 'None' or 'YYYY-MM-DD'"),
        ("M", dv_refs["other_prescreen"], "Other / Prescreen / Portfolio", "Select 'None' or 'YYYY-MM-DD'"),
    ]
    for col_letter, formula_ref, prompt_title, prompt_msg in dropdown_specs:
        dv = DataValidation(type="list", formula1=formula_ref, allow_blank=False)
        dv.promptTitle = prompt_title
        dv.prompt = prompt_msg
        dv.errorTitle = "Invalid Deadline Option"
        dv.error = f"Please select a standardized option from the dropdown ({prompt_msg})."
        ws.add_data_validation(dv)
        dv.add(f"{col_letter}4:{col_letter}{last_row}")

    center_cols = {1, 2, 4, 6, 8, 9, 11, 12, 13, 15, 16, 18, 19, 20, 21, 22}
    for idx, s in enumerate(ranked):
        r = 4 + idx
        wr_row = 7 + idx  # matching row in Weighted Rankings
        row_fill = FILL_ZEBRA if idx % 2 == 1 else FILL_WHITE
        ws.row_dimensions[r].height = 50

        prog = s["programs"]
        adm = s["admissions_2028"]
        fin = s["financials"]

        ea_val = adm["ea_ed_dropdown"]
        prio_val = adm["priority_early_deadline"]
        rd_val = adm["regular_decision_deadline"]
        other_val = adm["other_prescreen_portfolio_deadline"]

        vals = [
            f"='Weighted Rankings'!A{wr_row}",
            f"='Weighted Rankings'!L{wr_row}",
            s["name"],
            f"{s['city']}, {s['state']}",
            s["track_category"],
            s["admissions_tier"],
            f"Jazz: {prog['primary_jazz_degree']}\nComp: {prog['primary_comp_degree']}",
            prog["science_minor_feasibility"],
            ea_val,
            adm["ea_ed_notes"],
            prio_val,
            rd_val,
            other_val,
            adm["deadline_notes"],
            adm["prescreening_required"],
            adm["audition_window"],
            f"{fin['tuition_type']} — {fin['aid_model']}\n{fin['ca_value_notes']}",
            "☐",
            "☐",
            "☐",
            "☐",
            "Researching",
        ]
        for col_idx, val in enumerate(vals, start=1):
            c = ws.cell(r, col_idx, val)
            c.border = CELL_BORDER
            c.fill = row_fill
            c.font = FONT_BODY
            c.alignment = Alignment(
                horizontal="center" if col_idx in center_cols else "left",
                vertical="center",
                wrap_text=True,
            )

        ws.cell(r, 1).font = FONT_BOLD
        ws.cell(r, 2).font = FONT_BOLD
        ws.cell(r, 2).number_format = "0.00"
        ws.cell(r, 2).fill = FILL_GOLD

        name_cell = ws.cell(r, 3)
        name_cell.hyperlink = s["website"]
        name_cell.font = FONT_LINK

        ws.cell(r, 6).fill = tier_fill(s["admissions_tier"])
        ws.cell(r, 8).fill = science_fill(prog["science_minor_feasibility"])

        # Text format + subtle visual distinction on standardized dropdown cells
        for col_idx, dval in ((9, ea_val), (11, prio_val), (12, rd_val), (13, other_val)):
            dc = ws.cell(r, col_idx)
            dc.number_format = "@"
            if dval not in ("No", "None"):
                dc.fill = FILL_BLUE if col_idx in (9, 11) else FILL_AMBER if col_idx == 13 else FILL_GREEN
                dc.font = FONT_BOLD

    # Footer note
    note_row = 4 + len(ranked) + 1
    ws.merge_cells(start_row=note_row, start_column=1, end_row=note_row, end_column=len(headers))
    nc = ws.cell(
        note_row,
        1,
        "NOTE: Fall 2028 application and prescreening dates reflect recurring institutional patterns and should be re-confirmed on each school's Acceptd/admissions portal in Aug–Sep 2027. Dropdown options are stored on the hidden '_DropdownLists' sheet.",
    )
    nc.font = FONT_NOTE
    nc.fill = FILL_AMBER
    nc.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[note_row].height = 24

    set_col_widths(
        ws,
        [
            7,   # A: Rank
            8,   # B: Score
            28,  # C: School
            16,  # D: Location
            20,  # E: Track
            16,  # F: Tier
            36,  # G: Recommended Degree(s)
            15,  # H: Science Minor?
            18,  # I: EA / ED
            28,  # J: EA / ED Notes
            18,  # K: Priority / Early Deadline
            18,  # L: Regular Decision Deadline
            19,  # M: Other / Prescreen / Portfolio Deadline
            34,  # N: Deadline Notes
            18,  # O: Prescreening
            18,  # P: Audition Window
            40,  # Q: Financial Aid & CA Highlights
            9,   # R: Applied
            11,  # S: Portfolio / Prescreen
            10,  # T: Audition Done
            9,   # U: Aid Filed
            13,  # V: Status
        ],
    )


def build_checklist_sheet(wb: openpyxl.Workbook, timeline_cfg: dict[str, Any]) -> None:
    ws = wb.create_sheet("Master Checklist (2028)")
    ws.views.sheetView[0].showGridLines = True

    headers = ["Phase", "Task", "School(s)", "Target Date", "Done?", "Notes / Tips"]
    style_title_banner(
        ws,
        len(headers),
        f"Master Application Checklist — {timeline_cfg['cycle']}",
        "Expanded from original tracker and shifted +1 year for Class of 2028, adding Junior Spring exploration, Summer 2027 camps, trial lessons, and jazz trumpet prescreening.",
    )
    style_header_row(ws, 3, headers)
    ws.freeze_panes = "A4"

    tasks = timeline_cfg["tasks"]
    ws.auto_filter.ref = f"A3:F{3 + len(tasks)}"

    for idx, t in enumerate(tasks):
        r = 4 + idx
        row_fill = FILL_ZEBRA if idx % 2 == 1 else FILL_WHITE
        ws.row_dimensions[r].height = 38

        vals = [t["phase"], t["task"], t["schools"], t["target_date"], f"☐ {t['status']}", t["notes"]]
        for col_idx, val in enumerate(vals, start=1):
            c = ws.cell(r, col_idx, val)
            c.border = CELL_BORDER
            c.fill = row_fill
            c.font = FONT_BOLD if col_idx == 1 else FONT_BODY
            c.alignment = Alignment(
                horizontal="center" if col_idx in (4, 5) else "left",
                vertical="center",
                wrap_text=True,
            )

    set_col_widths(ws, [26, 46, 26, 18, 14, 54])


def build_financial_aid_sheet(wb: openpyxl.Workbook, ranked: list[dict[str, Any]]) -> None:
    ws = wb.create_sheet("Financial Aid & ROI")
    ws.views.sheetView[0].showGridLines = True

    headers = [
        "School",
        "Tuition Category (CA)",
        "Est. Sticker Tuition",
        "Est. Full COA",
        "Scorecard Avg Net Price",
        "Overall Grad Rate",
        "Music Median Debt (CIP 5009)",
        "Music 4-Yr Earnings (CIP 5009)",
        "Aid Model",
        "California Advantage / Notes",
        "Forms Required",
        "Net Price Calculator",
    ]
    style_title_banner(
        ws,
        len(headers),
        "Financial Aid, California Value & College Scorecard ROI Overview (30 Schools)",
        "Always compare 4-YEAR NET COST, not sticker price. Click any Net Price Calculator link to model your family's actual estimate. Use the Offer Comparator at the bottom in Spring 2028.",
    )
    style_header_row(ws, 3, headers)
    ws.freeze_panes = "B4"
    ws.auto_filter.ref = f"A3:{get_column_letter(len(headers))}{3 + len(ranked)}"

    for idx, s in enumerate(ranked):
        r = 4 + idx
        row_fill = FILL_ZEBRA if idx % 2 == 1 else FILL_WHITE
        ws.row_dimensions[r].height = 40

        fin = s["financials"]
        sc = s.get("scorecard") or {}
        grad_val = sc.get("grad_rate_pct")
        if isinstance(grad_val, (int, float)) and grad_val > 1:
            grad_val = grad_val / 100.0

        vals = [
            s["short_name"],
            fin["tuition_type"],
            fin.get("est_tuition_sticker"),
            fin.get("est_coa_sticker"),
            sc.get("avg_net_price_usd"),
            grad_val,
            sc.get("music_median_debt_usd"),
            sc.get("music_earnings_4yr_usd"),
            fin["aid_model"],
            fin["ca_value_notes"],
            fin["aid_forms"],
            "Open NPC",
        ]
        for col_idx, val in enumerate(vals, start=1):
            c = ws.cell(r, col_idx, val if val is not None else "N/A")
            c.border = CELL_BORDER
            c.fill = row_fill
            c.font = FONT_BOLD if col_idx == 1 else FONT_BODY
            c.alignment = Alignment(
                horizontal="center" if col_idx in (2, 3, 4, 5, 6, 7, 8, 11, 12) else "left",
                vertical="center",
                wrap_text=True,
            )

        for money_col in (3, 4, 5, 7, 8):
            mc = ws.cell(r, money_col)
            if isinstance(mc.value, (int, float)):
                mc.number_format = "$#,##0"
        gc = ws.cell(r, 6)
        if isinstance(gc.value, (int, float)):
            gc.number_format = "0%"

        if fin["tuition_type"] in ("CA In-State", "WUE Eligible"):
            ws.cell(r, 2).fill = FILL_GREEN

        npc_cell = ws.cell(r, 12)
        if fin.get("net_price_calculator_url"):
            npc_cell.hyperlink = fin["net_price_calculator_url"]
            npc_cell.font = FONT_LINK

    # Spring 2028 4-Year Net Cost Offer Comparator section
    start_cmp = 4 + len(ranked) + 2
    ws.merge_cells(start_row=start_cmp, start_column=1, end_row=start_cmp, end_column=9)
    ch = ws.cell(start_cmp, 1, "Spring 2028 — Admitted Offer 4-Year Net Cost Comparator (Enter Award Letters Below)")
    ch.font = FONT_TITLE
    ch.fill = FILL_TITLE
    ch.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[start_cmp].height = 26

    cmp_headers = [
        "Admitted School",
        "Annual Full COA",
        "Annual Merit Scholarship",
        "Annual Need-Based Grant",
        "Annual Travel / Misc",
        "Year 1 Net Cost",
        "4-Year Projected Net Cost",
        "Appeal Sent?",
        "Appeal Outcome / Notes",
    ]
    style_header_row(ws, start_cmp + 1, cmp_headers)

    for i in range(6):
        r = start_cmp + 2 + i
        ws.row_dimensions[r].height = 22
        ws.cell(r, 1, f"Offer #{i + 1} (enter school)")
        ws.cell(r, 2, 0).number_format = "$#,##0"
        ws.cell(r, 3, 0).number_format = "$#,##0"
        ws.cell(r, 4, 0).number_format = "$#,##0"
        ws.cell(r, 5, 0).number_format = "$#,##0"
        ws.cell(r, 6, f"=MAX(0, B{r}-C{r}-D{r}+E{r})").number_format = "$#,##0"
        ws.cell(r, 7, f"=F{r}*4").number_format = "$#,##0"
        ws.cell(r, 8, "☐")
        ws.cell(r, 9, "")
        for col_idx in range(1, 10):
            cell = ws.cell(r, col_idx)
            cell.border = CELL_BORDER
            cell.fill = FILL_GOLD if col_idx in (6, 7) else FILL_WHITE
            cell.font = FONT_BOLD if col_idx in (6, 7) else FONT_BODY
            cell.alignment = Alignment(horizontal="center" if col_idx in (2, 3, 4, 5, 6, 7, 8) else "left", vertical="center")

    set_col_widths(ws, [26, 18, 15, 15, 16, 13, 16, 16, 30, 42, 18, 16])


def build_faculty_sheet(wb: openpyxl.Workbook, ranked: list[dict[str, Any]]) -> None:
    ws = wb.create_sheet("Faculty & Trial Lessons")
    ws.views.sheetView[0].showGridLines = True

    headers = [
        "School",
        "Area",
        "Professor Name",
        "Role / Notable Affiliation",
        "Faculty Bio Link",
        "Listened to Work?",
        "Email Sent Date",
        "Trial Lesson Date",
        "Lesson Vibe & Studio Fit Notes",
    ]
    style_title_banner(
        ws,
        len(headers),
        "Target Jazz Trumpet & Composition Faculty — Outreach & Trial Lesson Tracker",
        "In music school admissions, your studio professor shapes your entire 4-year experience. Listen to recordings first, then request 30–60 min Zoom or campus trial lessons in Spring–Fall 2027.",
    )
    style_header_row(ws, 3, headers)
    ws.freeze_panes = "D4"

    r = 4
    for s in ranked:
        fac = s.get("faculty") or {}
        entries = [("Jazz Trumpet", f) for f in fac.get("jazz_trumpet", [])] + [
            ("Composition / Arranging", f) for f in fac.get("composition_arranging", [])
        ]
        for area, f in entries:
            row_fill = FILL_ZEBRA if r % 2 == 1 else FILL_WHITE
            ws.row_dimensions[r].height = 24
            vals = [
                s["short_name"],
                area,
                f["name"],
                f.get("role", ""),
                "Faculty Bio" if f.get("url") else "See School Site",
                "☐",
                "",
                "",
                "",
            ]
            for col_idx, val in enumerate(vals, start=1):
                c = ws.cell(r, col_idx, val)
                c.border = CELL_BORDER
                c.fill = row_fill
                c.font = FONT_BOLD if col_idx in (1, 3) else FONT_BODY
                c.alignment = Alignment(
                    horizontal="center" if col_idx in (2, 5, 6, 7, 8) else "left",
                    vertical="center",
                    wrap_text=True,
                )
            if area == "Jazz Trumpet":
                ws.cell(r, 2).fill = FILL_BLUE
            else:
                ws.cell(r, 2).fill = FILL_AMBER
            if f.get("url"):
                ws.cell(r, 5).hyperlink = f["url"]
                ws.cell(r, 5).font = FONT_LINK
            r += 1

    ws.auto_filter.ref = f"A3:I{r - 1}"
    set_col_widths(ws, [24, 22, 24, 34, 16, 14, 15, 16, 42])


def build_audition_matrix_sheet(wb: openpyxl.Workbook, ranked: list[dict[str, Any]]) -> None:
    ws = wb.create_sheet("Audition & Portfolio Matrix")
    ws.views.sheetView[0].showGridLines = True

    headers = [
        "School",
        "Region / Travel Cluster",
        "Application Portal",
        "Main Deadline",
        "Prescreening Required?",
        "Audition Window",
        "Jazz Trumpet Audition Requirements",
        "Composition Portfolio Requirements",
        "Classical vs. Jazz Track Note",
    ]
    style_title_banner(
        ws,
        len(headers),
        "Class of 2028 Audition, Prescreening & Composition Portfolio Matrix",
        "Cluster in-person auditions by region (Bay Area, SoCal, NYC/East Coast, Midwest) to minimize travel costs. Verify final Fall 2028 specs in Aug–Sep 2027.",
    )
    style_header_row(ws, 3, headers)
    ws.freeze_panes = "B4"
    ws.auto_filter.ref = f"A3:{get_column_letter(len(headers))}{3 + len(ranked)}"

    for idx, s in enumerate(ranked):
        r = 4 + idx
        row_fill = FILL_ZEBRA if idx % 2 == 1 else FILL_WHITE
        ws.row_dimensions[r].height = 50

        adm = s["admissions_2028"]
        prog = s["programs"]
        vals = [
            s["short_name"],
            f"{s['region']} ({s['city']}, {s['state']})",
            adm["application_portal"],
            adm["main_deadline"],
            adm["prescreening_required"],
            adm["audition_window"],
            adm["trumpet_audition_notes"],
            adm["composition_portfolio_notes"],
            prog["classical_vs_jazz_note"],
        ]
        for col_idx, val in enumerate(vals, start=1):
            c = ws.cell(r, col_idx, val)
            c.border = CELL_BORDER
            c.fill = row_fill
            c.font = FONT_BOLD if col_idx == 1 else FONT_BODY
            c.alignment = Alignment(
                horizontal="center" if col_idx in (4, 5, 6) else "left",
                vertical="center",
                wrap_text=True,
            )

    set_col_widths(ws, [24, 24, 24, 18, 20, 16, 42, 42, 38])


def build_workbook() -> Path:
    weights_cfg = load_weights_config()
    timeline_cfg = load_timeline_config()
    schools = load_all_schools(validate=True)
    default_weights = weights_cfg["presets"][weights_cfg["default_preset"]]["weights"]
    ranked = rank_schools(schools, default_weights)

    wb = openpyxl.Workbook()
    dv_refs = build_dropdown_lists_sheet(wb, ranked)
    build_school_overview_sheet(wb, ranked, dv_refs)
    build_weighted_rankings_sheet(wb, ranked, weights_cfg)
    build_checklist_sheet(wb, timeline_cfg)
    build_financial_aid_sheet(wb, ranked)
    build_faculty_sheet(wb, ranked)
    build_audition_matrix_sheet(wb, ranked)
    # Keep hidden _DropdownLists at the very end so the 6 main tabs stay in exact order
    wb._sheets.append(wb._sheets.pop(wb._sheets.index(wb["_DropdownLists"])))

    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUTPUTS_DIR / "Music_College_Application_Tracker_2028.xlsx"
    wb.save(out_path)
    print(f"Wrote 6-tab Excel workbook: {out_path} ({len(ranked)} schools).")
    return out_path


if __name__ == "__main__":
    build_workbook()

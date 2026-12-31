"""Verify every cited URL across data/schools/*.yaml and generate outputs/link_audit_report.md."""

from __future__ import annotations

import concurrent.futures
import datetime as dt
import sys
from pathlib import Path
from typing import Any

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import OUTPUTS_DIR, load_all_schools

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


def collect_urls(schools: list[dict[str, Any]]) -> list[tuple[str, str, str]]:
    """Return list of (school_short_name, field_label, url) deduplicated per school+url."""
    seen: set[tuple[str, str]] = set()
    items: list[tuple[str, str, str]] = []

    def add(school: str, label: str, url: str | None) -> None:
        if not url or not str(url).startswith("http"):
            return
        u = str(url).strip()
        if (school, u) not in seen:
            seen.add((school, u))
            items.append((school, label, u))

    for s in schools:
        sn = s["short_name"]
        add(sn, "Official Website", s.get("website"))
        add(sn, "Net Price Calculator", (s.get("financials") or {}).get("net_price_calculator_url"))
        add(sn, "College Scorecard", (s.get("scorecard") or {}).get("scorecard_url"))
        fac = s.get("faculty") or {}
        for f in fac.get("jazz_trumpet", []):
            add(sn, f"Faculty ({f['name']})", f.get("url"))
        for f in fac.get("composition_arranging", []):
            add(sn, f"Faculty ({f['name']})", f.get("url"))
        for src in s.get("sources", []):
            add(sn, f"Source: {src.get('label', 'ref')}", src.get("url"))

    return items


def check_one(url: str) -> tuple[str, int | None, str]:
    """Return (status_bucket, http_code, note)."""
    try:
        r = requests.head(url, headers=HEADERS, allow_redirects=True, timeout=12)
        code = r.status_code
        if code in (405, 403, 400, 404, 500, 503):
            r = requests.get(url, headers=HEADERS, allow_redirects=True, timeout=15, stream=True)
            code = r.status_code
            r.close()
        if 200 <= code < 400:
            return ("OK", code, "Reachable")
        if code in (401, 403, 429):
            return ("BOT_RESTRICTED", code, "University/WAF bot block (open in browser to view)")
        return ("BROKEN", code, f"HTTP {code}")
    except requests.exceptions.SSLError:
        return ("SSL_WARN", None, "SSL verification warning")
    except requests.exceptions.Timeout:
        return ("TIMEOUT", None, "Request timed out")
    except Exception as exc:
        return ("ERROR", None, str(exc)[:90])


def run_audit() -> dict[str, int]:
    schools = load_all_schools(validate=False)
    items = collect_urls(schools)
    unique_urls = sorted({u for _, _, u in items})

    results: dict[str, tuple[str, int | None, str]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
        future_map = {pool.submit(check_one, u): u for u in unique_urls}
        for fut in concurrent.futures.as_completed(future_map):
            u = future_map[fut]
            results[u] = fut.result()

    counts = {"OK": 0, "BOT_RESTRICTED": 0, "BROKEN": 0, "TIMEOUT": 0, "SSL_WARN": 0, "ERROR": 0}
    for u in unique_urls:
        bucket = results[u][0]
        counts[bucket] = counts.get(bucket, 0) + 1

    lines: list[str] = []
    lines.append("# Link Traceability & Audit Report")
    lines.append("")
    lines.append(f"- **Audit Date:** {dt.date.today().isoformat()}")
    lines.append(f"- **Total Unique URLs Audited:** {len(unique_urls)} (across {len(schools)} schools)")
    lines.append(f"- **OK (2xx/3xx):** {counts['OK']}")
    lines.append(f"- **Bot/WAF Restricted (401/403/429 — normally works in browser):** {counts['BOT_RESTRICTED']}")
    lines.append(f"- **Broken (404/5xx):** {counts['BROKEN']}")
    lines.append(f"- **Timeouts / SSL / Network Errors:** {counts['TIMEOUT'] + counts['SSL_WARN'] + counts['ERROR']}")
    lines.append("")

    problems = [
        (sn, lbl, u, results[u])
        for sn, lbl, u in items
        if results[u][0] not in ("OK", "BOT_RESTRICTED")
    ]
    if problems:
        lines.append("## URLs Needing Attention (Broken / Timeout / Error)")
        lines.append("")
        lines.append("| School | Reference | Status | Note | URL |")
        lines.append("|---|---|---|---|---|")
        for sn, lbl, u, (bucket, code, note) in problems:
            lines.append(f"| {sn} | {lbl} | `{bucket}` ({code}) | {note} | {u} |")
        lines.append("")
    else:
        lines.append("## No Broken Links Detected")
        lines.append("")
        lines.append("Every non-WAF-blocked URL returned HTTP 2xx/3xx.")
        lines.append("")

    restricted = [
        (sn, lbl, u, results[u])
        for sn, lbl, u in items
        if results[u][0] == "BOT_RESTRICTED"
    ]
    if restricted:
        lines.append("## Bot/WAF Restricted URLs (403/429 — Normal for University Firewalls)")
        lines.append("")
        lines.append("| School | Reference | Code | URL |")
        lines.append("|---|---|---|---|")
        for sn, lbl, u, (_, code, _) in restricted:
            lines.append(f"| {sn} | {lbl} | `{code}` | {u} |")
        lines.append("")

    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUTPUTS_DIR / "link_audit_report.md"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(
        f"Link audit complete: {len(unique_urls)} unique URLs -> "
        f"OK={counts['OK']}, WAF={counts['BOT_RESTRICTED']}, Broken={counts['BROKEN']}, "
        f"Other={counts['TIMEOUT'] + counts['SSL_WARN'] + counts['ERROR']}."
    )
    print(f"Report written to {out_path}")
    return counts


if __name__ == "__main__":
    run_audit()

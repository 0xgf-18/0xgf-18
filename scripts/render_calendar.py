#!/usr/bin/env python3
"""Render the dark/red contribution calendar SVG from public GitHub data.

Data source: https://github-contributions-api.jogruber.de/v4/<user>?y=last
(public unauthenticated API; returns the same daily contribution counts that
GitHub renders on the profile's contribution graph).

Usage:
  python scripts/render_calendar.py [--user 0xgf-18] [--out assets/calendar.svg]
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://github-contributions-api.jogruber.de/v4/{user}?y=last"

BG = "#0B0D10"
PANEL = "#0F1318"
BORDER = "#242B34"
INK = "#F2F5F7"
MUTED = "#8B95A1"
FAINT = "#5F6A76"
RED = "#FF3B2F"
MONO = "'JetBrains Mono','Cascadia Code','SFMono-Regular',Consolas,'Liberation Mono',monospace"

LEVEL_COLORS = ["#12161B", "#4A1C17", "#8E261D", "#D63228", "#FF3B2F"]

W, H = 900, 210
CELL, STEP = 11, 14
GRID_X, GRID_Y = 50, 68
MONTH_NAMES = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def fetch_contributions(user: str) -> tuple[int, list[dict]]:
    req = urllib.request.Request(
        API.format(user=user),
        headers={"User-Agent": "0xgf-18-profile-calendar", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    contributions = payload.get("contributions") or []
    if not contributions:
        raise RuntimeError("contribution API returned no contributions")
    total = int((payload.get("total") or {}).get("lastYear") or sum(int(c.get("count", 0)) for c in contributions))
    return total, contributions


def build_svg(user: str, total: int, contributions: list[dict]) -> str:
    parsed: dict[date, tuple[int, int]] = {}
    for entry in contributions:
        d = datetime.strptime(entry["date"], "%Y-%m-%d").date()
        parsed[d] = (int(entry.get("count", 0)), int(entry.get("level", 0)))

    if not parsed:
        raise RuntimeError("no dated contributions to render")

    dates = sorted(parsed)
    first, last = dates[0], dates[-1]

    # GitHub weeks run Sunday -> Saturday. Group by the Sunday that starts each week.
    first_sunday = first - timedelta(days=(first.weekday() + 1) % 7)
    weeks: dict[date, list[tuple[date, int, int] | None]] = {}
    for d in dates:
        week_start = d - timedelta(days=(d.weekday() + 1) % 7)
        weeks.setdefault(week_start, [None] * 7)
        count, level = parsed[d]
        weeks[week_start][(d.weekday() + 1) % 7] = (d, count, max(0, min(4, level)))

    week_starts = sorted(weeks)
    cols = len(week_starts)
    col_of_week = {ws: i for i, ws in enumerate(week_starts)}

    # ---- cells + native <title> tooltips ----
    cells: list[str] = []
    for ws in week_starts:
        ci = col_of_week[ws]
        x = GRID_X + ci * STEP
        for row, item in enumerate(weeks[ws]):
            if item is None:
                continue
            d, count, level = item
            y = GRID_Y + row * STEP
            label = f"{count} contribution{'s' if count != 1 else ''} on {d.strftime('%b')} {d.day}, {d.year}"
            cells.append(
                f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="{LEVEL_COLORS[level]}" '
                f'stroke="#1B222B" stroke-width=".7"><title>{label}</title></rect>'
            )

    # ---- weekday labels (Mon / Wed / Fri) ----
    day_labels: list[str] = []
    for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        y = GRID_Y + row * STEP + CELL - 2
        day_labels.append(
            f'<text x="{GRID_X - 10}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="9.5" fill="{FAINT}">{name}</text>'
        )

    # ---- month labels, one at the column containing the 1st of each month ----
    # Skip a partial opening month when it starts in the second half of the month
    # to avoid a label collision on the very next columns. Same idea at the edge.
    month_labels: list[str] = []
    label_cols: dict[int, str] = {}
    for d in dates:
        if d.day == 1:
            ws = d - timedelta(days=(d.weekday() + 1) % 7)
            ci = col_of_week.get(ws)
            if ci is not None:
                label_cols[ci] = MONTH_NAMES[d.month - 1]
    if first.day <= 15:
        label_cols[0] = MONTH_NAMES[first.month - 1]
    for ci, name in sorted(label_cols.items()):
        x = GRID_X + ci * STEP
        month_labels.append(
            f'<text x="{x}" y="{GRID_Y - 12}" font-family="{MONO}" font-size="9.5" letter-spacing="1.1" fill="{MUTED}">{name}</text>'
        )

    # ---- legend ----
    legend: list[str] = []
    lx = W - 38 - (5 * 13 + 58)
    ly = H - 21
    legend.append(f'<text x="{lx}" y="{ly + 9}" font-family="{MONO}" font-size="9.5" letter-spacing="1" fill="{FAINT}">LESS</text>')
    for i, color in enumerate(LEVEL_COLORS):
        x = lx + 35 + i * (CELL + 2)
        legend.append(f'<rect x="{x}" y="{ly}" width="{CELL}" height="{CELL}" rx="2" fill="{color}" stroke="#1B222B" stroke-width=".7"/>')
    legend.append(f'<text x="{lx + 35 + 5 * (CELL + 2) + 4}" y="{ly + 9}" font-family="{MONO}" font-size="9.5" letter-spacing="1" fill="{FAINT}">MORE</text>')

    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    range_text = f'<tspan fill="{RED}">/</tspan> {first.strftime("%b").upper()} {first.day} {first.year} → {last.strftime("%b").upper()} {last.day} {last.year}'
    total_text = f"{total:,} CONTRIBUTION{'S' if total != 1 else ''}"

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="cal-title cal-desc">
  <title id="cal-title">{user} contribution calendar — {total} contributions in the last year</title>
  <desc id="cal-desc">Self-hosted dark contribution calendar rendered from public GitHub contribution data.</desc>
  <defs>
    <clipPath id="cal-frame"><rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10"/></clipPath>
    <pattern id="cal-grid" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M28 0H0V28" fill="none" stroke="#FFFFFF" stroke-opacity=".025" stroke-width="1"/>
    </pattern>
    <radialGradient id="cal-glow" cx="85%" cy="10%" r="70%">
      <stop offset="0" stop-color="{RED}" stop-opacity=".07"/>
      <stop offset="1" stop-color="{RED}" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <g clip-path="url(#cal-frame)">
    <rect width="{W}" height="{H}" fill="{PANEL}"/>
    <rect width="{W}" height="{H}" fill="url(#cal-grid)"/>
    <rect width="{W}" height="{H}" fill="url(#cal-glow)"/>

    <!-- header -->
    <rect x="22" y="14" width="4" height="14" rx="1" fill="{RED}"/>
    <rect x="28" y="18" width="2" height="6" rx="1" fill="{RED}" opacity=".55"/>
    <text x="40" y="26" font-family="{MONO}" font-size="12" font-weight="700" letter-spacing="2.2" fill="{INK}">CONTRIBUTION_CALENDAR <tspan fill="{RED}">//</tspan> {total_text}</text>
    <text x="{W - 22}" y="26" text-anchor="end" font-family="{MONO}" font-size="10" letter-spacing="1.4" fill="{FAINT}">{range_text}</text>
    <line x1="22" y1="38" x2="{W - 22}" y2="38" stroke="{BORDER}"/>

    {''.join(month_labels)}
    {''.join(day_labels)}
    {''.join(cells)}

    <!-- footer -->
    <text x="22" y="{H - 13}" font-family="{MONO}" font-size="9.5" letter-spacing="1.2" fill="{FAINT}">SELF-HOSTED SVG <tspan fill="{RED}">/</tspan> AUTO-REFRESHED BY ACTIONS <tspan fill="{RED}">/</tspan> UPDATED {updated}</text>
    {''.join(legend)}
  </g>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="none" stroke="{BORDER}"/>
  <!-- corner ticks -->
  <path d="M{W - 26} 57h16M{W - 18} 57v16" stroke="{RED}" stroke-width="1.5" opacity=".7"/>
</svg>
"""
    return svg


def render(user: str, out: Path) -> None:
    total, contributions = fetch_contributions(user)
    svg = build_svg(user, total, contributions)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg, encoding="utf-8", newline="\n")
    print(f"wrote {out} ({len(svg.encode('utf-8')):,} bytes, {total} contributions, {len(contributions)} days)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--user", default="0xgf-18")
    parser.add_argument("--out", default=str(ROOT / "assets" / "calendar.svg"))
    args = parser.parse_args(argv)
    try:
        render(args.user, Path(args.out))
    except Exception as exc:  # network hiccup, API change, offline run
        print(f"calendar render failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

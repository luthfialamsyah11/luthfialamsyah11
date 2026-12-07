#!/usr/bin/env python3
"""
Generate assets/stats-dashboard.svg from live GitHub REST API data.
Zero external dependencies — uses only the Python 3 standard library.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import sys
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "luthfialamsyah11")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "assets" / "stats-dashboard.svg"

LANG_COLORS = {
    "TypeScript": "#38BDF8",
    "PHP": "#A78BFA",
    "Blade": "#FB7185",
    "HTML": "#F97316",
    "SCSS": "#F472B6",
    "JavaScript": "#FACC15",
    "CSS": "#60A5FA",
    "Python": "#34D399",
    "Java": "#F59E0B",
    "Go": "#22D3EE",
    "Rust": "#FB923C",
    "Other": "#94A3B8",
}


def github_get(url: str):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "luthfialamsyah11-portfolio-stats",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def format_bytes(num_bytes: int) -> str:
    if num_bytes >= 1_000_000:
        return f"{num_bytes / 1_000_000:.2f} MB"
    if num_bytes >= 1_000:
        return f"{num_bytes / 1_000:.0f} KB"
    return f"{num_bytes} B"


def format_joined(iso_str: str) -> str:
    try:
        parsed = dt.datetime.strptime(iso_str[:10], "%Y-%m-%d")
        return parsed.strftime("%b %Y")
    except Exception:
        return "2025"


def build_svg(user: dict, repos: list[dict], lang_totals: dict[str, int]) -> str:
    public_repos = int(user.get("public_repos", len(repos)))
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos)
    total_bytes = sum(lang_totals.values())
    lang_count = len(lang_totals)
    joined_label = format_joined(user.get("created_at", "2025-07-12"))

    # Sort languages descending, keep top 5 + group remainder into "Other" if > 6
    sorted_langs = sorted(lang_totals.items(), key=lambda kv: kv[1], reverse=True)
    if len(sorted_langs) > 6:
        top_items = sorted_langs[:5]
        other_bytes = sum(v for _, v in sorted_langs[5:])
        top_items.append(("Other", other_bytes))
    else:
        top_items = sorted_langs

    # Build segmented bar rectangles (bar width = 568)
    bar_width = 568.0
    bar_segments = []
    cursor_x = 0.0
    for idx, (lang, byte_val) in enumerate(top_items):
        if total_bytes <= 0:
            break
        pct = byte_val / total_bytes
        seg_w = bar_width - cursor_x if idx == len(top_items) - 1 else max(4.0, round(pct * bar_width, 2))
        color = LANG_COLORS.get(lang, "#94A3B8")
        bar_segments.append(
            f'      <rect x="{cursor_x:.2f}" y="0" width="{seg_w:.2f}" height="12" fill="{color}"/>'
        )
        cursor_x += seg_w

    # Build 2-column legend rows (3 rows x 2 cols)
    legend_rows = []
    for idx, (lang, byte_val) in enumerate(top_items[:6]):
        col = idx % 2
        row = idx // 2
        x = 24 + col * 292
        y = 116 + row * 34
        pct = (byte_val / total_bytes * 100.0) if total_bytes > 0 else 0.0
        color = LANG_COLORS.get(lang, "#94A3B8")
        safe_lang = html.escape(lang)
        size_str = format_bytes(byte_val)
        legend_rows.append(
            f'''      <g transform="translate({x}, {y})">
        <rect x="0" y="0" width="276" height="26" rx="8" fill="#0F172A" fill-opacity="0.58" stroke="#FFFFFF" stroke-opacity="0.06" stroke-width="1"/>
        <circle cx="14" cy="13" r="4.5" fill="{color}"/>
        <text x="27" y="17" class="sans" font-size="12.5" font-weight="600" fill="#E2E8F0">{safe_lang}</text>
        <text x="196" y="17" text-anchor="end" class="mono" font-size="11.5" font-weight="600" fill="{color}">{pct:.1f}%</text>
        <text x="264" y="17" text-anchor="end" class="mono" font-size="11" fill="#64748B">{size_str}</text>
      </g>'''
        )

    # 4th tile dynamically switches to Stars once earned, otherwise Member Since
    if total_stars > 0:
        fourth_value = str(total_stars)
        fourth_label = "Total Stars"
        fourth_sub = "Community appreciation"
    else:
        fourth_value = joined_label
        fourth_label = "Active Since"
        fourth_sub = "GitHub member"

    updated_str = dt.datetime.now(dt.timezone.utc).strftime("%b %Y")
    codebase_str = format_bytes(total_bytes)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="296" viewBox="0 0 1200 296" fill="none">
  <defs>
    <linearGradient id="dashBg" x1="0" y1="0" x2="1200" y2="296" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#060A14"/>
      <stop offset="50%" stop-color="#0B1120"/>
      <stop offset="100%" stop-color="#0E1528"/>
    </linearGradient>
    <radialGradient id="glowL" cx="0.18" cy="0.2" r="0.65">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#38BDF8" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowR" cx="0.86" cy="0.82" r="0.65">
      <stop offset="0%" stop-color="#8B5CF6" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="#8B5CF6" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="outerStroke" x1="0" y1="0" x2="1200" y2="296" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.38"/>
      <stop offset="50%" stop-color="#334155" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#A855F7" stop-opacity="0.38"/>
    </linearGradient>
    <linearGradient id="panelFill" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#0F172A" stop-opacity="0.68"/>
    </linearGradient>
    <linearGradient id="panelStroke" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#38BDF8" stop-opacity="0.14"/>
    </linearGradient>
    <pattern id="dashDots" x="0" y="0" width="26" height="26" patternUnits="userSpaceOnUse">
      <circle cx="1.5" cy="1.5" r="0.9" fill="#94A3B8" opacity="0.13"/>
    </pattern>
    <clipPath id="dashClip">
      <rect x="0.5" y="0.5" width="1199" height="295" rx="20"/>
    </clipPath>
    <clipPath id="barClip">
      <rect x="0" y="0" width="568" height="12" rx="6"/>
    </clipPath>
  </defs>

  <style>
    .sans {{ font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif; }}
    .mono {{ font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
    @keyframes barReveal {{
      0% {{ opacity: 0.72; }}
      50% {{ opacity: 1; }}
      100% {{ opacity: 0.72; }}
    }}
    .bar-glow {{ animation: barReveal 4.5s ease-in-out infinite; }}
  </style>

  <g clip-path="url(#dashClip)">
    <rect width="1200" height="296" fill="url(#dashBg)"/>
    <rect width="1200" height="296" fill="url(#dashDots)"/>
    <ellipse cx="210" cy="60" rx="340" ry="200" fill="url(#glowL)"/>
    <ellipse cx="1010" cy="240" rx="360" ry="200" fill="url(#glowR)"/>

    <!-- LEFT PANEL: GITHUB OVERVIEW -->
    <g transform="translate(26, 22)">
      <rect x="0" y="0" width="508" height="252" rx="16" fill="url(#panelFill)" stroke="url(#panelStroke)" stroke-width="1.1"/>
      <text x="22" y="30" class="mono" font-size="10.5" font-weight="600" fill="#7DD3FC" letter-spacing="1.1">GITHUB OVERVIEW</text>
      <text x="22" y="54" class="sans" font-size="18" font-weight="700" fill="#F8FAFC">Engineering Snapshot</text>

      <!-- 2x2 Stat Tiles -->
      <!-- Tile 1: Public Repos -->
      <g transform="translate(22, 72)">
        <rect x="0" y="0" width="224" height="74" rx="12" fill="#0F172A" fill-opacity="0.72" stroke="#38BDF8" stroke-opacity="0.26" stroke-width="1"/>
        <text x="16" y="24" class="mono" font-size="10.5" fill="#94A3B8">PUBLIC REPOS</text>
        <text x="16" y="54" class="sans" font-size="26" font-weight="800" fill="#38BDF8">{public_repos}</text>
        <text x="208" y="54" text-anchor="end" class="sans" font-size="11.5" fill="#64748B">Open source</text>
      </g>

      <!-- Tile 2: Codebase Size -->
      <g transform="translate(262, 72)">
        <rect x="0" y="0" width="224" height="74" rx="12" fill="#0F172A" fill-opacity="0.72" stroke="#A78BFA" stroke-opacity="0.26" stroke-width="1"/>
        <text x="16" y="24" class="mono" font-size="10.5" fill="#94A3B8">CODEBASE VOLUME</text>
        <text x="16" y="54" class="sans" font-size="26" font-weight="800" fill="#C4B5FD">{codebase_str}</text>
        <text x="208" y="54" text-anchor="end" class="sans" font-size="11.5" fill="#64748B">Public repos</text>
      </g>

      <!-- Tile 3: Languages -->
      <g transform="translate(22, 160)">
        <rect x="0" y="0" width="224" height="74" rx="12" fill="#0F172A" fill-opacity="0.72" stroke="#34D399" stroke-opacity="0.26" stroke-width="1"/>
        <text x="16" y="24" class="mono" font-size="10.5" fill="#94A3B8">LANGUAGES USED</text>
        <text x="16" y="54" class="sans" font-size="26" font-weight="800" fill="#6EE7B7">{lang_count}</text>
        <text x="208" y="54" text-anchor="end" class="sans" font-size="11.5" fill="#64748B">Full-stack DNA</text>
      </g>

      <!-- Tile 4: Member Since / Stars -->
      <g transform="translate(262, 160)">
        <rect x="0" y="0" width="224" height="74" rx="12" fill="#0F172A" fill-opacity="0.72" stroke="#FBBF24" stroke-opacity="0.26" stroke-width="1"/>
        <text x="16" y="24" class="mono" font-size="10.5" fill="#94A3B8">{fourth_label.upper()}</text>
        <text x="16" y="54" class="sans" font-size="22" font-weight="800" fill="#FDE68A">{fourth_value}</text>
        <text x="208" y="54" text-anchor="end" class="sans" font-size="11.5" fill="#64748B">{fourth_sub}</text>
      </g>
    </g>

    <!-- RIGHT PANEL: LANGUAGE DISTRIBUTION -->
    <g transform="translate(556, 22)">
      <rect x="0" y="0" width="618" height="252" rx="16" fill="url(#panelFill)" stroke="url(#panelStroke)" stroke-width="1.1"/>
      <text x="24" y="30" class="mono" font-size="10.5" font-weight="600" fill="#C4B5FD" letter-spacing="1.1">LANGUAGE DNA</text>
      <text x="24" y="54" class="sans" font-size="18" font-weight="700" fill="#F8FAFC">Most Used Languages Across Repositories</text>
      <text x="592" y="30" text-anchor="end" class="mono" font-size="10.5" fill="#64748B">AUTO-SYNCED · {updated_str.upper()}</text>

      <!-- Segmented Progress Bar -->
      <g transform="translate(24, 78)" class="bar-glow">
        <rect x="0" y="0" width="568" height="12" rx="6" fill="#1E293B"/>
        <g clip-path="url(#barClip)">
{chr(10).join(bar_segments)}
        </g>
      </g>

      <!-- 2-Column Legend -->
{chr(10).join(legend_rows)}

      <!-- Subtle Footer -->
      <text x="24" y="238" class="mono" font-size="10.5" fill="#64748B">Source: GitHub REST API · github.com/{html.escape(USERNAME)}</text>
      <text x="592" y="238" text-anchor="end" class="mono" font-size="10.5" fill="#7DD3FC">LIVE METRICS</text>
    </g>
  </g>

  <rect x="0.75" y="0.75" width="1198.5" height="294.5" rx="20" stroke="url(#outerStroke)" stroke-width="1.4"/>
</svg>
'''


def main() -> int:
    user = github_get(f"https://api.github.com/users/{USERNAME}")
    repos = github_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")

    lang_totals: dict[str, int] = {}
    for repo in repos:
        if repo.get("fork"):
            continue
        langs_url = repo.get("languages_url")
        if not langs_url:
            continue
        langs = github_get(langs_url)
        for lang, byte_count in langs.items():
            lang_totals[lang] = lang_totals.get(lang, 0) + int(byte_count)

    svg = build_svg(user, repos, lang_totals)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Generated {OUTPUT_PATH} ({len(svg)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

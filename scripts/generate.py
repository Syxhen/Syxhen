#!/usr/bin/env python3
"""Generate dark & light Neofetch dashboard SVGs and sync the README stack grid."""

from __future__ import annotations

import base64
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "profile.json"
ASSETS_DIR = ROOT / "assets"
README_PATH = ROOT / "README.md"

THEMES: dict[str, dict[str, dict]] = {
    "github": {
        "dark": {
            "bg": "#0d1117", "border": "#30363d", "header_bg": "#161b22",
            "card_bg": "#161b22", "card_border": "#30363d", "text": "#e6edf3",
            "muted": "#8b949e", "accent": "#58a6ff", "accent2": "#3fb950",
            "pill_bg": "#0f291e", "pill_border": "#238636", "pill_text": "#3fb950",
            "dots": ["#ff5f56", "#ffbd2e", "#27c93f"],
            "palette": ["#484f58", "#ff7b72", "#3fb950", "#d29922", "#58a6ff", "#bc8cff", "#39c5cf", "#e6edf3"],
            "langs": ["#3572A5", "#555555", "#89e051", "#7F52FF"],
        },
        "light": {
            "bg": "#ffffff", "border": "#d0d7de", "header_bg": "#f6f8fa",
            "card_bg": "#f6f8fa", "card_border": "#d0d7de", "text": "#1f2328",
            "muted": "#656d76", "accent": "#0969da", "accent2": "#1a7f37",
            "pill_bg": "#dafbe1", "pill_border": "#1a7f37", "pill_text": "#1a7f37",
            "dots": ["#ff5f56", "#ffbd2e", "#27c93f"],
            "palette": ["#24292f", "#cf222e", "#1a7f37", "#9a6700", "#0969da", "#8250df", "#1b7c83", "#6e7781"],
            "langs": ["#3572A5", "#555555", "#1a7f37", "#7F52FF"],
        },
    },
    "tokyo": {
        "dark": {
            "bg": "#1a1b26", "border": "#2f3549", "header_bg": "#16161e",
            "card_bg": "#24283b", "card_border": "#3b4261", "text": "#c0caf5",
            "muted": "#787c99", "accent": "#7aa2f7", "accent2": "#9ece6a",
            "pill_bg": "#1e2e26", "pill_border": "#41a6b5", "pill_text": "#73daca",
            "dots": ["#f7768e", "#e0af68", "#9ece6a"],
            "palette": ["#414868", "#f7768e", "#9ece6a", "#e0af68", "#7aa2f7", "#bb9af7", "#7dcfff", "#c0caf5"],
            "langs": ["#9ece6a", "#7aa2f7", "#bb9af7", "#7dcfff"],
        },
        "light": {
            "bg": "#e1e2e7", "border": "#b4b5b9", "header_bg": "#d5d6db",
            "card_bg": "#ebecf0", "card_border": "#c4c5ca", "text": "#3760bf",
            "muted": "#6172b0", "accent": "#2e7de9", "accent2": "#587539",
            "pill_bg": "#d2e5d0", "pill_border": "#587539", "pill_text": "#387068",
            "dots": ["#f52a65", "#8c6c3e", "#587539"],
            "palette": ["#3760bf", "#f52a65", "#587539", "#8c6c3e", "#2e7de9", "#9854f1", "#007197", "#6172b0"],
            "langs": ["#587539", "#2e7de9", "#9854f1", "#007197"],
        },
    },
    "catppuccin": {
        "dark": {
            "bg": "#1e1e2e", "border": "#313244", "header_bg": "#181825",
            "card_bg": "#24273a", "card_border": "#45475a", "text": "#cdd6f4",
            "muted": "#a6adc8", "accent": "#89b4fa", "accent2": "#a6e3a1",
            "pill_bg": "#1e302a", "pill_border": "#a6e3a1", "pill_text": "#a6e3a1",
            "dots": ["#f38ba8", "#f9e2af", "#a6e3a1"],
            "palette": ["#45475a", "#f38ba8", "#a6e3a1", "#f9e2af", "#89b4fa", "#cba6f7", "#94e2d5", "#cdd6f4"],
            "langs": ["#a6e3a1", "#89b4fa", "#cba6f7", "#94e2d5"],
        },
        "light": {
            "bg": "#eff1f5", "border": "#ccd0da", "header_bg": "#e6e9ef",
            "card_bg": "#ffffff", "card_border": "#bcc0cc", "text": "#4c4f69",
            "muted": "#6c6f85", "accent": "#1e66f5", "accent2": "#40a02b",
            "pill_bg": "#d8f0d4", "pill_border": "#40a02b", "pill_text": "#40a02b",
            "dots": ["#d20f39", "#df8e1d", "#40a02b"],
            "palette": ["#5c5f77", "#d20f39", "#40a02b", "#df8e1d", "#1e66f5", "#8839ef", "#179299", "#8c8fa1"],
            "langs": ["#40a02b", "#1e66f5", "#8839ef", "#179299"],
        },
    },
    "matrix": {
        "dark": {
            "bg": "#090d0b", "border": "#1b3a29", "header_bg": "#0d1511",
            "card_bg": "#0f1a14", "card_border": "#1f4731", "text": "#d1f7e0",
            "muted": "#6ea886", "accent": "#00ff88", "accent2": "#39ff14",
            "pill_bg": "#0b2919", "pill_border": "#00ff88", "pill_text": "#00ff88",
            "dots": ["#ff5f56", "#ffbd2e", "#00ff88"],
            "palette": ["#163022", "#ff5f56", "#00ff88", "#d4ff00", "#00d4ff", "#20c997", "#7effb2", "#d1f7e0"],
            "langs": ["#00ff88", "#20c997", "#00d4ff", "#7effb2"],
        },
        "light": {
            "bg": "#f3f9f5", "border": "#b8dcc4", "header_bg": "#e6f2ea",
            "card_bg": "#ffffff", "card_border": "#b8dcc4", "text": "#102a1c",
            "muted": "#416b52", "accent": "#057a44", "accent2": "#0d9448",
            "pill_bg": "#d5f5e3", "pill_border": "#057a44", "pill_text": "#057a44",
            "dots": ["#d9383a", "#d9822b", "#0d9448"],
            "palette": ["#102a1c", "#d9383a", "#0d9448", "#b47b00", "#0284c7", "#0f766e", "#057a44", "#416b52"],
            "langs": ["#057a44", "#0f766e", "#0284c7", "#0d9448"],
        },
    },
}

CUSTOM_ICONS: dict[str, str] = {
    "windows": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><path fill="white" d="M1.5 1.5h6v6h-6zm7 0h6v6h-6zm-7 7h6v6h-6zm7 0h6v6h-6z"/></svg>',
    "networking": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="white" stroke-width="1.4"><circle cx="8" cy="8" r="6"/><ellipse cx="8" cy="8" rx="2.7" ry="6"/><path d="M2 8h12"/></svg>',
    "vscode": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="white" stroke-width="1.4" stroke-linejoin="round"><path d="M11.8 2L14 3.1v9.8L11.8 14 5.2 8.7 2.8 10.6 2 9.9l2-1.9-2-1.9.8-.7 2.4 1.9L11.8 2z"/></svg>',
    "codecli": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="white" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><rect x="1.5" y="2.5" width="13" height="11" rx="2"/><path d="M4.5 6l2.5 2-2.5 2M8 10h3.2"/></svg>',
    "csharp": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="white"><path d="M1.194 7.543v8.913c0 1.103.588 2.122 1.544 2.674l7.718 4.456a3.086 3.086 0 0 0 3.088 0l7.718-4.456a3.087 3.087 0 0 0 1.544-2.674V7.543a3.084 3.084 0 0 0-1.544-2.673L13.544.414a3.086 3.086 0 0 0-3.088 0L2.738 4.87a3.085 3.085 0 0 0-1.544 2.673Zm5.403 2.914v3.087a.77.77 0 0 0 .772.772.773.773 0 0 0 .772-.772.773.773 0 0 1 1.317-.546.775.775 0 0 1 .226.546 2.314 2.314 0 1 1-4.631 0v-3.087c0-.615.244-1.203.679-1.637a2.312 2.312 0 0 1 3.274 0c.434.434.678 1.023.678 1.637a.769.769 0 0 1-.226.545.767.767 0 0 1-1.091 0 .77.77 0 0 1-.226-.545.77.77 0 0 0-.772-.772.771.771 0 0 0-.772.772Zm12.35 3.087a.77.77 0 0 1-.772.772h-.772v.772a.773.773 0 0 1-1.544 0v-.772h-1.544v.772a.773.773 0 0 1-1.317.546.775.775 0 0 1-.226-.546v-.772H12a.771.771 0 1 1 0-1.544h.772v-1.543H12a.77.77 0 1 1 0-1.544h.772v-.772a.773.773 0 0 1 1.317-.546.775.775 0 0 1 .226.546v.772h1.544v-.772a.773.773 0 0 1 1.544 0v.772h.772a.772.772 0 0 1 0 1.544h-.772v1.543h.772a.776.776 0 0 1 .772.772Zm-3.088-2.315h-1.544v1.543h1.544v-1.543Z"/></svg>',
    "ssh": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="white" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><circle cx="5.2" cy="8" r="2.7"/><path d="M7.9 8H14M11.5 8v2.2M13.5 8v1.6"/></svg>',
}

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(privacy: PUBLIC, isFork: false, first: 100, ownerAffiliations: OWNER) {
      totalCount
      nodes {
        name
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
              color
            }
          }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar {
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""


def fetch_github_stats(username: str, token: str) -> dict | None:
    """Fetch live account-wide metrics from GitHub's GraphQL API."""
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": f"{username}-profile-generator",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    if "errors" in data or not data.get("data", {}).get("user"):
        raise RuntimeError(f"GitHub GraphQL error: {data.get('errors')}")

    user = data["data"]["user"]
    repos = user["repositories"]
    contrib = user["contributionsCollection"]

    lang_totals: dict[str, int] = {}
    lang_colors: dict[str, str] = {}
    for repo in repos.get("nodes", []):
        for edge in repo.get("languages", {}).get("edges", []):
            name = edge["node"]["name"]
            lang_totals[name] = lang_totals.get(name, 0) + int(edge["size"])
            if edge["node"].get("color"):
                lang_colors.setdefault(name, edge["node"]["color"])

    top_languages = []
    total_bytes = sum(lang_totals.values())
    if total_bytes > 0:
        ranked = sorted(lang_totals.items(), key=lambda kv: kv[1], reverse=True)[:4]
        ranked_sum = sum(size for _, size in ranked)
        raw_pcts = [round(size * 100 / ranked_sum) for _, size in ranked]
        if raw_pcts:
            raw_pcts[0] += 100 - sum(raw_pcts)
        top_languages = [
            {"name": name, "pct": pct, "color": lang_colors.get(name)}
            for (name, _), pct in zip(ranked, raw_pcts)
        ]

    weeks = contrib.get("contributionCalendar", {}).get("weeks", [])
    weekly_totals = [
        sum(int(d["contributionCount"]) for d in w.get("contributionDays", []))
        for w in weeks[-8:]
    ]

    all_days = [d for w in weeks for d in w.get("contributionDays", [])]
    day_map = {d["date"]: int(d["contributionCount"]) for d in all_days}
    today = dt.datetime.now(dt.timezone.utc).date()
    cursor = today if day_map.get(today.isoformat(), 0) > 0 else today - dt.timedelta(days=1)
    streak = 0
    while day_map.get(cursor.isoformat(), 0) > 0:
        streak += 1
        cursor -= dt.timedelta(days=1)

    return {
        "public_repos": int(repos["totalCount"]),
        "stars": {repo["name"]: repo["stargazerCount"] for repo in repos["nodes"]},
        "commits_12m": int(contrib["totalCommitContributions"]) + int(contrib["restrictedContributionsCount"]),
        "streak_days": streak,
        "sparkline": weekly_totals if weekly_totals else [0] * 8,
        "top_languages": top_languages,
    }


def sync_project_stars(stars: dict[str, int]) -> None:
    """Keep the last published counts when live data is unavailable."""
    for project in ("AdDroidHome", "v6watch"):
        count = stars.get(project)
        if count is None:
            continue
        x = 388 - 8 * len(str(count))
        for mode, gold, label in (("dark", "#e3b341", "#a4aeba"), ("light", "#b07800", "#505d69")):
            path = ASSETS_DIR / f"{project}-{mode}.svg"
            svg = path.read_text(encoding="utf-8")
            counter = f"""<g id="stars" transform="translate({x} 127)">
    <title>{count} GitHub stars</title>
    <path d="M0-8 2.4-2.7 8-2 4 2 5 7 0 4.5-5 7-4 2-8-2-2.4-2.7Z" fill="{gold}"/>
    <text x="14" y="5" font-family="Consolas, monospace" font-size="13" fill="{label}">{count}</text>
  </g>"""
            updated, matches = re.subn(r'<g id="stars".*?</g>', counter, svg, flags=re.DOTALL)
            if matches != 1:
                raise ValueError(f"Expected one star counter in {path}")
            if updated != svg:
                path.write_text(updated, encoding="utf-8")


def build_sparkline_points(values: list[int]) -> str:
    """Convert numeric series into SVG polyline coordinates within cell 2."""
    if not values:
        values = [0] * 8
    if len(values) == 1:
        values = values * 2
    min_v, max_v = min(values), max(values)
    x_start, x_end = 286.0, 386.0
    y_bottom, y_top = 289.0, 262.0
    pts: list[str] = []
    for idx, val in enumerate(values):
        x = x_start + (x_end - x_start) * idx / (len(values) - 1)
        if max_v == min_v:
            y = 282.0 if val == 0 else 274.0
        else:
            norm = (val - min_v) / (max_v - min_v)
            y = y_bottom - norm * (y_bottom - y_top)
        pts.append(f"{x:.1f},{y:.1f}")
    return " ".join(pts)


def short_lang(name: str) -> str:
    """Abbreviate long language names so the 4-item legend fits cleanly."""
    aliases = {
        "TypeScript": "TS",
        "JavaScript": "JS",
        "Python": "Py",
        "Kotlin": "Kt",
        "Shell": "Bash",
        "PowerShell": "PS",
        "Dockerfile": "Dkr",
        "Makefile": "Mk",
    }
    return aliases.get(name, name[:4])


def render_dashboard_svg(config: dict, stats: dict, mode: str) -> str:
    """Render either the dark or light Neofetch dashboard SVG."""
    theme_name = config.get("theme", "github")
    palette = THEMES.get(theme_name, THEMES["github"])[mode]
    term = config["terminal"]
    username = config["username"]
    handle_lower = username.lower()
    cursor_x = round(41 + len(term["prompt"]) * 7.8 + 4)

    info_rows = config.get("neofetch", [])[:5]
    info_markup = "\n".join(
        f'    <text fill="{palette["accent"]}" x="306" y="{115 + idx * 21}" font-weight="700">{html.escape(row["key"])}</text>\n'
        f'    <text fill="{palette["text"]}" x="404" y="{115 + idx * 21}">{html.escape(row["value"])}</text>'
        for idx, row in enumerate(info_rows)
    )

    swatches = "\n".join(
        f'    <rect x="{50 + idx * 26}" y="196" width="22" height="12" rx="2.5" fill="{color}" />'
        for idx, color in enumerate(palette["palette"])
    )

    langs = stats.get("top_languages") or config["fallback_stats"]["top_languages"]
    langs = langs[:4]
    total_pct = sum(max(0, int(item["pct"])) for item in langs) or 100
    bar_x = 606.0
    bar_total_w = 216.0
    bar_rects: list[str] = []
    legend_items: list[str] = []
    legend_x = 609.0

    for idx, item in enumerate(langs):
        color = item.get("color") or palette["langs"][idx % len(palette["langs"])]
        if idx == len(langs) - 1:
            width = max(0.0, 606.0 + bar_total_w - bar_x)
        else:
            width = bar_total_w * (int(item["pct"]) / total_pct)
        bar_rects.append(f'      <rect x="{bar_x:.1f}" y="274" width="{width:.1f}" height="8" fill="{color}" />')
        bar_x += width

        label = f'{short_lang(item["name"])} {int(item["pct"])}%'
        legend_items.append(
            f'  <circle cx="{legend_x:.1f}" cy="300" r="3.2" fill="{color}" />\n'
            f'  <text fill="{palette["muted"]}" x="{legend_x + 7:.1f}" y="303.5" font-size="9.5">{html.escape(label)}</text>'
        )
        legend_x += 56.0 if len(langs) >= 4 else 68.0

    repo_count = int(stats["public_repos"])
    sparkline_pts = build_sparkline_points(stats.get("sparkline", []))

    return f'''<svg viewBox="0 0 860 335" width="860" height="335" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{html.escape(username)} GitHub Profile Neofetch Dashboard" style="font-family: ui-monospace, 'Cascadia Code', 'JetBrains Mono', Consolas, monospace;">
  <defs>
    <style>
      @keyframes blink {{
        0%, 49% {{ opacity: 1; }}
        50%, 100% {{ opacity: 0; }}
      }}
      @keyframes pulseDot {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.35; }}
      }}
      .cursor {{ animation: blink 1.1s step-end infinite; }}
      .pulse {{ animation: pulseDot 2.4s ease-in-out infinite; }}
    </style>
    <clipPath id="lang-bar-clip">
      <rect x="606" y="274" width="216" height="8" rx="4" />
    </clipPath>
  </defs>

  <!-- Terminal Window Frame -->
  <rect x="1" y="1" width="858" height="333" rx="12" fill="{palette["bg"]}" stroke="{palette["border"]}" stroke-width="1.5" />
  <path d="M 1.75 13 A 11.25 11.25 0 0 1 13 1.75 L 847 1.75 A 11.25 11.25 0 0 1 858.25 13 L 858.25 34 L 1.75 34 Z" fill="{palette["header_bg"]}" />
  <line x1="1" y1="34" x2="859" y2="34" stroke="{palette["border"]}" stroke-width="1" />

  <!-- Window Dots -->
  <circle cx="20" cy="17.5" r="4.8" fill="{palette["dots"][0]}" />
  <circle cx="36" cy="17.5" r="4.8" fill="{palette["dots"][1]}" />
  <circle cx="52" cy="17.5" r="4.8" fill="{palette["dots"][2]}" />

  <!-- Terminal Title -->
  <text x="430" y="21.5" text-anchor="middle" font-size="11.5" font-weight="500" fill="{palette["muted"]}">{html.escape(term["title"])}</text>

  <!-- Auto-Sync Pill -->
  <rect x="684" y="7.5" width="160" height="20" rx="10" fill="{palette["pill_bg"]}" stroke="{palette["pill_border"]}" stroke-width="1" />
  <circle class="pulse" cx="697" cy="17.5" r="3.5" fill="{palette["pill_text"]}" />
  <text x="706" y="21" font-size="9.5" font-weight="600" letter-spacing="0.4" fill="{palette["pill_text"]}">AUTO-SYNC · GH ACTIONS</text>

  <!-- Prompt Line -->
  <text x="24" y="56" font-size="13" font-weight="700" fill="{palette["accent2"]}">❯</text>
  <text x="41" y="56" font-size="13" font-weight="500" fill="{palette["text"]}">{html.escape(term["prompt"])}</text>
  <rect class="cursor" x="{cursor_x}" y="43.5" width="8" height="14.5" rx="1" fill="{palette["accent"]}" />

  <!-- Left Column: Geometric Terminal Emblem + Swatches -->
  <g transform="translate(88, 72)">
    <rect x="0" y="0" width="128" height="92" rx="10" fill="{palette["card_bg"]}" stroke="{palette["card_border"]}" stroke-width="1.5" />
    <line x1="0" y1="18" x2="128" y2="18" stroke="{palette["card_border"]}" stroke-width="1" />
    <circle cx="12" cy="9" r="2.4" fill="{palette["dots"][0]}" />
    <circle cx="20.5" cy="9" r="2.4" fill="{palette["dots"][1]}" />
    <circle cx="29" cy="9" r="2.4" fill="{palette["dots"][2]}" />
    <text x="118" y="12.5" text-anchor="end" font-size="8.5" font-weight="600" fill="{palette["muted"]}">{html.escape(term["tag"])}</text>
    <path d="M 34 38 L 56 53 L 34 68" fill="none" stroke="{palette["accent"]}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round" />
    <rect x="66" y="63" width="28" height="5.5" rx="2" fill="{palette["accent2"]}" />
    <text x="64" y="84" text-anchor="middle" font-size="8.5" letter-spacing="2" fill="{palette["muted"]}">{html.escape(term["emblem_label"])}</text>
  </g>

  <text x="152" y="185" text-anchor="middle" font-size="12.5" font-weight="700" fill="{palette["text"]}">@{html.escape(username)}</text>

  <!-- 8-Color Neofetch Palette Strip -->
  <g>
{swatches}
  </g>

  <line x1="286" y1="72" x2="286" y2="212" stroke="{palette["border"]}" stroke-width="1" stroke-dasharray="3 3" />

  <!-- Right Column: General Profile Neofetch Sysinfo -->
  <text x="306" y="86" font-size="13.5" font-weight="700" fill="{palette["accent"]}">{html.escape(handle_lower)}<tspan fill="{palette["muted"]}">@</tspan>github</text>
  <line x1="306" y1="94" x2="836" y2="94" stroke="{palette["border"]}" stroke-width="1" />

  <g font-size="12.5">
{info_markup}
  </g>

  <!-- Bottom Metrics Strip Divider -->
  <line x1="24" y1="224" x2="836" y2="224" stroke="{palette["border"]}" stroke-width="1" />

  <!-- Cell 1: Repositories -->
  <rect x="24" y="236" width="170" height="80" rx="8" fill="{palette["card_bg"]}" stroke="{palette["card_border"]}" stroke-width="1" />
  <text x="38" y="254" font-size="9.5" font-weight="700" letter-spacing="0.8" fill="{palette["muted"]}">REPOSITORIES</text>
  <text x="38" y="285" font-size="21" font-weight="700" fill="{palette["text"]}">{repo_count} <tspan font-size="11.5" font-weight="500" fill="{palette["muted"]}">public</tspan></text>
  <text x="38" y="304" font-size="10" fill="{palette["muted"]}">Profile-wide overview</text>

  <!-- Cell 2: Commits (12M) -->
  <rect x="206" y="236" width="196" height="80" rx="8" fill="{palette["card_bg"]}" stroke="{palette["card_border"]}" stroke-width="1" />
  <text x="220" y="254" font-size="9.5" font-weight="700" letter-spacing="0.8" fill="{palette["muted"]}">COMMITS (12M)</text>
  <text x="220" y="285" font-size="21" font-weight="700" fill="{palette["text"]}">{int(stats["commits_12m"])}</text>
  <polyline fill="none" stroke="{palette["accent2"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" points="{sparkline_pts}" />
  <text x="220" y="304" font-size="10" fill="{palette["muted"]}">Last 8 weeks trend</text>

  <!-- Cell 3: Activity / Streak -->
  <rect x="414" y="236" width="166" height="80" rx="8" fill="{palette["card_bg"]}" stroke="{palette["card_border"]}" stroke-width="1" />
  <text x="428" y="254" font-size="9.5" font-weight="700" letter-spacing="0.8" fill="{palette["muted"]}">ACTIVITY</text>
  <text x="428" y="285" font-size="21" font-weight="700" fill="{palette["text"]}">{int(stats["streak_days"])}d <tspan font-size="11.5" font-weight="500" fill="{palette["muted"]}">streak</tspan></text>
  <text x="428" y="304" font-size="10" fill="{palette["muted"]}">Synced every 6h</text>

  <!-- Cell 4: Top Languages -->
  <rect x="592" y="236" width="244" height="80" rx="8" fill="{palette["card_bg"]}" stroke="{palette["card_border"]}" stroke-width="1" />
  <text x="606" y="254" font-size="9.5" font-weight="700" letter-spacing="0.8" fill="{palette["muted"]}">TOP LANGUAGES</text>
  <g clip-path="url(#lang-bar-clip)">
{chr(10).join(bar_rects)}
  </g>
{chr(10).join(legend_items)}
</svg>
'''


def _escape_shields_segment(text: str) -> str:
    return urllib.parse.quote(text.replace("-", "--").replace("_", "__"), safe="")


def build_badge_url(badge: dict) -> str:
    """Build a Shields.io flat badge URL, embedding custom SVGs when needed."""
    label = _escape_shields_segment(badge["name"])
    color = badge["color"].lstrip("#")
    if "custom_icon" in badge:
        raw_svg = CUSTOM_ICONS[badge["custom_icon"]].encode("utf-8")
        b64 = base64.b64encode(raw_svg).decode("ascii")
        logo_param = "data:image/svg%2Bxml;base64," + urllib.parse.quote(b64, safe="")
        return f"https://img.shields.io/badge/{label}-{color}?style=flat&logo={logo_param}"

    logo = urllib.parse.quote(badge["logo"], safe="")
    logo_color = badge.get("logo_color", "white")
    return f"https://img.shields.io/badge/{label}-{color}?style=flat&logo={logo}&logoColor={logo_color}"


def render_stack_table(stack_groups: list[dict]) -> str:
    """Render the 2x2 Shields.io HTML table synced from profile.json."""
    rows: list[str] = []
    for row_idx in range(0, len(stack_groups), 2):
        cells: list[str] = []
        for group in stack_groups[row_idx : row_idx + 2]:
            tags = [
                f'<img height="25" alt="{html.escape(item["name"])}" src="{build_badge_url(item)}" />'
                for item in group["items"]
            ]
            if len(tags) > 4:
                mid = (len(tags) + 1) // 2
                imgs = "\n      ".join(tags[:mid]) + "\n      <br />\n      " + "\n      ".join(tags[mid:])
            else:
                imgs = "\n      ".join(tags)
            cells.append(
                f'    <td align="center" width="440">\n'
                f'      <img src="./assets/{group["icon"]}.svg" height="20" alt="" align="absmiddle" /> <b>{html.escape(group["title"])}</b><br />\n'
                f'      {imgs}\n'
                f'    </td>'
            )
        rows.append("  <tr>\n" + "\n".join(cells) + "\n  </tr>")
    return "<table>\n" + "\n".join(rows) + "\n</table>"


def sync_readme_stack(config: dict) -> None:
    """Update the <!-- STACK:START --> ... <!-- STACK:END --> block in README.md."""
    if not README_PATH.exists():
        return
    content = README_PATH.read_text(encoding="utf-8")
    pattern = re.compile(r"<!-- STACK:START -->.*?<!-- STACK:END -->", re.DOTALL)
    if not pattern.search(content):
        return
    replacement = f"<!-- STACK:START -->\n{render_stack_table(config['stack'])}\n<!-- STACK:END -->"
    updated = pattern.sub(lambda _: replacement, content, count=1)
    if updated != content:
        README_PATH.write_text(updated, encoding="utf-8")


def main() -> int:
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    offline = "--offline" in sys.argv
    token = os.environ.get("GITHUB_TOKEN", "").strip()

    stats = dict(config["fallback_stats"])
    if token and not offline:
        try:
            live = fetch_github_stats(config["username"], token)
            if live:
                if not live.get("top_languages"):
                    live["top_languages"] = stats["top_languages"]
                stats = live
        except (urllib.error.URLError, RuntimeError, ValueError) as exc:
            print(f"Warning: falling back to cached stats ({exc})", file=sys.stderr)

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    (ASSETS_DIR / "dashboard-dark.svg").write_text(render_dashboard_svg(config, stats, "dark"), encoding="utf-8")
    (ASSETS_DIR / "dashboard-light.svg").write_text(render_dashboard_svg(config, stats, "light"), encoding="utf-8")
    sync_project_stars(stats.get("stars", {}))
    sync_readme_stack(config)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

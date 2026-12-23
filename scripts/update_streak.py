#!/usr/bin/env python3
"""
Daily Greening GitHub Updater
Increments the day counter (1 -> infinity) in data.json every day at 10:00 AM (UTC+7),
and regenerates assets/banner.svg and README.md.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT_DIR / "data.json"
BANNER_PATH = ROOT_DIR / "assets" / "banner.svg"
README_PATH = ROOT_DIR / "README.md"

TZ_UTC7 = timezone(timedelta(hours=7), name="UTC+7")
SHADES = ["#0e4429", "#006d32", "#26a641", "#39d353"]
MILESTONES = [
    (7, "🌱 One-Week Streak", "7 Days"),
    (30, "🌿 One-Month Green", "30 Days"),
    (100, "🌳 Triple-Digit Club", "100 Days"),
    (365, "🌲 Full Year of Green", "365 Days"),
    (1000, "👑 Thousand-Day Legend", "1,000 Days"),
]


def format_int(value: int) -> str:
    """Format integer with standard English comma thousand separator."""
    return f"{value:,}"


def build_progress_bar(current: int, target: int, length: int = 10) -> str:
    filled = min(length, int((current / target) * length))
    if current > 0 and filled == 0:
        filled = 1
    return "🟩" * filled + "⬜" * (length - filled)


def generate_svg(day: int, started_at: str, updated_short: str) -> str:
    day_fmt = format_int(day)
    hero_text = f"DAY {day_fmt}"
    if len(hero_text) <= 10:
        hero_size = 54
    elif len(hero_text) <= 14:
        hero_size = 46
    elif len(hero_text) <= 18:
        hero_size = 38
    else:
        hero_size = 30

    total_cells = 14 * 7  # 98 cells
    active_idx = (day - 1) % total_cells
    cycle = ((day - 1) // total_cells) + 1
    pos_in_cycle = active_idx + 1

    cells_svg: list[str] = []
    for col in range(14):
        for row in range(7):
            idx = col * 7 + row
            x = 520 + col * 19
            y = 78 + row * 19
            if idx == active_idx:
                cells_svg.append(
                    f'    <rect x="{x}" y="{y}" width="14" height="14" rx="3" '
                    f'fill="#39d353" stroke="#7ee787" stroke-width="1.8" class="today-cell" />'
                )
            elif idx < active_idx:
                shade = SHADES[(idx * 3 + row + day) % len(SHADES)]
                cells_svg.append(
                    f'    <rect x="{x}" y="{y}" width="14" height="14" rx="3" fill="{shade}" />'
                )
            else:
                empty_fill = "#161b22" if cycle == 1 else "#0e4429"
                cells_svg.append(
                    f'    <rect x="{x}" y="{y}" width="14" height="14" rx="3" fill="{empty_fill}" />'
                )

    cells_block = "\n".join(cells_svg)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 310" width="840" height="310" role="img" aria-label="Day {day_fmt} of greening my GitHub">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0d1117" />
      <stop offset="55%" stop-color="#111820" />
      <stop offset="100%" stop-color="#0a1f14" />
    </linearGradient>
    <linearGradient id="borderGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#238636" />
      <stop offset="50%" stop-color="#30363d" />
      <stop offset="100%" stop-color="#3fb950" />
    </linearGradient>
    <linearGradient id="heroGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#7ee787" />
      <stop offset="50%" stop-color="#3fb950" />
      <stop offset="100%" stop-color="#2ea043" />
    </linearGradient>
    <radialGradient id="glowGrad" cx="25%" cy="45%" r="45%">
      <stop offset="0%" stop-color="#2ea043" stop-opacity="0.20" />
      <stop offset="100%" stop-color="#0d1117" stop-opacity="0" />
    </radialGradient>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace; }}
      @keyframes pulseDot {{
        0%, 100% {{ opacity: 1; transform: scale(1); }}
        50% {{ opacity: 0.45; transform: scale(0.85); }}
      }}
      @keyframes pulseCell {{
        0%, 100% {{ opacity: 1; stroke-width: 1.8; }}
        50% {{ opacity: 0.72; stroke-width: 0.8; }}
      }}
      .live-dot {{
        animation: pulseDot 2.2s ease-in-out infinite;
        transform-origin: 58px 48px;
      }}
      .today-cell {{
        animation: pulseCell 2s ease-in-out infinite;
      }}
    </style>
  </defs>

  <!-- Main Card -->
  <rect x="2" y="2" width="836" height="306" rx="18" fill="url(#bgGrad)" stroke="url(#borderGrad)" stroke-width="1.5" />
  <rect x="2" y="2" width="836" height="306" rx="18" fill="url(#glowGrad)" />

  <!-- Status Pill -->
  <rect x="42" y="34" width="276" height="28" rx="14" fill="#12261e" stroke="#238636" stroke-width="1" />
  <circle cx="58" cy="48" r="4.5" fill="#3fb950" class="live-dot" />
  <text x="72" y="52" class="mono" font-size="11" font-weight="700" fill="#56d364" letter-spacing="0.5">AUTO-GREENING • 10:00 AM (UTC+7)</text>

  <!-- Hero Counter -->
  <text x="42" y="98" class="sans" font-size="13.5" font-weight="600" fill="#8b949e" letter-spacing="2">CURRENTLY ON</text>
  <text x="42" y="160" class="sans" font-size="{hero_size}" font-weight="800" fill="url(#heroGrad)">{hero_text}</text>
  <text x="42" y="196" class="sans" font-size="19.5" font-weight="500" fill="#e6edf3">of greening my GitHub 🌱</text>

  <!-- Divider -->
  <line x1="42" y1="226" x2="468" y2="226" stroke="#21262d" stroke-width="1" />

  <!-- Footer Metadata -->
  <text x="42" y="250" class="sans" font-size="10.5" font-weight="600" fill="#8b949e" letter-spacing="1">STARTED ON</text>
  <text x="42" y="271" class="mono" font-size="12.5" font-weight="700" fill="#c9d1d9">{started_at}</text>

  <text x="172" y="250" class="sans" font-size="10.5" font-weight="600" fill="#8b949e" letter-spacing="1">LAST UPDATED</text>
  <text x="172" y="271" class="mono" font-size="12.5" font-weight="700" fill="#c9d1d9">{updated_short}</text>

  <text x="376" y="250" class="sans" font-size="10.5" font-weight="600" fill="#8b949e" letter-spacing="1">TARGET</text>
  <text x="376" y="271" class="mono" font-size="12.5" font-weight="700" fill="#56d364">∞ INFINITY</text>

  <!-- Right Contribution Grid Panel -->
  <rect x="500" y="34" width="302" height="242" rx="14" fill="#090d13" stroke="#21262d" stroke-width="1" />
  <text x="520" y="60" class="sans" font-size="12.5" font-weight="600" fill="#c9d1d9">Contribution Progress</text>
  <text x="781" y="60" text-anchor="end" class="mono" font-size="12" font-weight="700" fill="#3fb950">Day #{day_fmt}</text>

  <!-- 14x7 Contribution Cells -->
  <g>
{cells_block}
  </g>

  <!-- Legend -->
  <text x="520" y="247" class="sans" font-size="11" fill="#8b949e">Cycle #{cycle} ({pos_in_cycle}/98)</text>
  <text x="647" y="247" class="sans" font-size="11" fill="#8b949e">Less</text>
  <rect x="677" y="237" width="11" height="11" rx="2.5" fill="#161b22" />
  <rect x="692" y="237" width="11" height="11" rx="2.5" fill="#0e4429" />
  <rect x="707" y="237" width="11" height="11" rx="2.5" fill="#006d32" />
  <rect x="722" y="237" width="11" height="11" rx="2.5" fill="#26a641" />
  <rect x="737" y="237" width="11" height="11" rx="2.5" fill="#39d353" />
  <text x="754" y="247" class="sans" font-size="11" fill="#8b949e">More</text>
</svg>
"""


def generate_readme(data: dict) -> str:
    day = int(data["day"])
    day_fmt = format_int(day)
    day_badge = day_fmt.replace(",", "%2C")
    started_at = data["started_at"]
    last_updated_at = data["last_updated_at"]
    json_preview = json.dumps(data, indent=2, ensure_ascii=False)

    milestone_rows: list[str] = []
    for target, title, target_label in MILESTONES:
        bar = build_progress_bar(day, target)
        if day >= target:
            status_html = "<b>✅ Unlocked!</b>"
        else:
            pct = min(99, int((day / target) * 100))
            status_html = f"<code>{day_fmt} / {target_label}</code> ({pct}%)"
        milestone_rows.append(
            f"    <tr>\n"
            f"      <td><b>{title}</b></td>\n"
            f"      <td align=\"center\"><code>{target_label}</code></td>\n"
            f"      <td align=\"center\">{bar}</td>\n"
            f"      <td align=\"center\">{status_html}</td>\n"
            f"    </tr>"
        )
    milestones_html = "\n".join(milestone_rows)

    return f"""<div align="center">

  <img src="./assets/banner.svg" alt="Day {day_fmt} of greening my GitHub" width="100%" />

  <br />
  <br />

  <p>
    <img src="https://img.shields.io/badge/Streak-Day%20{day_badge}-2ea043?style=for-the-badge&logo=github&logoColor=white" alt="Streak Day {day_fmt}" />
    <img src="https://img.shields.io/badge/Schedule-10%3A00%20AM%20(UTC%2B7)-1f6feb?style=for-the-badge&logo=githubactions&logoColor=white" alt="Schedule 10:00 AM UTC+7" />
    <img src="https://img.shields.io/badge/Target-%E2%88%9E%20Infinity-8957e5?style=for-the-badge" alt="Target Infinity" />
  </p>

  <h2>🌱 Today is <kbd>Day {day_fmt}</kbd> of greening my GitHub!</h2>

  <p>
    <i>"Turning the contribution graph green one day at a time — automated daily at 10:00 AM (UTC+7) to infinity."</i>
  </p>

</div>

<hr />

<div align="center">
  <h3>📊 Greening Stats</h3>

  <table>
    <thead>
      <tr>
        <th align="center">🔥 Current Streak</th>
        <th align="center">📅 Started On</th>
        <th align="center">🕙 Last Updated</th>
        <th align="center">⏰ Daily Schedule</th>
        <th align="center">♾️ Target</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td align="center"><b>Day {day_fmt}</b></td>
        <td align="center"><code>{started_at}</code></td>
        <td align="center"><code>{last_updated_at}</code></td>
        <td align="center">Every Day • <b>10:00 AM (UTC+7)</b></td>
        <td align="center"><b>∞ Infinity</b></td>
      </tr>
    </tbody>
  </table>
</div>

<div align="center">
  <h3>🏆 Streak Milestones</h3>

  <table>
    <thead>
      <tr>
        <th align="left">Milestone</th>
        <th align="center">Target</th>
        <th align="center">Progress</th>
        <th align="center">Status</th>
      </tr>
    </thead>
    <tbody>
{milestones_html}
    </tbody>
  </table>
</div>

<hr />

<details open>
  <summary><b>📦 Live JSON State (<a href="./data.json"><code>data.json</code></a>)</b></summary>
  <br />

```json
{json_preview}
```

</details>

<div align="center">
  <sub>🤖 Automatically updated by <a href="./.github/workflows/greening.yml">GitHub Actions</a> every day at 10:00 AM (UTC+7)</sub>
</div>
"""


def main() -> None:
    now_local = datetime.now(TZ_UTC7)
    today_str = now_local.strftime("%Y-%m-%d")
    timestamp_full = now_local.strftime("%Y-%m-%d %H:%M:%S UTC+7")
    timestamp_short = now_local.strftime("%Y-%m-%d %H:%M UTC+7")

    force_increment = os.environ.get("FORCE_INCREMENT", "false").lower() == "true"

    if DATA_PATH.exists():
        current = json.loads(DATA_PATH.read_text(encoding="utf-8"))
        day = int(current.get("day", 0))
        started_at = current.get("started_at", today_str)
        last_updated_date = current.get("last_updated_date", "")

        if force_increment or last_updated_date != today_str:
            day += 1
            last_updated_date = today_str
    else:
        day = 1
        started_at = today_str
        last_updated_date = today_str

    updated_data = {
        "day": day,
        "started_at": started_at,
        "last_updated_date": last_updated_date,
        "last_updated_at": timestamp_full,
        "timezone": "Asia/Jakarta",
        "schedule": "10:00 AM (UTC+7)",
        "target": "infinity",
    }

    DATA_PATH.write_text(
        json.dumps(updated_data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    BANNER_PATH.parent.mkdir(parents=True, exist_ok=True)
    BANNER_PATH.write_text(
        generate_svg(day=day, started_at=started_at, updated_short=timestamp_short),
        encoding="utf-8",
    )

    README_PATH.write_text(generate_readme(updated_data), encoding="utf-8")
    print(f"Updated successfully: Day {day} ({timestamp_full})")


if __name__ == "__main__":
    main()

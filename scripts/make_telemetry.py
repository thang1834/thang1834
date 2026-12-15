#!/usr/bin/env python3
"""Generate Mission Telemetry SVG from public contribution calendar."""
import collections
import datetime
import json
import math
import os
import re
import sys
import urllib.request

USER = "thang1834"
FALLBACK_MONTHS = {1: 165, 2: 23, 3: 9, 4: 27, 5: 168, 6: 149, 7: 119,
                   8: 35, 9: 28, 10: 229, 11: 4678, 12: 1096}
FALLBACK = {"total": 6809, "active": 153, "longest": 32, "prs_merged": 993,
            "followers": 24, "years": 4}


def fetch():
    months = dict(FALLBACK_MONTHS)
    stats = dict(FALLBACK)
    try:
        req = urllib.request.Request(
            f"https://github.com/users/{USER}/contributions",
            headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=30).read().decode()
        pairs = re.findall(
            r'data-date="(\d{4}-\d{2}-\d{2})" id="contribution-day-component-[^"]+".*?>(No|\d+) contributions? on',
            html, re.S)
        days = sorted((datetime.date.fromisoformat(d), 0 if n == "No" else int(n))
                      for d, n in pairs)
        if len(days) > 300:
            months = dict(collections.Counter())
            m = collections.Counter()
            for d, v in days:
                m[d.month] += v
            months = {i: m.get(i, 0) for i in range(1, 13)}
            stats["total"] = sum(v for _, v in days)
            stats["active"] = sum(1 for _, v in days if v > 0)
            best = cur = 0
            for _, v in days:
                cur = cur + 1 if v > 0 else 0
                best = max(best, cur)
            stats["longest"] = best
    except Exception as e:
        print("contributions fallback:", e)
    if os.environ.get("PRS_MERGED"):
        stats["prs_merged"] = int(os.environ["PRS_MERGED"])
    # Followers from the public API so CREW stays fresh like the hero card;
    # FALLBACK only covers offline runs.
    try:
        headers = {"Accept": "application/vnd.github+json",
                   "User-Agent": "profile-telemetry"}
        if os.environ.get("GITHUB_TOKEN"):
            headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
        req = urllib.request.Request(
            f"https://api.github.com/users/{USER}", headers=headers)
        with urllib.request.urlopen(req, timeout=20) as r:
            stats["followers"] = json.load(r)["followers"]
    except Exception as e:
        print("followers fallback:", e)
    return months, stats


def telemetry(months, s, dark=True):
    W, H = 1200, 520
    if dark:
        bg, ink, sub, line, accent, fill = "#050a14", "#e6f2fb", "#7d9bb5", "#17324a", "#7cc7e8", "#7cc7e8"
    else:
        bg, ink, sub, line, accent, fill = "#f6f8fa", "#10222e", "#4d6a7a", "#c3d5df", "#0969da", "#0969da"
    cx, cy, R = 300, 272, 158
    names = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    maxv = max(months.values()) or 1

    def pt(month, frac):
        # JAN at right, going counterclockwise like the reference orbit
        ang = math.radians(-(month - 1) * 30)
        return cx + R * frac * math.cos(ang), cy + R * frac * math.sin(ang)

    rings = []
    for frac in (0.25, 0.5, 0.75, 1.0):
        pts = " ".join(f"{pt(m, frac)[0]:.1f},{pt(m, frac)[1]:.1f}" for m in range(1, 13))
        rings.append(f'<polygon points="{pts}" fill="none" stroke="{line}" stroke-width="1"/>')
    spokes, labels = [], []
    for m in range(1, 13):
        x, y = pt(m, 1.0)
        spokes.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="{line}" stroke-width="1"/>')
        lx, ly = pt(m, 1.14)
        labels.append(f'<text x="{lx:.0f}" y="{ly + 4:.0f}" text-anchor="middle" font-family="Consolas, monospace" font-size="13" letter-spacing="2" fill="{sub}">{names[m-1]}</text>')
    # sqrt scale so one huge month does not flatten the rest
    poly = " ".join(
        f"{pt(m, 0.06 + 0.94 * math.sqrt(months[m] / maxv))[0]:.1f},{pt(m, 0.06 + 0.94 * math.sqrt(months[m] / maxv))[1]:.1f}"
        for m in range(1, 13))
    peak_m = max(months, key=months.get)
    px, py = pt(peak_m, 0.06 + 0.94 * math.sqrt(months[peak_m] / maxv))

    def corner(x, y, dx, dy):
        return f'<path d="M {x + dx * 18} {y} L {x} {y} L {x} {y + dy * 18}" fill="none" stroke="{accent}" stroke-width="2"/>'

    cells = [
        ("DISTANCE", f"{s['total']:,}", "CONTRIBUTIONS · 12 MO"),
        ("TIME IN ORBIT", f"{s['active']}", "ACTIVE DAYS"),
        ("LONGEST BURN", f"{s['longest']}", "DAY STREAK"),
        ("PAYLOAD", f"{s['prs_merged']:,}", "PRS MERGED"),
    ] if os.environ.get("LANG") != "vi" else [
        ("QUÃNG ĐƯỜNG", f"{s['total']:,}", "ĐÓNG GÓP · 12 THÁNG"),
        ("THỜI GIAN QUỸ ĐẠO", f"{s['active']}", "NGÀY HOẠT ĐỘNG"),
        ("CHUỖI DÀI NHẤT", f"{s['longest']}", "NGÀY LIÊN TỤC"),
        ("TẢI TRỌNG", f"{s['prs_merged']:,}", "PR ĐÃ GỘP"),
    ]
    cell_svg = []
    for i, (label, val, unit) in enumerate(cells):
        x = 610 + (i % 2) * 290
        y = 140 + (i // 2) * 150
        cell_svg.append(corner(x - 14, y - 34, 1, 1))
        cell_svg.append(corner(x + 238, y - 34, -1, 1))
        cell_svg.append(corner(x - 14, y + 62, 1, -1))
        cell_svg.append(corner(x + 238, y + 62, -1, -1))
        cell_svg.append(f'<text x="{x}" y="{y - 12}" font-family="Consolas, monospace" font-size="13" letter-spacing="3" fill="{sub}">{label}</text>')
        cell_svg.append(f'<text x="{x}" y="{y + 30}" font-family="Arial, sans-serif" font-size="42" font-weight="300" fill="{ink}">{val}</text>')
        cell_svg.append(f'<text x="{x}" y="{y + 54}" font-family="Consolas, monospace" font-size="10.5" letter-spacing="1" fill="{accent}">{unit}</text>')

    stack = [("RUST", 0.34, "#a8d8f0"), ("PYTHON", 0.30, "#6fb3d9"),
             ("VUE / TS", 0.22, "#4a86ad"), ("GO · JAVA", 0.14, "#2c5a7c")]
    if not dark:
        stack = [("RUST", 0.34, "#0969da"), ("PYTHON", 0.30, "#3d8bfd"),
                 ("VUE / TS", 0.22, "#6ea8fe"), ("GO · JAVA", 0.14, "#9ec5fe")]
    bar, bx = [], 586
    for name, frac, color in stack:
        w = 542 * frac
        bar.append(f'<rect x="{bx:.0f}" y="428" width="{w - 3:.0f}" height="14" fill="{color}"/>')
        bar.append(f'<text x="{bx:.0f}" y="464" font-family="Consolas, monospace" font-size="12" letter-spacing="2" fill="{sub}">{name}</text>')
        bx += w

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" rx="18" fill="{bg}"/>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="none" stroke="{line}" stroke-width="1.5"/>
{corner(28, 28, 1, 1)}{corner(W - 28, 28, -1, 1)}{corner(28, H - 28, 1, -1)}{corner(W - 28, H - 28, -1, -1)}
<text x="56" y="64" font-family="Consolas, monospace" font-size="16" letter-spacing="5" fill="{accent}">{"TELEMETRY NHIỆM VỤ" if os.environ.get("LANG")=="vi" else "MISSION TELEMETRY"}</text>
<line x1="56" y1="82" x2="{W - 56}" y2="82" stroke="{line}" stroke-width="1"/>
{''.join(rings)}{''.join(spokes)}
<polygon points="{poly}" fill="{fill}" fill-opacity="0.14" stroke="{accent}" stroke-width="2.5" stroke-linejoin="round"/>
<circle cx="{px:.0f}" cy="{py:.0f}" r="6" fill="{bg}" stroke="{accent}" stroke-width="2.5"/>
{''.join(labels)}
<text x="{cx}" y="{H - 34}" text-anchor="middle" font-family="Consolas, monospace" font-size="12" letter-spacing="3" fill="{sub}">ORBIT · CONTRIBUTIONS PER MONTH</text>
{''.join(cell_svg)}
<text x="586" y="412" font-family="Consolas, monospace" font-size="13" letter-spacing="4" fill="{sub}">{"THÀNH PHẦN STACK CHÍNH" if os.environ.get("LANG")=="vi" else "CORE STACK COMPOSITION"}</text>
{''.join(bar)}
</svg>'''


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    months, stats = fetch()
    print("months:", months)
    print("stats:", stats)
    for dark, name in [(True, "telemetry-dark.svg"), (False, "telemetry-light.svg")]:
        with open(os.path.join(out, name), "w", encoding="utf-8") as f:
            f.write(telemetry(months, stats, dark=dark))
        print("wrote", name)


if __name__ == "__main__":
    main()

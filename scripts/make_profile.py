#!/usr/bin/env python3
"""Combine hero + stack + telemetry + pacman into one profile SVG."""
import os
import re
import sys

import make_hero
import make_stack
import make_telemetry


def inner(svg, prefix):
    body = re.sub(r'^<svg[^>]*>', '', svg.strip())
    body = re.sub(r'</svg>$', '', body.strip())
    # namespace ids per section to avoid collisions
    for idv in set(re.findall(r'id="([^"]+)"', body)):
        body = body.replace(f'id="{idv}"', f'id="{prefix}-{idv}"')
        body = body.replace(f'url(#{idv})', f'url(#{prefix}-{idv})')
    # seamless: drop per-section card borders/backgrounds, one panel only
    body = re.sub(r'<rect[^>]*fill="none" stroke="[^"]*"[^>]*/>', '', body)
    body = re.sub(r'<rect width="1200" height="\d+" rx="18" fill="[^"]*"/>', '', body)
    return body


def profile(dark=True):
    stats = make_hero.fetch_stats()
    months, tstats = make_telemetry.fetch()
    avatar = next(p for p in ["assets/avatar.png", "avatar.png", "scripts/../assets/avatar.png"] if os.path.exists(p))
    hero = inner(make_hero.hero(stats, avatar, dark=dark), "hero")
    stack = inner(make_stack.stack(dark=dark), "stack")
    telem = inner(make_telemetry.telemetry(months, tstats, dark=dark), "telem")
    y_stack, y_telem, y_pac = 548, 948, 1496
    pac_url = ("https://raw.githubusercontent.com/thang1834/thang1834/pacman-output/"
               + ("pacman-contribution-graph-dark.svg" if dark else "pacman-contribution-graph.svg"))
    pac_svg = ""
    try:
        import urllib.request
        raw = urllib.request.urlopen(pac_url, timeout=20).read().decode()
        vb = re.search(r'viewBox="([^"]+)"', raw)
        wm = re.search(r'<svg width="(\d+)" height="(\d+)"', raw)
        view = vb.group(1) if vb else (f"0 0 {wm.group(1)} {wm.group(2)}" if wm else "0 0 1166 184")
        if dark:
            raw = raw.replace('fill="#0d1117"', 'fill="#050a14"')
        pac_svg = (f'<svg x="56" y="{y_pac + 28}" width="1088" height="172" '
                   f'viewBox="{view}" preserveAspectRatio="xMidYMid meet">'
                   + inner(raw, "pac") + "</svg>")
    except Exception as e:
        print("pacman fetch failed:", e)
    bg = "#050a14" if dark else "#f6f8fa"
    sub = "#7d9bb5" if dark else "#4d6a7a"
    accent = "#7cc7e8" if dark else "#0969da"
    H = y_pac + 240
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{H}" viewBox="0 0 1200 {H}">
<rect width="1200" height="{H}" fill="{bg}"/><rect x="1" y="1" width="1198" height="{H-2}" rx="18" fill="none" stroke="{accent}" stroke-opacity="0.35"/>
<g>{hero}</g>
<g transform="translate(0,{y_stack})">{stack}</g>
<g transform="translate(0,{y_telem})">{telem}</g>
<text x="56" y="{y_pac + 8}" font-family="Consolas, monospace" font-size="16" letter-spacing="5" fill="{accent}">CONTRIBUTIONS</text>
{pac_svg}
</svg>'''


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    for dark, name in [(True, "profile-dark.svg"), (False, "profile-light.svg")]:
        open(os.path.join(out, name), "w", encoding="utf-8").write(profile(dark))
        print("wrote", name)


if __name__ == "__main__":
    main()

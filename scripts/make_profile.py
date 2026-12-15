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
        body = body.replace(f'href="#{idv}"', f'href="#{prefix}-{idv}"')
    # seamless: drop per-section card borders/backgrounds, one panel only
    body = re.sub(r'<rect[^>]*fill="none" stroke="[^"]*"[^>]*/>', '', body)
    body = re.sub(r'<rect width="1200" height="\d+" rx="18" fill="[^"]*"/>', '', body)
    return body


def profile(dark=True):
    stats = make_hero.fetch_stats()
    months, tstats = make_telemetry.fetch()
    tstats["prs_merged"] = stats["prs_merged"]
    avatar = next(p for p in ["assets/avatar.png", "avatar.png", "scripts/../assets/avatar.png"] if os.path.exists(p))
    hero = inner(make_hero.hero(stats, avatar, dark=dark), "hero")
    stack = inner(make_stack.stack(dark=dark), "stack")
    telem = inner(make_telemetry.telemetry(months, tstats, dark=dark), "telem")
    y_stack, y_telem, y_pac = 548, 948, 1496
    import datetime
    contrib = os.environ.get("CONTRIB") or (
        "snake" if (datetime.datetime.utcnow().hour + 7) % 2 else "pacman")
    if contrib == "snake":
        pac_url = ("https://raw.githubusercontent.com/thang1834/thang1834/output/"
                   + ("github-snake-dark.svg" if dark else "github-snake.svg"))
    else:
        pac_url = ("https://raw.githubusercontent.com/thang1834/thang1834/pacman-output/"
                   + ("pacman-contribution-graph-dark.svg" if dark else "pacman-contribution-graph.svg"))
    extra = 70 if contrib == "snake" else 0
    pac_svg = ""
    try:
        import urllib.request
        raw = urllib.request.urlopen(pac_url, timeout=20).read().decode()
        root = re.match(r'\s*<svg[^>]*>', raw).group(0)
        vb = re.search(r'viewBox="([^"]+)"', root)
        wm = re.search(r'width="(\d+)" height="(\d+)"', root)
        view = vb.group(1) if vb else (f"0 0 {wm.group(1)} {wm.group(2)}" if wm else "0 0 1166 184")
        if dark:
            raw = raw.replace('fill="#0d1117"', 'fill="#050a14"')
        pac_svg = (f'<svg x="56" y="{y_pac + 28}" width="1088" height="{172 + extra}" '
                   f'viewBox="{view}" preserveAspectRatio="xMidYMid meet">'
                   + inner(raw, "pac") + "</svg>")
    except Exception as e:
        print("pacman fetch failed:", e)
    bg = "#050a14" if dark else "#f6f8fa"
    sub = "#7d9bb5" if dark else "#4d6a7a"
    accent = "#7cc7e8" if dark else "#0969da"
    H = y_pac + 372 + extra
    if os.environ.get("LANG") == "vi":
        lang_pill = (f'<g font-family="Consolas, monospace"><rect x="1046" y="14" width="118" height="36" rx="18" fill="none" stroke="{accent}" stroke-opacity="0.6"/>'
                     f'<rect x="1062" y="24" width="26" height="16" fill="#012169"/><path d="M1062 24 L1088 40 M1088 24 L1062 40" stroke="#fff" stroke-width="3"/><path d="M1075 24 V40 M1062 32 H1088" stroke="#C8102E" stroke-width="4"/>'
                     f'<text x="1100" y="38" font-size="16" fill="{sub}">EN</text></g>')
    else:
        lang_pill = (f'<g font-family="Consolas, monospace"><rect x="1046" y="14" width="118" height="36" rx="18" fill="none" stroke="{accent}" stroke-opacity="0.6"/>'
                     f'<rect x="1062" y="24" width="26" height="16" fill="#DA251D"/><path d="M1075 27 l1.8 3.7 4 .6 -2.9 2.8 .7 4 -3.6-1.9 -3.6 1.9 .7-4 -2.9-2.8 4-.6z" fill="#FFDE00"/>'
                     f'<text x="1100" y="38" font-size="16" fill="{sub}">VI</text></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{H}" viewBox="0 0 1200 {H}">
<defs><linearGradient id="border-grad" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{accent}" stop-opacity="0.55"/><stop offset="0.5" stop-color="{accent}" stop-opacity="0.15"/><stop offset="1" stop-color="#ff2d55" stop-opacity="0.4"/></linearGradient></defs>
<rect width="1200" height="{H}" fill="{bg}"/>
<g>{hero}</g>
<g transform="translate(0,{y_stack})">{stack}</g>
<g transform="translate(0,{y_telem})">{telem}</g>

<g stroke="{accent}" stroke-width="2" fill="none"><!-- contrib-corner -->
  <path d="M 46 {y_pac - 24} L 28 {y_pac - 24} L 28 {y_pac - 6}"/>
  <path d="M 1154 {y_pac - 24} L 1172 {y_pac - 24} L 1172 {y_pac - 6}"/>
  <path d="M 46 {y_pac + 214 + extra} L 28 {y_pac + 214 + extra} L 28 {y_pac + 196 + extra}"/>
  <path d="M 1154 {y_pac + 214 + extra} L 1172 {y_pac + 214 + extra} L 1172 {y_pac + 196 + extra}"/>
</g>
<text x="56" y="{y_pac + 8}" font-family="Consolas, monospace" font-size="16" letter-spacing="5" fill="{accent}">{"ĐÓNG GÓP" if os.environ.get("LANG")=="vi" else "CONTRIBUTIONS"}</text>
{pac_svg}


<g font-family="Consolas, monospace">
  <rect x="438" y="{y_pac + 226 + extra}" width="150" height="40" rx="20" fill="none" stroke="{accent}" stroke-opacity="0.5"/>
  <text x="513" y="{y_pac + 252 + extra}" font-size="16" fill="{sub}" text-anchor="middle">PayPal</text>
  <rect x="604" y="{y_pac + 226 + extra}" width="196" height="40" rx="20" fill="none" stroke="{accent}" stroke-opacity="0.5"/>
  <text x="702" y="{y_pac + 252 + extra}" font-size="16" fill="{sub}" text-anchor="middle">Buy Me a Coffee</text>
  <clipPath id="thanks-clip"><rect x="318" y="{y_pac + 292 + extra}" width="0" height="34"><animate attributeName="width" dur="7s" repeatCount="indefinite" keyTimes="0;0.55;0.85;1" values="0;564;564;0"/></rect></clipPath>
  <text x="318" y="{y_pac + 316 + extra}" font-size="19" fill="{sub}" clip-path="url(#thanks-clip)">{"Cảm ơn bạn đã ghé thăm! Hãy liên hệ để cùng hợp tác." if os.environ.get("LANG")=="vi" else "Thanks for visiting! Feel free to reach out to collaborate."}</text>
</g>
{lang_pill}
<rect x="1" y="1" width="1198" height="{H-2}" rx="18" fill="none" stroke="url(#border-grad)" stroke-width="1.5"/></svg>'''


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    prefix = "profile-vi" if os.environ.get("LANG") == "vi" else "profile"
    os.makedirs(out, exist_ok=True)
    y_pac = 1496
    import datetime
    contrib = os.environ.get("CONTRIB") or (
        "snake" if (datetime.datetime.utcnow().hour + 7) % 2 else "pacman")
    extra = 70 if contrib == "snake" else 0
    slices = [("head-left", 0, 0, 1040, 64), ("pill-lang", 1040, 0, 124, 64),
              ("head-right", 1164, 0, 36, 64),
              ("top", 0, 64, 1200, y_pac + 162 + extra), ("mid-left", 0, y_pac + 226 + extra, 438, 40),
              ("pill-paypal", 438, y_pac + 226 + extra, 150, 40), ("mid-gap", 588, y_pac + 226 + extra, 16, 40),
              ("pill-coffee", 604, y_pac + 226 + extra, 196, 40), ("mid-right", 800, y_pac + 226 + extra, 400, 40),
              ("bottom", 0, y_pac + 266 + extra, 1200, 106)]
    for dark, name in [(True, f"{prefix}-dark.svg"), (False, f"{prefix}-light.svg")]:
        full = profile(dark)
        open(os.path.join(out, name), "w", encoding="utf-8").write(full)
        print("wrote", name)
        body = re.sub(r'^<svg[^>]*>', '', full.strip())
        body = re.sub(r'</svg>$', '', body.strip())
        mode = "dark" if dark else "light"
        small = body[body.index("<defs>"):body.index("</defs>") + 7]
        small += re.search(r'<rect width="1200"[^>]*/>', body).group(0)
        small += body[body.index('<g font-family="Consolas, monospace">'):]
        head = body[body.index("<defs>"):body.index("</defs>") + 7]
        head += re.search(r'<rect width="1200"[^>]*/>', body).group(0)
        head += body[body.rindex('<g font-family="Consolas, monospace">'):]
        for sname, x, y, w, h in slices:
            content = body if sname == "top" else (head if sname.startswith(("head", "pill-lang")) else small)
            svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
                   f'viewBox="{x} {y} {w} {h}">{content}</svg>')
            open(os.path.join(out, f"{prefix}-{sname}-{mode}.svg"), "w", encoding="utf-8").write(svg)
        print("wrote slices", mode)


if __name__ == "__main__":
    main()

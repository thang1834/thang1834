#!/usr/bin/env python3
"""Combine hero + stack + telemetry + pacman into one profile SVG."""
import os
import re
import sys

import make_hero
import make_stack
import make_telemetry

# Brand icons (simple-icons, CC0), 24x24 viewBox, scaled to 18px in the pills.
PAYPAL_PATH = ("M7.076 21.337H2.47a.641.641 0 01-.633-.74L4.944.901C5.026.382 5.474 0 5.998 0h7.46c2.57 0 4.578.543 5.69 1.81 1.01 1.15 "
               "1.304 2.42 1.012 4.287-.023.143-.047.288-.077.437-.983 5.05-4.349 6.797-8.647 6.797h-2.19c-.524 0-.968.382-1.05.9l-1.12 7.106zm14.146-14.42a3.35 3.35 0 "
               "00-.607-.541c-.013.076-.026.175-.041.254-.93 4.778-4.005 7.201-9.138 7.201h-2.19a.563.563 0 00-.556.479l-1.187 7.527h-.506l-.24 1.516a.56.56 0 "
               "00.554.647h3.882c.46 0 .85-.334.922-.788.06-.26.76-4.852.816-5.09a.932.932 0 01.923-.788h.58c3.76 0 6.705-1.528 "
               "7.565-5.946.36-1.847.174-3.388-.777-4.471z")
COFFEE_PATH = ("M20.216 6.415l-.132-.666c-.119-.598-.388-1.163-1.001-1.379-.197-.069-.42-.098-.57-.241-.152-.143-.196-.366-.231-.572-.065-.378-.125-.756-.192-1.133-.057-.325-.102-.69-.25-.987-.195-.4-.597-.634-.996-.788a5.723 "
               "5.723 0 00-.626-.194c-1-.263-2.05-.36-3.077-.416a25.834 25.834 0 00-3.7.062c-.915.083-1.88.184-2.75.5-.318.116-.646.256-.888.501-.297.302-.393.77-.177 "
               "1.146.154.267.415.456.692.58.36.162.737.284 1.123.366 1.075.238 2.189.331 3.287.37 1.218.05 2.437.01 "
               "3.65-.118.299-.033.598-.073.896-.119.352-.054.578-.513.474-.834-.124-.383-.457-.531-.834-.473-.466.074-.96.108-1.382.146-1.177.08-2.358.082-3.536.006a22.228 "
               "22.228 0 01-1.157-.107c-.086-.01-.18-.025-.258-.036-.243-.036-.484-.08-.724-.13-.111-.027-.111-.185 "
               "0-.212h.005c.277-.06.557-.108.838-.147h.002c.131-.009.263-.032.394-.048a25.076 25.076 0 013.426-.12c.674.019 1.347.067 "
               "2.017.144l.228.031c.267.04.533.088.798.145.392.085.895.113 1.07.542.055.137.08.288.111.431l.319 1.484a.237.237 0 "
               "01-.199.284h-.003c-.037.006-.075.01-.112.015a36.704 36.704 0 01-4.743.295 37.059 37.059 0 "
               "01-4.699-.304c-.14-.017-.293-.042-.417-.06-.326-.048-.649-.108-.973-.161-.393-.065-.768-.032-1.123.161-.29.16-.527.404-.675.701-.154.316-.199.66-.267 "
               "1-.069.34-.176.707-.135 1.056.087.753.613 1.365 1.37 1.502a39.69 39.69 0 0011.343.376.483.483 0 01.535.53l-.071.697-1.018 9.907c-.041.41-.047.832-.125 "
               "1.237-.122.637-.553 1.028-1.182 "
               "1.171-.577.131-1.165.2-1.756.205-.656.004-1.31-.025-1.966-.022-.699.004-1.556-.06-2.095-.58-.475-.458-.54-1.174-.605-1.793l-.731-7.013-.322-3.094c-.037-.351-.286-.695-.678-.678-.336.015-.718.3-.678.679l.228"
               " 2.185.949 9.112c.147 1.344 1.174 2.068 2.446 2.272.742.12 1.503.144 2.257.156.966.016 1.942.053 2.892-.122 1.408-.258 2.465-1.198 "
               "2.616-2.657.34-1.332.683-6.663 1.024-9.995l.215-2.087a.484.484 0 01.39-.426c.402-.078.787-.212 "
               "1.074-.518.455-.488.546-1.124.385-1.766zm-1.478.772c-.145.137-.363.201-.578.233-2.416.359-4.866.54-7.308.46-1.748-.06-3.477-.254-5.207-.498-.17-.024-.353-.055-.47-.18-.22-.236-.111-.71-.054-.995.052-.26.152-.609.463-.646.484-.057"
               " 1.046.148 1.526.22.577.088 1.156.159 1.737.212 2.48.226 5.002.19 7.472-.14.45-.06.899-.13 1.345-.21.399-.072.84-.206 1.08.206.166.281.188.657.162.974a.544.544 "
               "0 01-.169.364zm-6.159 3.9c-.862.37-1.84.788-3.109.788a5.884 5.884 0 01-1.569-.217l.877 9.004c.065.78.717 1.38 1.5 1.38 0 0 1.243.065 1.658.065.447 0 1.786-.065 "
               "1.786-.065.783 0 1.434-.6 1.499-1.38l.94-9.95a3.996 3.996 0 00-1.322-.238c-.826 0-1.491.284-2.26.613z")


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
        "snake" if (datetime.datetime.utcnow().minute // 10) % 2 else "pacman")
    if contrib == "snake":
        pac_url = ("https://raw.githubusercontent.com/thang1834/thang1834/output/"
                   + ("github-snake-dark.svg" if dark else "github-snake.svg"))
    else:
        pac_url = ("https://raw.githubusercontent.com/thang1834/thang1834/pacman-output/"
                   + ("pacman-contribution-graph-dark.svg" if dark else "pacman-contribution-graph.svg"))
    extra = 110 if contrib == "snake" else 0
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
    # Brand icon colors, legible on both backgrounds (PayPal blue / coffee yellow).
    paypal_color = "#009cde" if dark else "#00457c"
    coffee_color = "#ffdd00" if dark else "#c49000"
    H = y_pac + 372 + extra
    if os.environ.get("LANG") == "vi":
        lang_pill = (f'<g font-family="Consolas, monospace"><text x="214" y="98" font-size="16" letter-spacing="2" fill="{sub}">| EN</text>'
                     f'<rect x="272" y="86" width="26" height="16" fill="#012169"/><path d="M272 86 L298 102 M298 86 L272 102" stroke="#fff" stroke-width="3"/><path d="M285 86 V102 M272 94 H298" stroke="#C8102E" stroke-width="4"/></g>')
    else:
        lang_pill = (f'<g font-family="Consolas, monospace"><text x="214" y="98" font-size="16" letter-spacing="2" fill="{sub}">| VI</text>'
                     f'<rect x="272" y="86" width="26" height="16" fill="#DA251D"/><path d="M285 89 l1.8 3.7 4 .6 -2.9 2.8 .7 4 -3.6-1.9 -3.6 1.9 .7-4 -2.9-2.8 4-.6z" fill="#FFDE00"/></g>')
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
<line x1="56" y1="{y_pac + 22}" x2="1144" y2="{y_pac + 22}" stroke="{accent}" stroke-opacity="0.35" stroke-width="1"/>
<text x="56" y="{y_pac + 8}" font-family="Consolas, monospace" font-size="16" letter-spacing="5" fill="{accent}">{"ĐÓNG GÓP" if os.environ.get("LANG")=="vi" else "CONTRIBUTIONS"}</text>
{pac_svg}


<g font-family="Consolas, monospace">
  <rect x="438" y="{y_pac + 226 + extra}" width="150" height="40" rx="20" fill="none" stroke="{accent}" stroke-opacity="0.5"/>
  <g transform="translate(474 {y_pac + 237 + extra}) scale(0.75)"><path fill="{paypal_color}" d="{PAYPAL_PATH}"/></g>
  <text x="526" y="{y_pac + 252 + extra}" font-size="16" fill="{sub}" text-anchor="middle">PayPal</text>
  <rect x="604" y="{y_pac + 226 + extra}" width="196" height="40" rx="20" fill="none" stroke="{accent}" stroke-opacity="0.5"/>
  <g transform="translate(623 {y_pac + 237 + extra}) scale(0.75)"><path fill="{coffee_color}" d="{COFFEE_PATH}"/></g>
  <text x="715" y="{y_pac + 252 + extra}" font-size="16" fill="{sub}" text-anchor="middle">Buy Me a Coffee</text>
  <clipPath id="thanks-clip"><rect x="255" y="{y_pac + 292 + extra}" width="0" height="34"><animate attributeName="width" dur="7s" repeatCount="indefinite" keyTimes="0;0.55;0.85;1" values="0;690;690;0"/></rect></clipPath>
  <text x="255" y="{y_pac + 316 + extra}" font-size="19" fill="{sub}" clip-path="url(#thanks-clip)">{"Cảm ơn bạn đã ghé thăm! Hãy liên hệ để cùng hợp tác." if os.environ.get("LANG")=="vi" else "Thanks for visiting! Feel free to reach out to collaborate."}</text>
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
        "snake" if (datetime.datetime.utcnow().minute // 10) % 2 else "pacman")
    extra = 110 if contrib == "snake" else 0
    slices = [("head-top", 0, 0, 1200, 64),
              ("head-left", 0, 64, 208, 44), ("pill-lang", 208, 64, 132, 44),
              ("head-right", 340, 64, 860, 44),
              ("top", 0, 108, 1200, 332),
              ("stats-left", 0, 440, 888, 60), ("stats-right", 1028, 440, 172, 60),
              ("upper", 0, 500, 1200, y_pac + extra - 500 + 226), ("mid-left", 0, y_pac + 226 + extra, 438, 40),
              ("pill-paypal", 438, y_pac + 226 + extra, 150, 40), ("mid-gap", 588, y_pac + 226 + extra, 16, 40),
              ("pill-coffee", 604, y_pac + 226 + extra, 196, 40), ("mid-right", 800, y_pac + 226 + extra, 400, 40),
              ("bottom", 0, y_pac + 266 + extra, 1200, 106)]
    for dark, name in [(True, f"{prefix}-dark.svg"), (False, f"{prefix}-light.svg")]:
        full = profile(dark)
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
            content = body if sname in ("top", "upper", "stats-left", "stats-right", "head-top", "head-left", "head-right") else (head if sname.startswith(("head", "pill-lang")) else small)
            svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
                   f'viewBox="{x} {y} {w} {h}">{content}</svg>')
            open(os.path.join(out, f"{prefix}-{sname}-{mode}.svg"), "w", encoding="utf-8").write(svg)
        print("wrote slices", mode)


if __name__ == "__main__":
    main()

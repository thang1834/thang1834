#!/usr/bin/env python3
"""Generate profile hero SVG (dot-matrix portrait + wordmark + live stats).

Usage: python3 make_hero.py [avatar.png] [out_dir]
Stats are fetched from the GitHub API when possible (GITHUB_TOKEN env optional);
fallbacks keep the card rendering offline.
"""
import base64
import json
import os
import sys
import urllib.request

from PIL import Image, ImageEnhance

USER = "thang1834"
FALLBACK = {"repos": 43, "prs_merged": 993, "contributions": 6809, "followers": 24}


def fetch_stats():
    stats = dict(FALLBACK)
    # Years fallback from the known account creation date (2021-09-07),
    # so it stays right even if the API call below fails.
    import datetime as _dt
    _created, _today = _dt.date(2021, 9, 7), _dt.date.today()
    stats["years"] = _today.year - _created.year - (
        (_today.month, _today.day) < (_created.month, _created.day))
    token = os.environ.get("GITHUB_TOKEN", "")
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-hero"}
    try:
        import re as _re
        req = urllib.request.Request(f"https://github.com/users/{USER}/contributions",
                                     headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=30).read().decode()
        pairs = _re.findall(r'>(No|\d+) contributions? on', html)
        if len(pairs) > 300:
            stats["contributions"] = sum(0 if n == "No" else int(n) for n in pairs)
    except Exception as e:
        print("contributions page fallback:", e)
    if token:
        headers["Authorization"] = f"Bearer {token}"

    def get(url):
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.load(r)

    try:
        u = get(f"https://api.github.com/users/{USER}")
        stats["followers"] = u["followers"]
        import datetime
        created = datetime.date.fromisoformat(u["created_at"][:10])
        today = datetime.date.today()
        stats["years"] = today.year - created.year - (
            (today.month, today.day) < (created.month, created.day))
    except Exception as e:
        print("user stats fallback:", e)
    try:
        req = urllib.request.Request(
            f"https://komarev.com/ghpvc/?username={USER}",
            headers={"User-Agent": "Mozilla/5.0"})
        svg = urllib.request.urlopen(req, timeout=20).read().decode()
        import re as _re2
        m = _re2.findall(r">([\d,]+)</text>", svg)
        if m:
            stats["views"] = int(m[-1].replace(",", ""))
    except Exception as e:
        print("views fallback:", e)
    pat = os.environ.get("PROFILE_PAT", "")
    try:
        # With PROFILE_PAT, /user/repos sees private owned repos too, so
        # REPOSITORIES and TOTAL STARS both stay fresh. Without it only
        # public repos are visible: stars still auto-count, but the repo
        # total (43 incl. private) must keep the verified fallback.
        repos, page = [], 1
        while True:
            if pat:
                url = ("https://api.github.com/user/repos?affiliation=owner"
                       f"&per_page=100&page={page}")
                req = urllib.request.Request(
                    url, headers={"Accept": "application/vnd.github+json",
                                  "Authorization": f"Bearer {pat}",
                                  "User-Agent": "profile-hero"})
                with urllib.request.urlopen(req, timeout=20) as r:
                    batch = json.load(r)
            else:
                batch = get(f"https://api.github.com/users/{USER}/repos"
                            f"?per_page=100&type=owner&page={page}")
            repos += batch
            if len(batch) < 100:
                break
            page += 1
        stats["stars"] = sum(r.get("stargazers_count", 0) for r in repos)
        if pat and len(repos) >= stats["repos"]:
            stats["repos"] = len(repos)
    except Exception as e:
        print("stars/repos fallback:", e)
    # PRs merged auto-count: needs a PAT with access to the private repo
    # (repo secret PROFILE_PAT). Without it search only sees public PRs,
    # so keep the verified fallback when the count comes back lower.
    if pat:
        try:
            req = urllib.request.Request(
                "https://api.github.com/search/issues?q=is:pr+is:merged+author:" + USER,
                headers={"Accept": "application/vnd.github+json",
                         "Authorization": f"Bearer {pat}", "User-Agent": "profile-hero"})
            with urllib.request.urlopen(req, timeout=20) as r:
                total = json.load(r)["total_count"]
            if total > stats["prs_merged"]:
                stats["prs_merged"] = total
        except Exception as e:
            print("prs search fallback:", e)
    # PRs merged: most are in a private repo, so the search API (even with
    # GITHUB_TOKEN) only sees the public handful. Keep the verified total
    # from FALLBACK / PRS_MERGED env instead of letting it drop.
    if os.environ.get("PRS_MERGED"):
        stats["prs_merged"] = int(os.environ["PRS_MERGED"])
    # Contributions deliberately come from the public contributions page
    # above, the same source make_telemetry.py uses. Do NOT override with
    # GraphQL contributionsCollection: in GitHub Actions the token viewer
    # is the actions bot, so that total excludes thang1834's private
    # contributions and disagrees with the telemetry card (observed
    # 2026-12-15: hero 6,793 vs telemetry 6,827 in the same run).
    return stats


def dot_portrait(path, cx, cy, radius, dark=True):
    """Dot-matrix portrait inside a circle, warm dots on dark / ink dots on light."""
    img = Image.open(path).convert("L")
    w, h = img.size
    # crop around the subject (upper-centre of the avatar)
    side = int(min(w, h) * 0.92)
    x0 = int(w * 0.52 - side / 2)
    y0 = int(h * 0.04)
    img = img.crop((max(0, x0), y0, max(0, x0) + side, y0 + side))
    img = ImageEnhance.Contrast(img).enhance(1.25)
    n = 72
    small = img.resize((n, n))
    px = small.load()
    cell = (radius * 2) / n
    dots = []
    for j in range(n):
        for i in range(n):
            x = cx - radius + (i + 0.5) * cell
            y = cy - radius + (j + 0.5) * cell
            if (x - cx) ** 2 + (y - cy) ** 2 > (radius - cell) ** 2:
                continue
            lum = px[i, j] / 255.0
            # subject is darker than the misty background: invert so he pops
            v = 1.0 - lum
            if v < 0.18:
                continue
            r = 0.6 + v * cell * 0.42
            if dark:
                # warm amber -> pale gold by intensity
                cr = int(140 + v * 115)
                cg = int(105 + v * 110)
                cb = int(60 + v * 80)
                op = 0.35 + v * 0.65
            else:
                cr, cg, cb = 31, 35, 40
                op = 0.25 + v * 0.75
            dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="rgb({cr},{cg},{cb})" opacity="{op:.2f}"/>')
    return "\n".join(dots)


def hero(stats, avatar, dark=True):
    W, H = 1200, 520
    if dark:
        bg, panel, ink, sub, line, accent = "#050a14", "#050a14", "#e8edf7", "#8b98b8", "#17324a", "#3fb950"
        grid = "#0d1b2e"
    else:
        bg, panel, ink, sub, line, accent = "#f6f8fa", "#ffffff", "#1f2328", "#59636e", "#d1d9e0", "#1a7f37"
        grid = "#e3e9f0"
    grid_lines = []
    for x in range(0, W + 1, 48):
        grid_lines.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="{grid}" stroke-width="1"/>')
    for y in range(0, H + 1, 48):
        grid_lines.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{grid}" stroke-width="1"/>')

    avatar_b64 = base64.b64encode(open(avatar, 'rb').read()).decode()

    # 3D wordmark: stacked offset layers
    layers = []
    for k in range(6, 0, -1):
        layers.append(
            f'<text x="{72 + k * 2.2:.0f}" y="{218 + k * 2.2:.0f}" font-family="Arial Black, Arial, sans-serif" '
            f'font-size="118" font-weight="900" letter-spacing="2" fill="{accent}" opacity="{0.10 + (6 - k) * 0.05:.2f}">THANG</text>')
    # Animated wordmark: dotted <-> solid crossfade, fade out in the dark
    # phase, return as dotted. 20s SMIL loop (GitHub renders SMIL in <img>).
    kt = "0;0.20;0.28;0.45;0.50;0.62;0.74;0.82;1"
    spl = ";".join(["0.42 0 0.58 1"] * 8)
    def fade(values):
        return (f'<animate attributeName="opacity" dur="20s" repeatCount="indefinite" '
                f'keyTimes="{kt}" values="{values}" calcMode="spline" keySplines="{spl}"/>')
    solid = (f'<g opacity="0">{fade("0;0;1;1;0;0;0;0;0")}'
             + "".join(layers)
             + f'<text x="72" y="218" font-family="Arial Black, Arial, sans-serif" font-size="118" '
               f'font-weight="900" letter-spacing="2" fill="{ink}">THANG</text></g>')
    dotted = (f'<g opacity="1">{fade("1;1;0;0;0;0;0;1;1")}'
              f'<text x="72" y="218" font-family="Arial Black, Arial, sans-serif" font-size="118" '
              f'font-weight="900" letter-spacing="2" fill="url(#dotpat)">THANG</text></g>')
    wordmark = solid + dotted
    subtitle_fade = fade("1;1;1;1;0;0;0;1;1")
    portrait_fade = fade("1;1;1;1;0.10;0.10;1;1;1")

    vi = os.environ.get("LANG") == "vi"
    role = "Lập trình viên phần mềm" if vi else "Software Developer"
    about1 = "Đam mê xây dựng ứng dụng và khám phá công nghệ mới —" if vi else "Passionate about building applications and exploring new"
    about2 = "học qua thực hành, giải quyết vấn đề một cách thực tế." if vi else "technologies — learning by doing, solving problems practically."
    items = [("REPOSITORIES", stats["repos"]), ("FOLLOWERS", stats["followers"]),
             ("TOTAL STARS", stats.get("stars", 3)), ("PROFILE VIEWS", f"{stats.get('views', 1343):,}")]
    if vi:
        items = [("REPO", stats["repos"]), ("NGƯỜI THEO DÕI", stats["followers"]),
                 ("TỔNG SAO", stats.get("stars", 3)), ("LƯỢT XEM PROFILE", f"{stats.get('views', 1343):,}")]
    stat_svg = []
    for idx, (label, val) in enumerate(items):
        x = 72 + idx * 272
        stat_svg.append(f'<circle cx="{x}" cy="432" r="3.5" fill="{accent}"/>')
        stat_svg.append(f'<text x="{x + 14}" y="437" font-family="Consolas, monospace" font-size="15" letter-spacing="3" fill="{sub}">{label}</text>')
        stat_svg.append(f'<text x="{x}" y="486" font-family="Arial, sans-serif" font-size="44" font-weight="700" fill="{ink}">{val:,}</text>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs><pattern id="dotpat" width="7" height="7" patternUnits="userSpaceOnUse"><circle cx="3.5" cy="3.5" r="2.3" fill="{ink}"/></pattern><clipPath id="portraitclip"><circle cx="905" cy="215" r="172"/></clipPath><linearGradient id="scanglow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff2d55" stop-opacity="0"/><stop offset="0.85" stop-color="#ff2d55" stop-opacity="0.16"/><stop offset="1" stop-color="#ff2d55" stop-opacity="0.30"/></linearGradient></defs>
<rect width="{W}" height="{H}" rx="24" fill="{bg}"/>
{''.join(grid_lines)}
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="24" fill="none" stroke="{line}" stroke-width="2"/>
<text x="72" y="98" font-family="Consolas, monospace" font-size="16" letter-spacing="5" fill="{sub}">THANG1834</text>
<g opacity="1">{subtitle_fade}<text x="76" y="122" font-family="Consolas, monospace" font-size="17" letter-spacing="6" fill="#ff2d55">HELLO, WORLD. I&#8217;M</text></g>
{wordmark}
<g opacity="1">{subtitle_fade}
<text x="76" y="272" font-family="Arial, sans-serif" font-size="27" font-weight="600" fill="{ink}">{role}</text>
<text x="76" y="310" font-family="Consolas, monospace" font-size="19" fill="{sub}">Phu Tho - Viet Nam</text>
<text x="76" y="352" font-family="Arial, sans-serif" font-size="19" fill="{sub}">{about1}</text>
<text x="76" y="380" font-family="Arial, sans-serif" font-size="19" fill="{sub}">{about2}</text>
</g>
<circle cx="905" cy="215" r="186" fill="none" stroke="{line}" stroke-width="2"/>
<g><animateTransform attributeName="transform" type="rotate" from="0 905 215" to="360 905 215" dur="24s" repeatCount="indefinite"/>
<circle cx="905" cy="215" r="186" fill="none" stroke="#ff2d55" stroke-width="2.5" stroke-dasharray="150 1019" stroke-linecap="round" opacity="0.85"/>
<circle cx="905" cy="215" r="186" fill="none" stroke="#a78bfa" stroke-width="2.5" stroke-dasharray="0 260 200 709" stroke-linecap="round" opacity="0.8"/>
<circle cx="905" cy="215" r="186" fill="none" stroke="#ff7aa2" stroke-width="2.5" stroke-dasharray="0 560 90 519" stroke-linecap="round" opacity="0.8"/>
<circle cx="905" cy="215" r="186" fill="none" stroke="#c084fc" stroke-width="2.5" stroke-dasharray="0 780 130 259" stroke-linecap="round" opacity="0.75"/>
<circle cx="905" cy="215" r="186" fill="none" stroke="#f472b6" stroke-width="2.5" stroke-dasharray="0 1020 60 89" stroke-linecap="round" opacity="0.8"/>
</g>
<circle cx="905" cy="215" r="172" fill="{panel}" stroke="{accent}" stroke-width="1.5" stroke-dasharray="4 7" opacity="0.95"><animateTransform attributeName="transform" type="rotate" from="360 905 215" to="0 905 215" dur="90s" repeatCount="indefinite"/></circle>
<g opacity="1">{portrait_fade}
<clipPath id="avatarclip"><circle cx="905" cy="215" r="168"/></clipPath>
<image href="data:image/png;base64,{avatar_b64}" x="737" y="47" width="336" height="336" clip-path="url(#avatarclip)" preserveAspectRatio="xMidYMid slice"/>
</g>
<g clip-path="url(#portraitclip)">
<g><animateTransform attributeName="transform" type="translate" dur="6s" repeatCount="indefinite" keyTimes="0;0.82;1" values="0 -205;0 205;0 205" calcMode="spline" keySplines="0.45 0 0.55 1;0 0 1 1"/>
<rect x="733" y="125" width="344" height="90" fill="url(#scanglow)"/>
<rect x="733" y="213.5" width="344" height="3" fill="#ff2d55" opacity="0.95"/>
<rect x="733" y="212" width="344" height="6" fill="#ff2d55" opacity="0.25"/>
</g>
</g>
<line x1="72" y1="408" x2="{W - 72}" y2="408" stroke="{line}" stroke-width="1.5"/>
{''.join(stat_svg)}
</svg>'''


def main():
    avatar = sys.argv[1] if len(sys.argv) > 1 else "avatar.png"
    out = sys.argv[2] if len(sys.argv) > 2 else "."
    os.makedirs(out, exist_ok=True)
    stats = fetch_stats()
    print("stats:", stats)
    for dark, name in [(True, "hero-dark.svg"), (False, "hero-light.svg")]:
        with open(os.path.join(out, name), "w", encoding="utf-8") as f:
            f.write(hero(stats, avatar, dark=dark))
        print("wrote", name)


if __name__ == "__main__":
    main()

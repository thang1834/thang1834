#!/usr/bin/env python3
"""Tech stack card matching hero/telemetry style."""
import json
import os
import sys

ROWS = [
    ("CORE", ["Rust", "Python", "TypeScript", "Vue.js", "Go", "Java", "C#"]),
    ("FRAMEWORKS", ["Spring Boot", "Nuxt.js", "Node.js", ".NET"]),
    ("AI &amp; OCR", ["RapidOCR", "PaddleOCR", "ONNX Runtime", "OpenCV", "LLM Agents", "MCP"]),
    ("DATA &amp; DEVOPS", ["Postgres", "Docker", "Cloudflare", "Playwright", "Pytest"]),
]


def load_icons():
    for p in ["scripts/icons.json", "icons.json",
              os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons.json")]:
        if os.path.exists(p):
            return json.load(open(p))
    return {}


def stack(dark=True):
    W, H = 1200, 372
    if dark:
        bg, ink, sub, line, accent = "#050a14", "#e6f2fb", "#7d9bb5", "#17324a", "#7cc7e8"
        pill, pill_line = "#0a1424", "#1d3a56"
    else:
        bg, ink, sub, line, accent = "#f6f8fa", "#10222e", "#4d6a7a", "#c3d5df", "#0969da"
        pill, pill_line = "#ffffff", "#c3d5df"
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             f'<rect width="{W}" height="{H}" rx="18" fill="{bg}"/>',
             f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="none" stroke="{line}" stroke-width="1.5"/>',
             f'<text x="56" y="58" font-family="Consolas, monospace" font-size="16" letter-spacing="5" fill="{accent}">{"STACK CÔNG NGHỆ" if os.environ.get("LANG")=="vi" else "TECH STACK"}</text>',
             f'<line x1="56" y1="76" x2="{W-56}" y2="76" stroke="{line}"/>']
    y = 122
    for label, items in ROWS:
        parts.append(f'<text x="56" y="{y+6}" font-family="Consolas, monospace" font-size="13" letter-spacing="3" fill="{sub}">{label}</text>')
        x = 252
        icons = load_icons()
        for it in items:
            icon = icons.get(it)
            w = (62 if icon else 48) + len(it) * 10.5
            parts.append(f'<rect x="{x:.0f}" y="{y-20}" width="{w:.0f}" height="38" rx="19" fill="{pill}" stroke="{pill_line}"/>')
            if icon:
                parts.append(f'<g transform="translate({x+15:.0f},{y-10}) scale(0.75)"><path d="{icon["d"]}" fill="{icon["color"]}"/></g>')
                parts.append(f'<text x="{x+42:.0f}" y="{y+5}" font-family="Consolas, monospace" font-size="16" fill="{ink}">{it}</text>')
            else:
                parts.append(f'<circle cx="{x+22:.0f}" cy="{y-1}" r="3" fill="{accent}"/>')
                parts.append(f'<text x="{x+36:.0f}" y="{y+5}" font-family="Consolas, monospace" font-size="16" fill="{ink}">{it}</text>')
            x += w + 14
        y += 64
    def corner(x, y, dx, dy):
        return f'<path d="M {x + 18*dx} {y} L {x} {y} L {x} {y + 18*dy}" fill="none" stroke="{accent}" stroke-width="2"/>'
    parts += [corner(28, 28, 1, 1), corner(W-28, 28, -1, 1), corner(28, H-28, 1, -1), corner(W-28, H-28, -1, -1)]
    parts.append('</svg>')
    return "\n".join(parts)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    for dark, name in [(True, "stack-dark.svg"), (False, "stack-light.svg")]:
        open(os.path.join(out, name), "w", encoding="utf-8").write(stack(dark))
        print("wrote", name)


if __name__ == "__main__":
    main()

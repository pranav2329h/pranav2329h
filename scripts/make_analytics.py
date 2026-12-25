#!/usr/bin/env python3
"""Generate the analytics cards: account totals, languages, commit velocity and the snake.

Everything is drawn from data/, so no third-party stats service can break the page.
"""
import re
from datetime import date, datetime, timedelta, timezone

from theme import (DATA, MONO, THEMES, accent_gradient, decode, esc, hud, load_json, svg_open, write_svg)


def heading(t, text, x=32, y=44):
    return (f'<text class="hd" x="{x}" y="{y}"><tspan style="fill:{t.c1}">$</tspan> {esc(text)}'
            f'<tspan class="hx-blink" style="fill:{t.c1}"> █</tspan></text>')


def base_css(t):
    return (f".hd{{font:600 15px {MONO};fill:{t.text}}}.lab{{font:600 12px {MONO};fill:{t.muted};letter-spacing:1px}}"
            f".ax{{font:500 12px {MONO};fill:{t.muted}}}.val{{font:700 15px {MONO};fill:{t.text}}}")


def totals(t, data, user):
    W, H = 600, 340
    hx = hud(t, W, H, rain=14, seed=71, trail=True, scan=5, rain_opacity=.16)
    joined = datetime.fromisoformat(user["created_at"].replace("Z", "+00:00"))
    tiles = [
        ("COMMITS", data["commits"]), ("PULL REQUESTS", data["pull_requests"]), ("PUBLIC REPOS", user["public_repos"]),
        ("LANGUAGES", len(data["languages"])), ("FOLLOWERS", user["followers"]),
        ("DAYS ON GITHUB", (datetime.now(timezone.utc) - joined).days),
    ]
    out = [svg_open(W, H, "GitHub totals: " + ", ".join(f"{label.lower()} {value:,}" for label, value in tiles)),
           f"<defs>{accent_gradient(t, 'accent')}{hx.defs}</defs>",
           "<style>", hx.css, base_css(t), f".num{{font:800 38px {MONO}}}", "</style>", hx.back,
           heading(t, "./stats --all")]
    tw, th = 172, 118
    for i, (label, value) in enumerate(tiles):
        x, y = 32 + (i % 3) * (tw + 10), 68 + (i // 3) * (th + 12)
        out += [f'<path d="M{x + 10} {y}H{x + tw}V{y + th - 10}l-10 10H{x}V{y + 10}Z" fill="{t.panel}" stroke="{t.line}"/>',
                f'<path class="hx-pulse" d="M{x + 10} {y}H{x + tw}V{y + th - 10}l-10 10H{x}V{y + 10}Z" pathLength="100" fill="none" '
                f'stroke="{t.c1}" stroke-width="2" style="animation-delay:-{i * .5}s"/>',
                decode(f"{value:,}", x + tw / 2, y + 60, "num", t.text, delay=i * .25),
                f'<text class="lab" x="{x + tw / 2}" y="{y + 90}" text-anchor="middle">{label}</text>']
    return out + [hx.front, "</svg>"]


def languages(t, data):
    W, H = 600, 340
    hx = hud(t, W, H, rain=14, seed=72, trail=True, scan=6, rain_opacity=.14)
    total = sum(data["languages"].values())
    ranked = sorted(data["languages"].items(), key=lambda kv: -kv[1])
    rows = ranked[:6]
    if len(ranked) > 6:
        rows.append((f"Other ({len(ranked) - 6})", sum(v for _, v in ranked[6:])))
    x0, full, top, step = 168, 316, 76, 36
    peak = max(v for _, v in rows)
    out = [svg_open(W, H, "Languages: " + ", ".join(f"{n} {v / total:.1%}" for n, v in rows)),
           f"<defs>{accent_gradient(t, 'accent')}{hx.defs}</defs>",
           "<style>", hx.css, base_css(t),
           "@keyframes fill{from{transform:scaleX(0)}to{transform:none}}"
           f".bar{{transform-origin:{x0}px 0;animation:fill 1.4s cubic-bezier(.2,.8,.2,1) both}}",
           "@keyframes run{0%,30%{transform:translateX(-60px);opacity:0}35%{opacity:.8}100%{transform:translateX(330px);opacity:0}}"
           ".run{animation:run 3.4s linear infinite}", "</style>", hx.back,
           heading(t, "./languages --by-size")]
    for i, (name, value) in enumerate(rows):
        y = top + i * step
        w = max(3, full * value / peak)
        out += [f'<text class="val" x="32" y="{y + 13}">{esc(name)}</text>',
                f'<rect x="{x0}" y="{y}" width="{full}" height="16" fill="{t.heat[0]}"/>',
                f'<clipPath id="b{i}"><rect x="{x0}" y="{y}" width="{w:.1f}" height="16"/></clipPath>',
                f'<g clip-path="url(#b{i})"><rect class="bar" x="{x0}" y="{y}" width="{w:.1f}" height="16" fill="{t.heat[3]}" '
                f'style="animation-delay:{i * .12:.2f}s"/><rect class="run" x="{x0}" y="{y}" width="46" height="16" fill="{t.accent[2]}" '
                f'style="animation-delay:{i * .2:.1f}s"/></g>',
                f'<text class="val" x="{W - 32}" y="{y + 13}" text-anchor="end">{value / total:.1%}</text>']
    return out + [hx.front, "</svg>"]


def velocity(t, payload):
    """Contributions per 7 days over the last year (windows end on the latest day)."""
    W, H = 1200, 330
    counts = {d["date"]: d.get("count", 0) for d in payload["days"]}
    last = max(map(date.fromisoformat, counts))
    ends = [last - timedelta(days=7 * k) for k in range(51, -1, -1)]
    series = [sum(counts.get((e - timedelta(days=k)).isoformat(), 0) for k in range(7)) for e in ends]
    x0, x1, y0, y1 = 70, W - 50, H - 52, 84
    tick = next(s for s in (1, 2, 5, 10, 15, 20, 25, 50, 100, 200, 500, 1000) if max(series) <= s * 4)
    peak_y = tick * 4
    pts = [(x0 + i * (x1 - x0) / 51, y0 - v / peak_y * (y0 - y1)) for i, v in enumerate(series)]
    line = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    hx = hud(t, W, H, rain=26, seed=73, trail=True, scan=5, rain_opacity=.11)
    out = [svg_open(W, H, f"Contributions per week over the last year, peaking at {max(series)}"),
           f"<defs>{accent_gradient(t, 'accent')}{hx.defs}"
           f'<linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t.c1}" stop-opacity=".32"/>'
           f'<stop offset="1" stop-color="{t.c1}" stop-opacity="0"/></linearGradient></defs>',
           "<style>", hx.css, base_css(t),
           "@keyframes draw{from{stroke-dashoffset:1000}to{stroke-dashoffset:0}}.line{stroke-dasharray:1000;animation:draw 3s ease-out both}",
           "@keyframes show{from{opacity:0}to{opacity:1}}.area{animation:show 1.5s 2s both}",
           "@keyframes ping{0%{transform:none;opacity:.8}100%{transform:scale(4);opacity:0}}"
           ".ping{transform-box:fill-box;transform-origin:center;animation:ping 1.6s ease-out infinite}", "</style>", hx.back,
           heading(t, "./velocity --contributions-per-week")]
    for k in range(5):
        y = y0 - k * (y0 - y1) / 4
        out.append(f'<path d="M{x0} {y:.1f}H{x1}" stroke="{t.line}"/><text class="ax" x="{x0 - 12}" y="{y + 4:.1f}" text-anchor="end">{k * tick}</text>')
    for i in range(1, 51):
        if ends[i].month != ends[i - 1].month:
            out.append(f'<text class="ax" x="{pts[i][0]:.1f}" y="{y0 + 24}" text-anchor="middle">{ends[i]:%b}</text>')
    out += [f'<path class="area" d="{line}L{x1} {y0}L{x0} {y0}Z" fill="url(#area)"/>',
            f'<path class="line" d="{line}" pathLength="1000" fill="none" stroke="{t.c1}" stroke-width="2.2" stroke-linejoin="round"/>',
            f'<circle r="4.5" fill="{t.text}" opacity="0"><set attributeName="opacity" to="1" begin="3s"/>'
            f'<animateMotion path="{line}" dur="6s" begin="3s" repeatCount="indefinite"/></circle>']
    best = series.index(max(series))
    bx, by = pts[best]
    anchor = "end" if bx > W * .8 else "start"
    out += [f'<circle class="ping" cx="{bx:.1f}" cy="{by:.1f}" r="5" fill="{t.c3}"/><circle cx="{bx:.1f}" cy="{by:.1f}" r="5" fill="{t.c3}" stroke="{t.bg}" stroke-width="2"/>',
            f'<text class="val" x="{bx + (-14 if anchor == "end" else 14):.1f}" y="{by - 8:.1f}" text-anchor="{anchor}">peak {max(series)}</text>',
            hx.front, "</svg>"]
    return out


def snake(t, raw):
    """Frame the generated snake (data/snake.svg) and repaint it in theme colours."""
    paint = {"cb": t.line, "cs": t.c3, "ce": t.heat[0], **{f"c{i}": c for i, c in enumerate(t.heat)}}
    for key, color in paint.items():
        raw = re.sub(rf"--{key}:[^;}}]+", f"--{key}:{color}", raw)
    box = re.search(r'viewBox="([^"]+)"', raw).group(1)
    body = raw[raw.index(">", raw.index("<svg")) + 1:raw.rindex("</svg>")]
    vw, vh = map(float, box.split()[2:])
    W = 1200
    sw = W - 80
    sh = sw * vh / vw
    H = round(sh + 70)
    hx = hud(t, W, H, rain=28, seed=74, trail=True, scan=5, rain_opacity=.13)
    return [svg_open(W, H, "Snake eating my contribution graph"),
            f"<defs>{accent_gradient(t, 'accent')}{hx.defs}</defs>",
            "<style>", hx.css, base_css(t), "</style>", hx.back,
            heading(t, "./worm --target contributions --eat-all"),
            f'<svg x="40" y="54" width="{sw}" height="{sh:.0f}" viewBox="{box}">{body}</svg>',
            hx.front, "</svg>"]


def main():
    data, user = load_json("analytics.json"), load_json("user.json")
    payload = load_json("contributions.json")
    raw = DATA / "snake.svg"
    for t in THEMES:
        if data and user:
            write_svg(t, "stats.svg", totals(t, data, user))
            write_svg(t, "languages.svg", languages(t, data))
        if payload:
            write_svg(t, "velocity.svg", velocity(t, payload))
        if raw.exists():
            write_svg(t, "snake.svg", snake(t, raw.read_text(encoding="utf-8")))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Generate the brand SVGs: hero header, section titles and footer."""
import random

from contrib_stats import compute_stats
from theme import (MONO, THEMES, accent_gradient, circuit, code_rain, decode, esc, glitch, hud, load_json, load_profile,
                   loader, radar, signal, svg_open, write_svg)

W = 1200

SECTIONS = [
    ("about", "01", "The Engineer"),
    ("terminal", "02", "Live Terminal"),
    ("arsenal", "03", "Tech Arsenal"),
    ("work", "04", "Featured Work"),
    ("journey", "05", "The Journey"),
    ("activity", "06", "Contribution Matrix"),
    ("insights", "07", "GitHub Analytics"),
    ("connect", "08", "Let’s Build Together"),
]


def hexdump(t, x, y, w, h, seed=1):
    """Memory dump scrolling upwards inside a small window."""
    rng = random.Random(seed)
    rows = [f"{0x7f00 + i * 8:04x}  " + " ".join(f"{rng.randrange(256):02x}" for _ in range(6)) for i in range(16)]
    lines = "".join(f'<text class="hex" x="{x + 10}" y="{y + 16 + i * 16}" xml:space="preserve"'
                    f'{f" style={chr(34)}fill:{t.c3}{chr(34)}" if i % 7 == 3 else ""}>{r}</text>' for i, r in enumerate(rows * 2))
    return (f'<clipPath id="dump"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#000" fill-opacity=".7" stroke="{t.c1}" stroke-opacity=".4"/>'
            f'<g clip-path="url(#dump)"><g class="dump">{lines}</g></g>')


def header(t, profile, stats):
    H = 500
    cx = W / 2
    hx = hud(t, W, H, cut=26, rain=0, trail=True, scan=5)
    name = profile["name"].upper()

    # rotating roles: each visible for an equal slice of the cycle, typed in and wiped out
    roles = profile["roles"]
    cycle = 3.2 * len(roles)
    slice_pct = 100 / len(roles)
    role_css, role_svg = [], []
    for i, role in enumerate(roles):
        a, b = i * slice_pct, (i + 1) * slice_pct
        role_css.append(
            f"@keyframes role{i}{{0%,{max(a - .01, 0):.2f}%{{opacity:0;clip-path:inset(-10% 100% -10% 0)}}{a:.2f}%{{opacity:1;clip-path:inset(-10% 100% -10% 0)}}"
            f"{a + 7:.2f}%,{b - 3:.2f}%{{opacity:1;clip-path:inset(-10% 0 -10% 0)}}{b:.2f}%{{opacity:1;clip-path:inset(-10% 0 -10% 100%)}}{b + .01:.2f}%,100%{{opacity:0}}}}"
            f".role{i}{{animation:role{i} {cycle:.1f}s linear infinite}}")
        role_svg.append(f'<text class="role role{i}" x="{cx}" y="318" text-anchor="middle"><tspan style="fill:{t.c3}">[</tspan> {esc(role)} '
                        f'<tspan style="fill:{t.c3}">]</tspan></text>')

    facts = ["Open to opportunities", profile["location"],
             f"{stats['total']:,} contributions / year" if stats else f"Building since {profile['since']}"]
    fact_line = f'<tspan style="fill:{t.c1}">  ::  </tspan>'.join(esc(f) for f in facts)
    fit = 'textLength="1010" lengthAdjust="spacingAndGlyphs"'
    return [
        svg_open(W, H, f"{profile['name']} — {profile['headline']}"),
        "<defs>",
        accent_gradient(t, "accent", dur="4s"),
        hx.defs,
        # dims the rain behind the text so the name stays readable
        '<radialGradient id="quiet"><stop offset="0" stop-color="#000" stop-opacity=".88"/>'
        '<stop offset=".6" stop-color="#000" stop-opacity=".62"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>',
        '<filter id="bloom" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="14"/></filter>',
        "</defs>",
        "<style>",
        hx.css,
        f".name{{font:800 100px {MONO}}}",
        f".role{{font:700 27px {MONO};fill:{t.text};opacity:0}}",
        f".cmd{{font:600 17px {MONO};fill:{t.text}}}",
        f".caps{{font:700 16px {MONO};letter-spacing:5px}}",
        f".fact{{font:600 15px {MONO};fill:{t.text}}}",
        f".hud{{font:700 12px {MONO};fill:{t.c1};letter-spacing:2px}}",
        f".hex{{font:500 12px {MONO};fill:{t.heat[3]}}}",
        "@keyframes dump{to{transform:translateY(-256px)}}.dump{animation:dump 9s linear infinite}",
        "@keyframes bloom{0%,100%{opacity:.35}50%{opacity:.7}}.bloom{animation:bloom 3s ease-in-out infinite}",
        *role_css,
        "</style>",
        hx.back,
        '<g clip-path="url(#hx-card)">',
        code_rain(W, H, 46, seed=2329, opacity=0.62),
        f'<ellipse cx="{cx}" cy="230" rx="720" ry="230" fill="url(#quiet)"/>',
        signal(t, W, 462, 26, period=400, dur=5, opacity=0.55),
        "</g>",
        f'<text class="hud" x="50" y="46"><tspan class="hx-blink" style="fill:{t.c3}">●</tspan> LIVE SESSION</text>',
        f'<text class="hud" x="{W - 50}" y="46" text-anchor="end">UPLINK SECURE ▮▮▮▮▯</text>',
        f'<text class="cmd" x="{cx}" y="96" text-anchor="middle"><tspan style="fill:{t.c1}">root@{esc(profile["handle"])}</tspan>:<tspan style="fill:{t.c2}">~</tspan># '
        f'./decrypt --identity<tspan class="hx-blink" style="fill:{t.c1}"> █</tspan></text>',
        f'<text class="name bloom" x="{cx}" y="212" text-anchor="middle" {fit} fill="{t.c1}" filter="url(#bloom)">{esc(name)}</text>',
        glitch(t, name, cx, 212, "name", "url(#accent)", extra=fit),
        decode(profile["headline"].upper(), cx, 258, "caps", t.c2, delay=.5),
        *role_svg,
        loader(t, cx, 350, 460, n=40, height=9),
        f'<text class="hud" x="{cx}" y="384" text-anchor="middle">IDENTITY DECRYPTED</text>',
        f'<text class="fact" x="{cx}" y="424" text-anchor="middle" xml:space="preserve">{fact_line}</text>',
        radar(t, 138, 366, 80, dur=4, blips=7, seed=4),
        hexdump(t, W - 256, 288, 206, 150),
        hx.front,
        "</svg>",
    ]


def section_title(t, num, title):
    H = 150
    cx = W / 2
    seed = int(num)
    hx = hud(t, W, H, rain=26, seed=seed, scan=4, rain_opacity=.3)
    slug = title.lower().replace("’", "").replace(" ", "_")
    return [
        svg_open(W, H, title),
        f"<defs>{accent_gradient(t, 'accent', dur='4s')}{hx.defs}"
        '<radialGradient id="quiet"><stop offset=".3" stop-color="#000" stop-opacity=".9"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient></defs>',
        "<style>",
        hx.css,
        f".n{{font:600 15px {MONO};fill:{t.muted}}}",
        f".t{{font:800 48px {MONO};letter-spacing:1px}}",
        "</style>",
        hx.back,
        '<g clip-path="url(#hx-card)">',
        circuit(t, -10, 20, 300, 110, n=6, seed=seed, opacity=.9),
        f'<g transform="matrix(-1 0 0 1 {W} 0)">{circuit(t, -10, 20, 300, 110, n=6, seed=seed + 50, opacity=.9)}</g>',
        f'<ellipse cx="{cx}" cy="75" rx="470" ry="100" fill="url(#quiet)"/>',
        "</g>",
        f'<text class="n" x="{cx}" y="36" text-anchor="middle"><tspan style="fill:{t.c1}">$</tspan> sudo ./{num}_{esc(slug)}.sh'
        f'<tspan class="hx-blink" style="fill:{t.c1}"> █</tspan></text>',
        glitch(t, title.upper(), cx, 90, "t", "url(#accent)", delay=seed * .13),
        loader(t, cx, 114, 340, n=30),
        hx.front,
        "</svg>",
    ]


def footer(t, profile):
    H = 280
    cx = W / 2
    hx = hud(t, W, H, cut=26, rain=44, seed=88, trail=True, scan=5, rain_opacity=.42)
    return [
        svg_open(W, H, "Thanks for visiting"),
        f"<defs>{accent_gradient(t, 'accent', dur='4s')}{hx.defs}"
        '<radialGradient id="quiet"><stop offset=".3" stop-color="#000" stop-opacity=".9"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient></defs>',
        "<style>",
        hx.css,
        f".t{{font:800 54px {MONO}}}",
        f".m{{font:600 17px {MONO};fill:{t.text}}}",
        f".k{{font:700 13px {MONO};fill:{t.c3};letter-spacing:4px}}",
        "</style>",
        hx.back,
        '<g clip-path="url(#hx-card)">',
        f'<ellipse cx="{cx}" cy="110" rx="560" ry="140" fill="url(#quiet)"/>',
        signal(t, W, 212, 34, period=300, dur=3.5, opacity=.9),
        signal(t, W, 212, 22, period=400, dur=6, color=t.c2, opacity=.4, seed=5),
        "</g>",
        f'<text class="k" x="{cx}" y="46" text-anchor="middle"><tspan class="hx-blink">●</tspan> CONNECTION CLOSING</text>',
        glitch(t, "THANKS FOR VISITING", cx, 108, "t", "url(#accent)"),
        f'<text class="m" x="{cx}" y="150" text-anchor="middle"><tspan style="fill:{t.c1}">root@{esc(profile["handle"])}</tspan>:~# exit 0 '
        f'<tspan style="fill:{t.muted}"># see you in the next commit</tspan><tspan class="hx-blink" style="fill:{t.c1}"> █</tspan></text>',
        hx.front,
        "</svg>",
    ]


def main():
    profile = load_profile()
    stats = compute_stats(load_json("contributions.json"))
    for t in THEMES:
        write_svg(t, "header.svg", header(t, profile, stats))
        write_svg(t, "footer.svg", footer(t, profile))
        for slug, num, title in SECTIONS:
            write_svg(t, f"titles/{slug}.svg", section_title(t, num, title))


if __name__ == "__main__":
    main()

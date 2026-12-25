#!/usr/bin/env python3
"""Generate the brand SVGs: hero header, section titles and footer."""
from contrib_stats import compute_stats
from theme import (MONO, SANS, SERIF, THEMES, esc, foil_gradient, glint, guilloche, load_json, load_profile, luxe,
                   ornament, silk, svg_open, write_svg)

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


def deco_corners(t, w, h):
    """Stepped art-deco corners that draw themselves in."""
    d = "M0 74V14H14V0H74M8 60V22H22V8H60"
    return "".join(
        f'<g transform="translate({x} {y}) scale({sx} {sy})"><path class="deco" d="{d}" pathLength="100" fill="none" '
        f'stroke="{t.c1}" stroke-opacity=".75" stroke-width="1.3"/></g>'
        for x, y, sx, sy in ((22, 22, 1, 1), (w - 22, 22, -1, 1), (22, h - 22, 1, -1), (w - 22, h - 22, -1, -1)))


def header(t, profile, stats):
    H = 480
    cx = W / 2
    lx = luxe(t, W, H, r=18, dust=34, seed=2329, sheen=8)
    initials = "".join(word[0] for word in profile["name"].split())
    name = esc(profile["name"].upper())

    # rotating roles: each visible for an equal slice of the cycle
    roles = profile["roles"]
    cycle, slice_pct = 3.2 * len(roles), 100 / len(roles)
    role_css, role_svg = [], []
    for i, role in enumerate(roles):
        a = i * slice_pct
        b = a + slice_pct
        role_css.append(
            f"@keyframes role{i}{{0%,{max(a - 0.01, 0):.2f}%{{opacity:0;transform:translateY(14px)}}"
            f"{a + 4:.2f}%,{b - 4:.2f}%{{opacity:1;transform:none}}{b:.2f}%,100%{{opacity:0;transform:translateY(-14px)}}}}"
            f".role{i}{{animation:role{i} {cycle:.1f}s ease-in-out infinite}}")
        role_svg.append(f'<text class="role role{i}" x="{cx}" y="342" text-anchor="middle">{esc(role)}</text>')

    facts = ["Open to opportunities", profile["location"],
             f"{stats['total']:,} contributions / year" if stats else f"Building since {profile['since']}"]
    fact_line = f'<tspan style="fill:{t.c1}">   ◆   </tspan>'.join(esc(f) for f in facts)

    name_attrs = f'class="name" x="{cx}" y="246" text-anchor="middle" textLength="900" lengthAdjust="spacingAndGlyphs"'
    return [
        svg_open(W, H, f"{profile['name']} — {profile['headline']}"),
        "<defs>",
        foil_gradient(t, "foil", dur="7s"),
        lx.defs,
        f'<radialGradient id="halo"><stop offset="0" stop-color="{t.c1}" stop-opacity=".2"/>'
        f'<stop offset="1" stop-color="{t.c1}" stop-opacity="0"/></radialGradient>',
        # dims the engraving and silk behind the text so the name stays readable
        '<radialGradient id="quiet" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#000" stop-opacity=".8"/>'
        '<stop offset=".6" stop-color="#000" stop-opacity=".55"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>',
        f'<clipPath id="open"><rect x="0" y="150" width="{W}" height="130">'
        f'<animate attributeName="x" values="{cx};0" dur="1.8s" calcMode="spline" keySplines=".2 .8 .2 1" keyTimes="0;1"/>'
        f'<animate attributeName="width" values="0;{W}" dur="1.8s" calcMode="spline" keySplines=".2 .8 .2 1" keyTimes="0;1"/>'
        "</rect></clipPath>",
        "</defs>",
        "<style>",
        lx.css,
        f".name{{font:700 92px {SERIF};letter-spacing:4px}}",
        f".role{{font:italic 400 30px {SERIF};fill:{t.text};letter-spacing:1px;opacity:0}}",
        f".caps{{font:600 14px {SANS};fill:{t.muted};letter-spacing:7px}}",
        f".fact{{font:500 15px {SANS};fill:{t.text};letter-spacing:1px}}",
        f".mono{{font:700 25px {SERIF};letter-spacing:1px}}",
        "@keyframes deco{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}"
        ".deco{stroke-dasharray:100;animation:deco 2.6s ease-out both}",
        "@keyframes breathe{0%,100%{opacity:.55;transform:none}50%{opacity:1;transform:scale(1.12)}}"
        f".halo{{transform-origin:{cx}px 220px;animation:breathe 7s ease-in-out infinite}}",
        "@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}.in{animation:rise 1.2s ease-out .6s both}",
        *role_css,
        "</style>",
        lx.back,
        '<g clip-path="url(#lx-card)">',
        f'<ellipse class="halo" cx="{cx}" cy="220" rx="560" ry="250" fill="url(#halo)"/>',
        guilloche(t, cx, 226, 420, n=26, squash=0.42, dur=160, opacity=0.24),
        guilloche(t, cx, 226, 250, n=18, squash=0.62, dur=110, opacity=0.2, reverse=True),
        silk(t, W, 370, 62, strands=18, spread=7, dur=20, opacity=0.5),
        f'<ellipse cx="{cx}" cy="268" rx="620" ry="190" fill="url(#quiet)"/>',
        "</g>",
        deco_corners(t, W, H),
        # monogram crest
        f'<circle cx="{cx}" cy="82" r="33" fill="{t.bg}" stroke="url(#foil)" stroke-width="1.5"/>',
        f'<circle class="lx-turn" cx="{cx}" cy="82" r="40" fill="none" stroke="{t.c1}" stroke-width="3" stroke-dasharray="1 5.28" '
        f'style="transform-origin:{cx}px 82px;animation-duration:30s"/>',
        f'<text class="mono" x="{cx}" y="91" text-anchor="middle" fill="url(#foil)">{esc(initials)}</text>',
        f'<text class="caps in" x="{cx + 3}" y="158" text-anchor="middle">{esc(profile["headline"].upper())}</text>',
        f'<g clip-path="url(#open)"><text {name_attrs} fill="url(#foil)">{name}</text></g>',
        glint(163, 184, 20, 1.6), glint(618, 178, 15, 3.4, 6), glint(1034, 238, 22, 4.4, 7),
        ornament(t, cx, 288, 270),
        *role_svg,
        f'<text class="fact in" x="{cx}" y="404" text-anchor="middle" xml:space="preserve">{fact_line}</text>',
        lx.front,
        "</svg>",
    ]


def section_title(t, num, title):
    H = 150
    cx = W / 2
    lx = luxe(t, W, H, dust=8, seed=int(num), sheen=7)
    return [
        svg_open(W, H, title),
        f"<defs>{foil_gradient(t, 'foil', dur='6s')}{lx.defs}</defs>",
        "<style>",
        lx.css,
        f".n{{font:italic 400 19px {SERIF};fill:{t.muted};letter-spacing:2px}}",
        f".t{{font:700 50px {SERIF};letter-spacing:1px}}",
        "@keyframes rise{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}.in{animation:rise 1s ease-out both}",
        "</style>",
        lx.back,
        '<g clip-path="url(#lx-card)">',
        guilloche(t, 0, H / 2, 150, n=16, squash=0.45, dur=80, opacity=0.3),
        guilloche(t, W, H / 2, 150, n=16, squash=0.45, dur=80, opacity=0.3, reverse=True),
        "</g>",
        f'<text class="n in" x="{cx}" y="36" text-anchor="middle">N° {num}</text>',
        f'<text class="t in" x="{cx}" y="90" text-anchor="middle" fill="url(#foil)">{esc(title)}</text>',
        ornament(t, cx, 120, 230),
        lx.front,
        "</svg>",
    ]


def footer(t, profile):
    H = 280
    cx = W / 2
    lx = luxe(t, W, H, r=18, dust=24, seed=88, sheen=8)
    return [
        svg_open(W, H, "Thanks for visiting"),
        f"<defs>{foil_gradient(t, 'foil', dur='6s')}{lx.defs}</defs>",
        "<style>",
        lx.css,
        f".t{{font:700 54px {SERIF};letter-spacing:1px}}",
        f".m{{font:italic 400 21px {SERIF};fill:{t.text}}}",
        f".k{{font:600 12px {SANS};fill:{t.muted};letter-spacing:5px}}",
        "</style>",
        lx.back,
        '<g clip-path="url(#lx-card)">',
        silk(t, W, 215, 30, strands=14, spread=6, dur=15, opacity=0.5, waves=2),
        "</g>",
        f'<text class="t" x="{cx}" y="92" text-anchor="middle" fill="url(#foil)">Thanks for visiting</text>',
        glint(822, 52, 16, 2), glint(384, 96, 12, 3.6, 6),
        ornament(t, cx, 122, 200),
        f'<text class="m" x="{cx}" y="160" text-anchor="middle">See you in the next commit</text>',
        f'<text class="k" x="{cx + 2}" y="256" text-anchor="middle">{esc(profile["name"].upper())}</text>',
        lx.front,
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

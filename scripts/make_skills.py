#!/usr/bin/env python3
"""Generate the three expertise pillars and the full skills board from data/profile.json."""
import math

from theme import MONO, SANS, SERIF, THEMES, esc, foil_gradient, glint, guilloche, load_profile, luxe, svg_open, write_svg

W = 1200


def icon_ai(t, cx, cy):
    """Neural network with signals running along its links."""
    layers = [[(-52, y) for y in (-24, 0, 24)], [(0, y) for y in (-36, -12, 12, 36)], [(52, y) for y in (-14, 14)]]
    out = []
    for a, b in zip(layers, layers[1:]):
        for i, (x1, y1) in enumerate(a):
            for j, (x2, y2) in enumerate(b):
                d = f"M{cx + x1} {cy + y1}L{cx + x2} {cy + y2}"
                out.append(f'<path d="{d}" stroke="{t.line}"/><path class="sig" d="{d}" pathLength="100" stroke="{t.c1}" '
                           f'stroke-width="1.6" style="animation-delay:{(i * 5 + j * 3) % 7 * .3:.1f}s"/>')
    out += [f'<circle cx="{cx + x}" cy="{cy + y}" r="5" fill="{t.bg}" stroke="{t.c1}" stroke-width="2"/>' for l in layers for x, y in l]
    return "".join(out)


def icon_stack(t, cx, cy):
    """Three layers floating apart and back together."""
    return "".join(
        f'<path class="layer" d="M{cx} {cy + dy - 24}l56 24l-56 24l-56 -24Z" fill="{t.panel}" stroke="{c}" stroke-width="2" '
        f'style="--d:{shift}px"/>' for dy, c, shift in ((16, t.heat[2], 9), (0, t.c1, 0), (-16, t.foil[2], -9)))


def icon_cloud(t, cx, cy):
    """Containers circling a cloud."""
    ring = f"M{cx - 64} {cy}a64 32 0 1 1 128 0a64 32 0 1 1 -128 0"
    boxes = "".join(f'<rect x="-6" y="-6" width="12" height="12" rx="2" fill="{t.bg}" stroke="{t.c1}" stroke-width="2">'
                    f'<animateMotion path="{ring}" dur="9s" begin="-{i * 2.25}s" repeatCount="indefinite"/></rect>' for i in range(4))
    return (f'<path d="{ring}" stroke="{t.line}" fill="none"/><path d="M{cx - 26} {cy + 16}a14 14 0 0 1 0 -28a20 20 0 0 1 38 -4'
            f'a16 16 0 0 1 14 32Z" fill="{t.panel}" stroke="{t.c1}" stroke-width="2"/>{boxes}')


def pillars(t, profile):
    H = 250
    lx = luxe(t, W, H, dust=14, seed=3, sheen=8)
    col = W / 3
    out = [
        svg_open(W, H, "; ".join(f"{title}: {', '.join(items)}" for title, items in profile["pillars"])),
        f"<defs>{foil_gradient(t, 'foil')}{lx.defs}</defs>",
        "<style>", lx.css,
        f".t{{font:700 28px {SERIF}}}.s{{font:500 15px {SANS};fill:{t.text};fill-opacity:.85}}",
        "@keyframes sig{0%{stroke-dashoffset:20}60%,100%{stroke-dashoffset:-100}}"
        ".sig{stroke-dasharray:20 200;stroke-dashoffset:20;animation:sig 2.4s ease-in-out infinite}",
        "@keyframes layer{0%,100%{transform:none}50%{transform:translateY(var(--d))}}.layer{animation:layer 3.6s ease-in-out infinite}",
        "@keyframes rise{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}.r{animation:rise .9s ease-out both}",
        "</style>",
        lx.back,
    ]
    for i, ((title, items), icon) in enumerate(zip(profile["pillars"], (icon_ai, icon_stack, icon_cloud))):
        cx = round(col * (i + .5))
        out.append(f'<g class="r" style="animation-delay:{i * .2:.1f}s">{icon(t, cx, 84)}'
                   f'<text class="t" x="{cx}" y="180" text-anchor="middle" fill="url(#foil)">{esc(title)}</text>'
                   f'<text class="s" x="{cx}" y="212" text-anchor="middle">{esc("  ·  ".join(items))}</text></g>')
        if i:
            out.append(f'<path d="M{col * i:g} 44V206" stroke="{t.line}"/><path class="lx-beat" d="M{col * i:g} 119l6 6l-6 6l-6 -6Z" fill="{t.c1}"/>')
    return out + [lx.front, "</svg>"]


def board(t, profile):
    rows, step, top = profile["skills"], 62, 34
    H = top * 2 + len(rows) * step
    lx = luxe(t, W, H, dust=16, seed=7, sheen=9, trail=True)
    out = [
        svg_open(W, H, "Skills: " + "; ".join(f"{label}: {', '.join(items)}" for label, items in rows)),
        f"<defs>{foil_gradient(t, 'foil')}{lx.defs}</defs>",
        "<style>", lx.css,
        f".l{{font:italic 400 23px {SERIF}}}.c{{font:600 15px {MONO};fill:{t.text}}}",
        # a wave of light travels over the chips, left to right and top to bottom
        f"@keyframes lit{{0%,22%,100%{{stroke:{t.line};fill:{t.panel}}}8%{{stroke:{t.foil[2]};fill:#2A2110}}}}.chip{{animation:lit 7s ease-in-out infinite}}",
        "@keyframes rise{from{opacity:0;transform:translateX(-14px)}to{opacity:1;transform:none}}.r{animation:rise .7s ease-out both}",
        "</style>",
        lx.back,
        f'<g clip-path="url(#lx-card)">{guilloche(t, W, H, 300, n=24, squash=.45, dur=120, opacity=.22)}</g>',
    ]
    for r, (label, items) in enumerate(rows):
        y = top + r * step + step / 2
        out.append(f'<g class="r" style="animation-delay:{r * .1:.1f}s"><text class="l" x="52" y="{y + 7:g}" fill="url(#foil)">{esc(label)}</text>')
        x = 250
        for c, item in enumerate(items):
            w = math.ceil(len(item) * 9 + 30)
            out.append(f'<rect class="chip" x="{x}" y="{y - 18:g}" width="{w}" height="36" rx="18" fill="{t.panel}" stroke="{t.line}" stroke-width="1.3" '
                       f'style="animation-delay:{r * .25 + c * .22:.2f}s"/><text class="c" x="{x + w / 2:g}" y="{y + 5:g}" text-anchor="middle">{esc(item)}</text>')
            x += w + 10
        out.append("</g>")
        if r:
            out.append(f'<path d="M52 {top + r * step}H{W - 52}" stroke="{t.line}" stroke-opacity=".7"/>')
    return out + [glint(W - 60, 44, 16, 2), lx.front, "</svg>"]


def main():
    profile = load_profile()
    for t in THEMES:
        write_svg(t, "pillars.svg", pillars(t, profile))
        write_svg(t, "skills.svg", board(t, profile))


if __name__ == "__main__":
    main()

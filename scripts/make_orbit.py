#!/usr/bin/env python3
"""Generate the tech orbit: skills circle a running watch dial on three rings."""
import math

from theme import MONO, THEMES, esc, foil_gradient, guilloche, load_profile, luxe, svg_open, write_svg

W, H = 1200, 520
CX, CY = W // 2, H // 2
RINGS = [(262, 110, 26), (415, 168, 38), (540, 222, 52)]  # rx, ry, seconds per lap


def ellipse_path(rx, ry):
    return f"M{CX - rx} {CY} a{rx} {ry} 0 1 1 {2 * rx} 0 a{rx} {ry} 0 1 1 {-2 * rx} 0"


def gear(cx, cy, r, teeth, cls, color):
    """Toothed wheel outline with spokes."""
    pts = []
    for i in range(teeth * 4):
        a = 2 * math.pi * i / (teeth * 4)
        rr = r if i % 4 in (0, 1) else r * 0.87
        pts.append(f"{cx + rr * math.cos(a):.1f} {cy + rr * math.sin(a):.1f}")
    spokes = "".join(f"M{cx} {cy}L{cx + r * .7 * math.cos(a):.1f} {cy + r * .7 * math.sin(a):.1f}"
                     for a in (2 * math.pi * k / 5 for k in range(5)))
    return (f'<g class="{cls}" style="transform-origin:{cx}px {cy}px" fill="none" stroke="{color}" stroke-width="1.2">'
            f'<path d="M{"L".join(pts)}Z{spokes}"/><circle cx="{cx}" cy="{cy}" r="{r * .7:.1f}"/></g>')


def dial(t):
    ticks = "".join(
        f'<line x1="{CX}" y1="{CY - 72}" x2="{CX}" y2="{CY - (62 if i % 5 == 0 else 67)}" stroke-width="{2 if i % 5 == 0 else 1}" '
        f'transform="rotate({i * 6} {CX} {CY})"/>' for i in range(60))

    def hand(cls, length, width, color, tail=0):
        return (f'<line class="hand {cls}" x1="{CX}" y1="{CY + tail}" x2="{CX}" y2="{CY - length}" stroke="{color}" '
                f'stroke-width="{width}" stroke-linecap="round"/>')
    return "".join([
        f'<circle cx="{CX}" cy="{CY}" r="80" fill="{t.bg}" stroke="url(#foil)" stroke-width="3"/>',
        f'<clipPath id="face"><circle cx="{CX}" cy="{CY}" r="60"/></clipPath>',
        f'<g clip-path="url(#face)" opacity=".6">{gear(CX - 24, CY + 20, 30, 14, "cog", t.heat[2])}'
        f'{gear(CX + 27, CY + 14, 21, 10, "cog rev", t.heat[2])}{gear(CX + 4, CY - 30, 24, 12, "cog rev", t.heat[2])}</g>',
        f'<g stroke="{t.c1}">{ticks}</g>',
        hand("hh", 32, 4, t.c1), hand("mm", 50, 2.6, t.text), hand("ss", 58, 1.2, t.c3, 14),
        f'<circle cx="{CX}" cy="{CY}" r="4" fill="{t.c1}"/>',
    ])


def render(t, profile):
    ring_colors = [t.c1, t.c2, t.c3]
    lx = luxe(t, W, H, r=18, dust=20, seed=60, sheen=10)
    out = [
        svg_open(W, H, "Tech stack orbit: " + ", ".join(s for ring in profile["orbit"] for s in ring)),
        "<defs>",
        foil_gradient(t, "foil", dur="4s"),
        lx.defs,
        f'<radialGradient id="core"><stop offset="0" stop-color="{t.c1}" stop-opacity=".45"/>'
        f'<stop offset="1" stop-color="{t.c1}" stop-opacity="0"/></radialGradient>',
        "</defs>",
        "<style>",
        lx.css,
        f".pill{{font:600 14px {MONO};fill:{t.text}}}",
        "@keyframes breathe{0%,100%{transform:scale(1)}50%{transform:scale(1.18)}}",
        f".glow{{transform-origin:{CX}px {CY}px;animation:breathe 4s ease-in-out infinite}}",
        "@keyframes spin{to{transform:rotate(360deg)}}",
        f".hand{{transform-origin:{CX}px {CY}px}}",
        ".ss{animation:spin 12s linear infinite}.mm{animation:spin 60s linear -10s infinite}.hh{animation:spin 720s linear -610s infinite}",
        ".cog{animation:spin 14s linear infinite}.rev{animation:spin 10s linear infinite reverse}",
        "@keyframes comet{to{stroke-dashoffset:-1000}}.comet{animation:comet 6s linear infinite}",
        "</style>",
        lx.back,
        f'<g clip-path="url(#lx-card)">{guilloche(t, CX, CY, 560, n=30, squash=.36, dur=200, opacity=.13)}</g>',
        f'<circle class="glow" cx="{CX}" cy="{CY}" r="150" fill="url(#core)"/>',
    ]
    for i, ((rx, ry, _), color) in enumerate(zip(RINGS, ring_colors)):
        path = ellipse_path(rx, ry)
        rev = ";animation-direction:reverse" if i % 2 else ""
        out.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-opacity=".3"/>')
        out.append(f'<path class="comet" d="{path}" pathLength="1000" fill="none" stroke="url(#foil)" stroke-width="2.5" '
                   f'stroke-linecap="round" stroke-dasharray="90 910" style="animation-duration:{6 + i * 2}s{rev}"/>')
    out.append(dial(t))

    # labels riding the rings (animateMotion keeps them upright)
    for ring_idx, ((rx, ry, lap), skills) in enumerate(zip(RINGS, profile["orbit"])):
        path = ellipse_path(rx, ry)
        color = ring_colors[ring_idx]
        reverse = ring_idx % 2 == 1
        for i, skill in enumerate(skills):
            w = len(skill) * 8.6 + 42
            offset = lap * i / len(skills)
            motion = (f'<animateMotion dur="{lap}s" repeatCount="indefinite" begin="-{offset:.2f}s" path="{path}"'
                      + (' keyPoints="1;0" keyTimes="0;1" calcMode="linear"' if reverse else "") + "/>")
            out.append(
                f"<g>{motion}"
                f'<rect x="{-w / 2:.0f}" y="-16" width="{w:.0f}" height="32" rx="16" fill="{t.panel}" stroke="{color}" stroke-opacity=".7"/>'
                f'<path d="M{-w / 2 + 16:.0f} -5l5 5l-5 5l-5 -5Z" fill="{color}"/>'
                f'<text class="pill" x="{-w / 2 + 28:.0f}" y="5">{esc(skill)}</text></g>'
            )
    out += [lx.front, "</svg>"]
    return out


def main():
    profile = load_profile()
    for t in THEMES:
        write_svg(t, "orbit.svg", render(t, profile))


if __name__ == "__main__":
    main()

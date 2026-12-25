#!/usr/bin/env python3
"""Generate the tech orbit: skills circle a radar core on three rings."""
from theme import MONO, THEMES, accent_gradient, esc, hud, load_profile, radar, svg_open, write_svg

W, H = 1200, 520
CX, CY = W // 2, H // 2
RINGS = [(262, 110, 26), (415, 168, 38), (540, 222, 52)]  # rx, ry, seconds per lap


def ellipse_path(rx, ry):
    return f"M{CX - rx} {CY} a{rx} {ry} 0 1 1 {2 * rx} 0 a{rx} {ry} 0 1 1 {-2 * rx} 0"


def render(t, profile):
    ring_colors = [t.c1, t.c2, t.c3]
    hx = hud(t, W, H, cut=26, rain=30, seed=60, trail=True, scan=5, rain_opacity=.2)
    out = [
        svg_open(W, H, "Tech stack orbit: " + ", ".join(s for ring in profile["orbit"] for s in ring)),
        "<defs>",
        accent_gradient(t, "accent", dur="4s"),
        hx.defs,
        f'<radialGradient id="core"><stop offset="0" stop-color="{t.c1}" stop-opacity=".45"/>'
        f'<stop offset="1" stop-color="{t.c1}" stop-opacity="0"/></radialGradient>',
        "</defs>",
        "<style>",
        hx.css,
        f".pill{{font:600 14px {MONO};fill:{t.text}}}",
        "@keyframes breathe{0%,100%{transform:scale(1)}50%{transform:scale(1.18)}}",
        f".glow{{transform-origin:{CX}px {CY}px;animation:breathe 4s ease-in-out infinite}}",
        "@keyframes spin{to{transform:rotate(360deg)}}",
        f".ring{{transform-origin:{CX}px {CY}px;animation:spin 14s linear infinite}}",
        "@keyframes comet{to{stroke-dashoffset:-1000}}.comet{animation:comet 6s linear infinite}",
        "</style>",
        hx.back,
        f'<g clip-path="url(#hx-card)">{radar(t, CX, CY, 620, dur=6, blips=16, seed=9, squash=.41)}</g>',
        f'<circle class="glow" cx="{CX}" cy="{CY}" r="150" fill="url(#core)"/>',
    ]
    for i, ((rx, ry, _), color) in enumerate(zip(RINGS, ring_colors)):
        path = ellipse_path(rx, ry)
        rev = ";animation-direction:reverse" if i % 2 else ""
        out.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-opacity=".3"/>')
        out.append(f'<path class="comet" d="{path}" pathLength="1000" fill="none" stroke="url(#accent)" stroke-width="2.5" '
                   f'stroke-linecap="round" stroke-dasharray="90 910" style="animation-duration:{3 + i}s{rev}"/>')
    out += [f'<circle cx="{CX}" cy="{CY}" r="84" fill="{t.bg}" stroke="url(#accent)" stroke-width="2.5"/>',
            f'<circle class="ring" cx="{CX}" cy="{CY}" r="92" fill="none" stroke="{t.c1}" stroke-width="5" stroke-dasharray="3 9.04"/>',
            radar(t, CX, CY, 74, dur=3, blips=6, seed=2)]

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
                f'<rect x="{-w / 2:.0f}" y="-16" width="{w:.0f}" height="32" fill="{t.panel}" stroke="{color}" stroke-opacity=".7"/>'
                f'<path class="hx-blink" d="M{-w / 2 + 11:.0f} -5h9v10h-9Z" fill="{color}" style="animation-delay:-{i * .17:.2f}s"/>'
                f'<text class="pill" x="{-w / 2 + 28:.0f}" y="5">{esc(skill)}</text></g>'
            )
    out += [hx.front, "</svg>"]
    return out


def main():
    profile = load_profile()
    for t in THEMES:
        write_svg(t, "orbit.svg", render(t, profile))


if __name__ == "__main__":
    main()

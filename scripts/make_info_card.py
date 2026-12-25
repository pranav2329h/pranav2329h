#!/usr/bin/env python3
"""Generate the identity card: animated hologram portrait + neofetch facts.

Portrait loop (CYCLE seconds), in front of slowly rotating gold rings:
  1. gold halftone dots ripple outwards from the face
  2. a light beam sweeps upwards, turning the dots into the real photo
  3. a target reticle locks on to the face while the photo slowly zooms
  4. the photo splits into vertical strips that slide away, then it loops

The photo comes from data/avatar.jpg (create it with scripts/set_photo.py). A plain
white background is cut out automatically. Without a photo, an animated monogram is
shown instead. Live stats come from contributions.json.
"""
import base64
import io
import math

from contrib_stats import compute_stats
from theme import (AVATAR, MONO, SERIF, THEMES, esc, foil_gradient, glint, guilloche, load_json, load_profile, luxe,
                   svg_open, window_chrome, write_svg)

W, H = 1200, 540
PX, PY, PW, PH = 40, 76, 336, 420          # photo frame (4:5)
ROW_X, VAL_X, ROW_Y0, ROW_STEP = 430, 570, 150, 28
FX, FY = PX + PW * 0.5, PY + PH * 0.39     # face centre inside the frame
DOT = 8                                     # halftone cell size in px
RINGS = 14                                  # ripple groups, animated one after another
STRIPS = 7                                  # vertical strips for the exit
CYCLE = 14
BEAM = (0.20, 0.34)                         # when the beam sweeps, as fractions of CYCLE


def cut_out(img):
    """Make a plain white background transparent, keeping soft hair edges."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter

    # Flood from the top corners only, so an enclosed white shirt is never removed.
    key = (255, 0, 255)
    flood = img.copy()
    for corner in ((0, 0), (img.width - 1, 0)):
        if min(img.getpixel(corner)) > 235:
            ImageDraw.floodfill(flood, corner, key, thresh=40)
    r, g, b = ImageChops.difference(flood, Image.new("RGB", img.size, key)).split()
    background = ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 0 if v else 255)

    # Next to the background, darkness is a good estimate of coverage.
    near = background.filter(ImageFilter.MaxFilter(7))
    # Around the hair (upper half) look further in, for white trapped between curls, but
    # only at grey pixels so skin stays solid.
    grey = img.convert("HSV").getchannel("S").point(lambda v: 255 if v < 50 else 0)
    curls = ImageChops.darker(background.filter(ImageFilter.MaxFilter(41)), grey)
    curls.paste(0, (0, img.height // 2, img.width, img.height))
    near = ImageChops.lighter(near, curls)
    coverage = img.convert("L").point(lambda v: max(0, min(255, round((245 - v) * 255 / 165))))
    alpha = Image.composite(coverage, Image.new("L", img.size, 255), near)
    alpha = Image.composite(Image.new("L", img.size, 0), alpha, background)

    # Remove the white that bled into half-covered pixels, so there is no pale halo.
    data = bytearray()
    for (red, green, blue), a in zip(zip(*[iter(img.tobytes())] * 3), alpha.tobytes()):
        for v in (red, green, blue):
            data.append(max(0, min(255, 255 - (255 - v) * 255 // a)) if a else 0)
        data.append(a)
    return Image.frombytes("RGBA", img.size, bytes(data))


def load_avatar():
    """Prepare every representation of the photo the animation needs, or None."""
    if not AVATAR.exists():
        return None
    from PIL import Image, ImageOps  # only needed when a photo is present

    img = ImageOps.exif_transpose(Image.open(AVATAR)).convert("RGB")
    img = ImageOps.fit(img, (PW * 3 // 2, PH * 3 // 2), Image.Resampling.LANCZOS, centering=(0.5, 0.35))
    cut = cut_out(img)
    buf = io.BytesIO()
    cut.save(buf, "WEBP", quality=86, method=6)

    size = (PW // DOT, PH // DOT)
    return {
        "photo": base64.b64encode(buf.getvalue()).decode("ascii"),
        "tone": ImageOps.autocontrast(img.convert("L")).resize(size, Image.Resampling.BOX),
        "alpha": cut.getchannel("A").resize(size, Image.Resampling.BOX),
    }


def halftone(t, avatar):
    """Dots sized by tone, grouped into rings so they can ripple out from the face."""
    tone, alpha = avatar["tone"], avatar["alpha"]
    rings = [[] for _ in range(RINGS)]
    far = math.hypot(PW / 2, PY + PH - FY)
    top = (PH - tone.height * DOT) / 2
    for r in range(tone.height):
        for c in range(tone.width):
            if alpha.getpixel((c, r)) < 110:
                continue
            v = tone.getpixel((c, r)) / 255
            cx, cy = PX + (c + .5) * DOT, PY + top + (r + .5) * DOT
            ring = min(RINGS - 1, int(math.hypot(cx - FX, cy - FY) / far * RINGS))
            rings[ring].append(f'<circle cx="{cx:g}" cy="{cy:g}" r="{0.9 + 3.3 * v:.1f}"/>')
    return "".join(f'<g class="ring" style="animation-delay:{i * .09:.2f}s">{"".join(dots)}</g>'
                   for i, dots in enumerate(rings))


def beam_clip(cid, start, end):
    """Clip rect animated between two (y, height) states while the beam sweeps."""
    b0, b1 = BEAM
    anims = "".join(
        f'<animate attributeName="{name}" values="{v0};{v0};{v1};{v1}" keyTimes="0;{b0};{b1};1" dur="{CYCLE}s" '
        f'repeatCount="indefinite"/>' for name, v0, v1 in zip(("y", "height"), start, end) if v0 != v1)
    return f'<clipPath id="{cid}"><rect x="{PX}" y="{end[0]}" width="{PW}" height="{end[1]}">{anims}</rect></clipPath>'


def halo():
    rings = [(118, 2, "150 90 20 111", "26s", ""), (140, 1.5, "4 10", "40s", " rev"), (166, 2.5, "210 311", "18s", "")]
    return "".join(
        f'<circle class="halo{rev}" cx="{FX:g}" cy="{FY:g}" r="{r}" fill="none" stroke="url(#foil)" stroke-width="{sw}" '
        f'stroke-dasharray="{dash}" opacity=".7" style="animation-duration:{dur}"/>' for r, sw, dash, dur, rev in rings)


def reticle(t):
    hw, hh, s = 78, 98, 20
    d = "".join(f"M{FX + sx * hw:g} {FY + sy * (hh - s):g}V{FY + sy * hh:g}H{FX + sx * (hw - s):g}"
                for sx in (-1, 1) for sy in (-1, 1))
    return (f'<g class="lock"><path d="{d}" fill="none" stroke="{t.c1}" stroke-width="2.5"/></g>')


def photo_panel(t, avatar, handle):
    x, y, w, h = PX, PY, PW, PH
    out = [
        f'<clipPath id="frame"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18"/></clipPath>',
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="{t.bg}"/>',
        '<g clip-path="url(#frame)">',
    ]
    if avatar:
        # Embed the photo once; every strip references it with <use>.
        sw = w / STRIPS
        strips = "".join(f'<clipPath id="v{i}"><rect x="{x + i * sw:g}" y="{y}" width="{sw + .5:g}" height="{h}"/></clipPath>'
                         for i in range(STRIPS))
        out += [
            f'<defs><image id="ph" href="data:image/webp;base64,{avatar["photo"]}" x="{x}" y="{y}" width="{w}" height="{h}"/>'
            f"{strips}{beam_clip('shown', (y + h, 0), (y, h))}{beam_clip('dotted', (y, h), (y, 0))}</defs>",
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#glow)"/>',
            halo(),
            f'<g clip-path="url(#dotted)" fill="url(#dots)">{halftone(t, avatar)}</g>',
            '<g clip-path="url(#shown)"><g class="zoom">',
            *(f'<g class="{"up" if i % 2 else "down"}" style="animation-delay:{i * .06:.2f}s">'
              f'<g clip-path="url(#v{i})"><use href="#ph"/></g></g>' for i in range(STRIPS)),
            "</g></g>",
            reticle(t),
            f'<rect class="sweep" x="{x}" y="{y + h}" width="{w}" height="60" fill="url(#beam)"/>',
        ]
    else:
        out += [
            f'<circle class="spin" cx="{x + w / 2}" cy="{y + h / 2 - 20}" r="104" fill="none" stroke="url(#foil)" '
            f'stroke-width="3" stroke-dasharray="120 533" stroke-linecap="round"/>',
            f'<circle cx="{x + w / 2}" cy="{y + h / 2 - 20}" r="90" fill="none" stroke="{t.line}"/>',
            f'<text class="mono" x="{x + w / 2}" y="{y + h / 2 + 8}" text-anchor="middle" fill="url(#foil)">PH</text>',
        ]
    out += [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#crt)"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="44" fill="url(#shadeTop)"/>',
        f'<rect x="{x}" y="{y + h - 54}" width="{w}" height="54" fill="url(#shade)"/>',
        "</g>",
        f'<text class="hud" x="{x + 16}" y="{y + 27}"><tspan class="pulse" style="fill:{t.c3}">●</tspan> '
        f'{"REC" if avatar else "ID.CARD"}</text>',
    ]
    if avatar:
        for cls, label in (("lbl1", "HOLOGRAM ▸ SYNC"), ("lbl2", "IDENTITY ✔ LOCKED")):
            out.append(f'<text class="hud {cls}" x="{x + w - 16}" y="{y + 27}" text-anchor="end">{label}</text>')
    else:
        out.append(f'<text class="hud" x="{x + w - 16}" y="{y + 27}" text-anchor="end">v1.0</text>')
    out += [
        f'<text class="tag" x="{x + 16}" y="{y + h - 20}">{esc(handle.upper())} '
        f'<tspan style="fill:{t.ok}">// VERIFIED ✔</tspan></text>',
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="none" stroke="{t.line}" stroke-width="1.5"/>',
        f'<rect class="trail" x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="none" stroke="url(#foil)" '
        f'stroke-width="3" pathLength="1000" stroke-dasharray="180 820" stroke-linecap="round"/>',
    ]
    s = 22
    for (bx, by, dx, dy) in [(x - 8, y - 8, 1, 1), (x + w + 8, y - 8, -1, 1), (x - 8, y + h + 8, 1, -1), (x + w + 8, y + h + 8, -1, -1)]:
        out.append(f'<path d="M{bx} {by + dy * s} V{by} H{bx + dx * s}" fill="none" stroke="{t.c1}" stroke-width="2"/>')
    return out


# Phase keyframes, in percent of CYCLE. The sweep must match BEAM, which drives the clips.
PHASE_CSS = f"""
@keyframes ring{{0%{{opacity:0;transform:scale(.55)}}6%{{opacity:1;transform:scale(1.05)}}9%,40%{{opacity:1;transform:none}}41%,100%{{opacity:0;transform:none}}}}
.ring{{transform-origin:{FX:g}px {FY:g}px;animation:ring {CYCLE}s ease-out infinite both}}
@keyframes sweep{{0%,{BEAM[0] * 100:g}%{{opacity:0;transform:none}}{BEAM[0] * 100 + .1:g}%{{opacity:1;transform:none}}{BEAM[1] * 100:g}%{{opacity:1;transform:translateY(-{PH}px)}}{BEAM[1] * 100 + .1:g}%,100%{{opacity:0;transform:translateY(-{PH}px)}}}}
.sweep{{opacity:0;animation:sweep {CYCLE}s linear infinite}}
@keyframes zoom{{0%,34%{{transform:none}}90%,100%{{transform:scale(1.03)}}}}
.zoom{{transform-origin:{FX:g}px {PY + PH}px;animation:zoom {CYCLE}s ease-in-out infinite}}
@keyframes up{{0%,88%{{transform:none}}95%,100%{{transform:translateY(-{PH + 40}px)}}}}
@keyframes down{{0%,88%{{transform:none}}95%,100%{{transform:translateY({PH + 40}px)}}}}
.up,.down{{animation:up {CYCLE}s cubic-bezier(.7,0,.84,0) infinite both}}.down{{animation-name:down}}
@keyframes lock{{0%,37%{{opacity:0;transform:scale(1.7)}}42%{{opacity:1;transform:scale(.95)}}44%{{opacity:1;transform:none}}46%{{opacity:.2}}48%,60%{{opacity:1;transform:none}}65%,100%{{opacity:0;transform:none}}}}
.lock{{opacity:0;transform-origin:{FX:g}px {FY:g}px;animation:lock {CYCLE}s ease-out infinite}}
@keyframes halo{{to{{transform:rotate(360deg)}}}}
.halo{{transform-origin:{FX:g}px {FY:g}px;animation:halo 26s linear infinite}}.rev{{animation-direction:reverse}}
@keyframes lbl1{{0%,41.9%{{opacity:1}}42%,95%{{opacity:0}}95.1%,100%{{opacity:1}}}}.lbl1{{animation:lbl1 {CYCLE}s steps(1) infinite}}
@keyframes lbl2{{0%,41.9%{{opacity:0}}42%,95%{{opacity:1}}95.1%,100%{{opacity:0}}}}.lbl2{{opacity:0;animation:lbl2 {CYCLE}s steps(1) infinite}}
"""


def render(t, profile, stats, avatar):
    rows = [tuple(r) for r in profile["info"]]
    if stats:
        rows.append(("COMMITS", f"{stats['total']:,} contributions in the last year"))
        rows.append(("STREAK", f"{stats['current']} days current  ·  {stats['longest']} days best"))
    rows.append(("UPTIME", f"Shipping on GitHub since {profile['since']}"))

    lx = luxe(t, W, H, dust=20, seed=9, trail=True, sheen=10)
    out = [
        svg_open(W, H, f"{profile['name']} identity card with animated hologram portrait"),
        "<defs>",
        foil_gradient(t, "foil", dur="5s"),
        lx.defs,
        f'<pattern id="crt" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".12"/></pattern>',
        f'<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t.c1}"/>'
        f'<stop offset=".06" stop-color="{t.c1}" stop-opacity=".45"/><stop offset="1" stop-color="{t.c1}" stop-opacity="0"/></linearGradient>',
        f'<radialGradient id="glow" cx=".5" cy=".38" r=".75"><stop offset="0" stop-color="{t.c1}" stop-opacity=".34"/>'
        f'<stop offset=".6" stop-color="{t.heat[2]}" stop-opacity=".2"/><stop offset="1" stop-color="{t.bg}" stop-opacity=".4"/></radialGradient>',
        f'<linearGradient id="dots" gradientUnits="userSpaceOnUse" x1="{PX}" y1="{PY}" x2="{PX + PW}" y2="{PY + PH}">'
        f'<stop offset="0" stop-color="{t.c1}"/><stop offset=".55" stop-color="{t.c2}"/><stop offset="1" stop-color="{t.c3}"/></linearGradient>',
        f'<linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t.bg}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{t.bg}" stop-opacity=".92"/></linearGradient>',
        f'<linearGradient id="shadeTop" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t.bg}" stop-opacity=".75"/>'
        f'<stop offset="1" stop-color="{t.bg}" stop-opacity="0"/></linearGradient>',
        "</defs>",
        "<style>",
        lx.css,
        f".k{{font:700 15px {MONO};fill:{t.c1}}}",
        f".v{{font:500 15px {MONO};fill:{t.text}}}",
        f".h{{font:700 29px {SERIF};letter-spacing:.5px;fill:{t.text}}}",
        f".hud{{font:700 11px {MONO};fill:{t.text};letter-spacing:1.5px}}",
        f".tag{{font:700 12px {MONO};fill:{t.text};letter-spacing:1.5px}}",
        f".mono{{font:700 92px {SERIF}}}",
        PHASE_CSS,
        "@keyframes trail{to{stroke-dashoffset:-1000}}.trail{animation:trail 6s linear infinite}",
        "@keyframes spin{to{transform:rotate(360deg)}}",
        f".spin{{transform-origin:{PX + PW / 2}px {PY + PH / 2 - 20}px;animation:spin 8s linear infinite}}",
        "@keyframes pulse{0%,100%{opacity:1}50%{opacity:.2}}.pulse{animation:pulse 1.6s ease-in-out infinite}",
        "@keyframes in{from{opacity:0;transform:translateX(-10px)}to{opacity:1;transform:none}}.row{animation:in .5s ease-out both}",
        "@keyframes blink{50%{opacity:0}}.cur{animation:blink 1s steps(1) infinite}",
        "</style>",
        lx.back,
        f'<g clip-path="url(#lx-card)">{guilloche(t, W - 60, H - 40, 330, n=26, squash=.42, dur=130, opacity=.24)}</g>',
        window_chrome(t, W, f"{profile['handle']}@github: ~ — neofetch"),
        *photo_panel(t, avatar, profile["handle"]),
        f'<text class="h" x="{ROW_X}" y="104">{esc(profile["name"])}</text>',
        glint(ROW_X + 246, 80, 13, 2),
        f'<rect x="{ROW_X}" y="118" width="300" height="3" rx="1.5" fill="url(#foil)"/>',
    ]
    for i, (key, value) in enumerate(rows):
        y = ROW_Y0 + i * ROW_STEP + 8
        out.append(
            f'<g class="row" style="animation-delay:{0.2 + i * 0.1:.2f}s">'
            f'<text class="k" x="{ROW_X}" y="{y}">{esc(key)}</text>'
            f'<text class="v" x="{VAL_X}" y="{y}">{esc(value)}</text></g>'
        )
    y = ROW_Y0 + len(rows) * ROW_STEP + 4
    swatches = t.heat[1:] + [t.c2, t.c3]
    for i, color in enumerate(swatches):
        out.append(f'<rect x="{ROW_X + i * 36}" y="{y}" width="30" height="16" rx="4" fill="{color}"/>')
    out.append(f'<rect class="cur" x="{ROW_X + len(swatches) * 36 + 6}" y="{y - 2}" width="10" height="20" fill="{t.c1}"/>')
    out += [lx.front, "</svg>"]
    return out


def main():
    profile = load_profile()
    stats = compute_stats(load_json("contributions.json"))
    avatar = load_avatar()
    for t in THEMES:
        write_svg(t, "info-card.svg", render(t, profile, stats, avatar))


if __name__ == "__main__":
    main()

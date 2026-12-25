"""Shared design tokens and helpers for every generated profile SVG.

Theme: "Obsidian & Gold" - true black, champagne gold foil and fine-watchmaking
details (guilloche engraving, silk strands, gold dust, light glints). There is one
theme on purpose: the profile is black for every visitor, in light mode too.
"""
import json
import math
import random
from html import escape
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
ASSETS = ROOT / "assets"
AVATAR = DATA / "avatar.jpg"

THEME = SimpleNamespace(
    name="dark",  # output folder under assets/
    bg="#000000", panel="#0C0B08", line="#2E281B",
    text="#F6F1E4", muted="#9A917D",
    c1="#E6C477", c2="#D8CFBA", c3="#D9986A", ok="#6CC79A",   # gold, platinum, rose gold, emerald
    foil=["#E6C477", "#A98545", "#FFF4D2", "#C79F55", "#E6C477"],
    heat=["#15130E", "#4B3B1B", "#8C6C2E", "#D6AB50", "#FFEBB5"],
    glow=0.22,
)
THEMES = [THEME]

# SVGs rendered through <img> cannot load web fonts, so use system stacks.
SERIF = "Didot, 'Bodoni 72', 'Bodoni MT', 'Playfair Display', Georgia, 'Times New Roman', serif"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "'SF Mono', 'JetBrains Mono', 'Cascadia Code', Consolas, 'Liberation Mono', Menlo, monospace"

# GitHub linguist colours for the language dot on project cards
LANG_COLORS = {
    "Python": "#3572A5", "JavaScript": "#F1E05A", "TypeScript": "#3178C6", "Shell": "#89E051",
    "HCL": "#844FBA", "Java": "#B07219", "HTML": "#E34C26", "CSS": "#663399",
}


def esc(text) -> str:
    return escape(str(text), quote=True)


def load_json(name: str, default=None):
    path = DATA / name
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def load_profile() -> dict:
    return load_json("profile.json")


def write_svg(t, relative: str, parts) -> Path:
    out = ASSETS / t.name / relative
    out.parent.mkdir(parents=True, exist_ok=True)
    body = parts if isinstance(parts, str) else "\n".join(parts)
    out.write_text(body + "\n", encoding="utf-8")
    print(f"Wrote {out.relative_to(ROOT).as_posix()}")
    return out


def foil_gradient(t, gid: str, shimmer: bool = True, dur: str = "6s") -> str:
    """Horizontal gold-foil gradient, optionally sliding sideways so the metal shimmers."""
    anim = (f'<animateTransform attributeName="gradientTransform" type="translate" values="0 0;1 0" '
            f'dur="{dur}" repeatCount="indefinite"/>') if shimmer else ""
    stops = "".join(f'<stop offset="{i / (len(t.foil) - 1):g}" stop-color="{c}"/>' for i, c in enumerate(t.foil))
    return f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0" spreadMethod="repeat">{stops}{anim}</linearGradient>'


def svg_open(width: int, height: int, label: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(label)}">'
        f"<title>{esc(label)}</title>"
    )


def window_chrome(t, width: int, title: str, radius: int = 16) -> str:
    """Terminal title bar with gold window buttons."""
    r = radius
    return (
        f'<path d="M1 44 V{r + 1} a{r} {r} 0 0 1 {r} -{r} H{width - r - 1} a{r} {r} 0 0 1 {r} {r} V44 Z" fill="{t.panel}"/>'
        f'<line x1="1" y1="44" x2="{width - 1}" y2="44" stroke="{t.line}"/>'
        + "".join(f'<circle cx="{26 + i * 22}" cy="23" r="6" fill="{c}"/>' for i, c in enumerate(t.heat[:1:-1])) +
        f'<text x="{width / 2}" y="28" text-anchor="middle" style="font:500 13px {MONO};fill:{t.muted}">{esc(title)}</text>'
    )


# --- luxury effects -------------------------------------------------------

def guilloche(t, cx, cy, r, n=18, squash=0.5, dur=90, opacity=0.2, reverse=False) -> str:
    """Rotating engraved rosette, like the dial of a fine watch. Needs luxe().css."""
    petals = "".join(f'<ellipse cx="{cx:g}" cy="{cy:g}" rx="{r:g}" ry="{r * squash:g}" '
                     f'transform="rotate({i * 180 / n:g} {cx:g} {cy:g})"/>' for i in range(n))
    return (f'<g class="lx-turn" style="transform-origin:{cx:g}px {cy:g}px;animation-duration:{dur}s'
            f'{";animation-direction:reverse" if reverse else ""}" fill="none" stroke="{t.c1}" stroke-width=".7" '
            f'opacity="{opacity}">{petals}</g>')


def silk(t, w, y, amp, strands=14, spread=7, dur=16, opacity=0.5, waves=1.5) -> str:
    """A ribbon of fine gold strands that flows sideways forever."""
    segs, frames = 6, 8
    dx = w / segs
    out = []
    for i in range(strands):
        def shape(phase):
            ys = [y + (i - strands / 2) * spread * (0.35 + 0.65 * abs(math.sin(k * 0.9 + phase + 1)))
                  + amp * math.sin(k / segs * waves * 2 * math.pi + i * 0.07 + phase) for k in range(segs + 1)]
            d = f"M0 {ys[0]:.0f}"
            for k in range(segs):
                d += f"C{(k + .5) * dx:.0f} {ys[k]:.0f} {(k + .5) * dx:.0f} {ys[k + 1]:.0f} {(k + 1) * dx:.0f} {ys[k + 1]:.0f}"
            return d
        values = ";".join(shape(2 * math.pi * f / frames) for f in range(frames + 1))
        fade = 0.25 + 0.75 * math.sin(math.pi * (i + 1) / (strands + 1))
        out.append(f'<path d="{shape(0)}" opacity="{fade:.2f}"><animate attributeName="d" values="{values}" '
                   f'dur="{dur}s" repeatCount="indefinite"/></path>')
    return f'<g fill="none" stroke="url(#foil)" stroke-width=".9" opacity="{opacity}">{"".join(out)}</g>'


def glint(x, y, size, delay, dur=5) -> str:
    """Four-point star of light that flashes now and then. Needs luxe().css."""
    s, q = size, size * 0.09
    return (f'<path class="lx-glint" d="M{x} {y - s}L{x + q:g} {y - q:g}L{x + s} {y}L{x + q:g} {y + q:g}L{x} {y + s}'
            f'L{x - q:g} {y + q:g}L{x - s} {y}L{x - q:g} {y - q:g}Z" fill="#FFF8E1" '
            f'style="animation-delay:{delay}s;animation-duration:{dur}s"/>')


def ornament(t, cx, y, half) -> str:
    """Hairlines growing out of a small diamond."""
    return (f'<g class="lx-grow" style="transform-origin:{cx:g}px {y}px"><path d="M{cx - half:g} {y}H{cx - 16:g}M{cx + 16:g} {y}'
            f'H{cx + half:g}" stroke="{t.c1}" stroke-opacity=".6"/>'
            f'<circle cx="{cx - half:g}" cy="{y}" r="2" fill="{t.c1}"/><circle cx="{cx + half:g}" cy="{y}" r="2" fill="{t.c1}"/></g>'
            f'<path class="lx-beat" d="M{cx:g} {y - 7}l7 7l-7 7l-7 -7Z" fill="url(#foil)"/>')


def luxe(t, w, h, r=16, dust=10, seed=1, trail=False, sheen=9):
    """Common card finish. Put .defs in <defs>, .css in <style>, .back first and .front last."""
    rng = random.Random(seed)
    motes = "".join(
        f'<circle class="lx-dust" cx="{rng.uniform(20, w - 20):.0f}" cy="{rng.uniform(h * .35, h):.0f}" r="{rng.uniform(.7, 2):.1f}" '
        f'style="animation-duration:{rng.uniform(6, 13):.1f}s;animation-delay:-{rng.uniform(0, 13):.1f}s"/>' for _ in range(dust))
    defs = (
        f'<radialGradient id="lx-bg" cx=".5" cy="0" r="1"><stop offset="0" stop-color="#17130B"/>'
        f'<stop offset=".6" stop-color="#060504"/><stop offset="1" stop-color="{t.bg}"/></radialGradient>'
        f'<linearGradient id="lx-sheen"><stop offset="0" stop-color="#FFF4D2" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="#FFF4D2" stop-opacity=".13"/><stop offset="1" stop-color="#FFF4D2" stop-opacity="0"/></linearGradient>'
        f'<clipPath id="lx-card"><rect width="{w}" height="{h}" rx="{r}"/></clipPath>'
    )
    css = (
        f"@keyframes lx-dust{{0%{{opacity:0;transform:none}}25%{{opacity:.8}}100%{{opacity:0;transform:translate(18px,-{h * .45:.0f}px)}}}}"
        ".lx-dust{animation:lx-dust 9s linear infinite}"
        f"@keyframes lx-sheen{{0%,45%{{transform:translateX(0)}}100%{{transform:translateX({w + 700}px)}}}}"
        f".lx-sheen{{animation:lx-sheen {sheen}s cubic-bezier(.45,0,.55,1) infinite}}"
        "@keyframes lx-turn{to{transform:rotate(360deg)}}.lx-turn{animation:lx-turn 90s linear infinite}"
        "@keyframes lx-glint{0%,70%,100%{opacity:0;transform:scale(0) rotate(0)}85%{opacity:1;transform:scale(1) rotate(45deg)}}"
        ".lx-glint{opacity:0;transform-box:fill-box;transform-origin:center;animation:lx-glint 5s ease-in-out infinite}"
        "@keyframes lx-grow{from{opacity:0;transform:scaleX(0)}to{opacity:1;transform:none}}"
        ".lx-grow{animation:lx-grow 1.6s cubic-bezier(.2,.8,.2,1) .2s both}"
        "@keyframes lx-beat{0%,100%{transform:none}50%{transform:scale(1.35) rotate(90deg)}}"
        ".lx-beat{transform-box:fill-box;transform-origin:center;animation:lx-beat 4s ease-in-out infinite}"
        "@keyframes lx-trail{to{stroke-dashoffset:-1000}}.lx-trail{animation:lx-trail 7s linear infinite}"
        "@media(prefers-reduced-motion:reduce){.lx-dust,.lx-sheen,.lx-turn,.lx-glint,.lx-beat,.lx-trail{animation:none}}"
    )
    back = (f'<rect width="{w}" height="{h}" rx="{r}" fill="{t.bg}"/><rect width="{w}" height="{h}" rx="{r}" fill="url(#lx-bg)"/>'
            f'<g clip-path="url(#lx-card)" fill="{t.c1}">{motes}</g>')
    front = (f'<g clip-path="url(#lx-card)"><g class="lx-sheen"><rect x="-300" width="240" height="{h}" '
             f'transform="skewX(-20)" fill="url(#lx-sheen)"/></g></g>'
             f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="{r}" fill="none" stroke="{t.c1}" stroke-opacity=".3" stroke-width="1.5"/>')
    if trail:
        front += "".join(
            f'<rect class="lx-trail" x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="{r}" fill="none" stroke="url(#foil)" '
            f'stroke-width="2.5" pathLength="1000" stroke-dasharray="110 890" stroke-linecap="round" style="animation-delay:{d}s"/>'
            for d in (0, -3.5))
    return SimpleNamespace(defs=defs, css=css, back=back, front=front)

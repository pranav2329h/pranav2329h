"""Shared design tokens and helpers for every generated profile SVG.

Theme: "Root Access" - true black, terminal green, red/cyan glitches and hacking-HUD
effects (code rain, decrypting text, radar, circuit traces, CRT scanlines). There is
one theme on purpose: the profile is black for every visitor, in light mode too.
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
    bg="#000000", panel="#04110A", line="#14402A",
    text="#DBFFE8", muted="#74A98A",
    c1="#00FF6A", c2="#22E6FF", c3="#FF3B6B", ok="#00FF6A",   # green, cyan, alert red
    accent=["#00FF6A", "#00C853", "#C8FFDD", "#22E6FF", "#00FF6A"],
    heat=["#08160E", "#07502A", "#0B8E45", "#00DB5E", "#B4FFD0"],
    glow=0.22,
)
THEMES = [THEME]

# SVGs rendered through <img> cannot load web fonts, so use system stacks.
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


def accent_gradient(t, gid: str, shimmer: bool = True, dur: str = "6s") -> str:
    """Horizontal green/cyan gradient, optionally sliding sideways like a data stream."""
    anim = (f'<animateTransform attributeName="gradientTransform" type="translate" values="0 0;1 0" '
            f'dur="{dur}" repeatCount="indefinite"/>') if shimmer else ""
    stops = "".join(f'<stop offset="{i / (len(t.accent) - 1):g}" stop-color="{c}"/>' for i, c in enumerate(t.accent))
    return f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0" spreadMethod="repeat">{stops}{anim}</linearGradient>'


def svg_open(width: int, height: int, label: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(label)}">'
        f"<title>{esc(label)}</title>"
    )


def window_chrome(t, width: int, title: str) -> str:
    """Terminal title bar, drawn inside a hud() card."""
    return (
        f'<path d="M1 44V17L17 1H{width - 17}L{width - 1} 17V44Z" fill="{t.panel}"/>'
        f'<line x1="1" y1="44" x2="{width - 1}" y2="44" stroke="{t.line}"/>'
        + "".join(f'<rect x="{24 + i * 20}" y="17" width="11" height="11" fill="{c}"/>' for i, c in enumerate((t.c3, "#FFC400", t.c1))) +
        f'<text x="{width / 2}" y="28" text-anchor="middle" style="font:600 13px {MONO};fill:{t.muted}">{esc(title)}</text>'
    )


# --- hacker effects (all need hud().css) ----------------------------------

RAIN = "ｱｲｳｴｵｶｷｸｹｺｻｼｽｾﾀﾁﾂﾃﾅﾆﾇﾈﾊﾋﾎﾏﾐﾑﾒﾓﾔﾕﾗﾘﾜ0123456789ABCDEF<>/{}[]=+*#$%"
SCRAMBLE = "01#$%&@/<>[]{}=+*?XZKW7349"
DECODE_FRAMES, DECODE_LOOP = 9, 10  # scrambled frames (0.09s each), seconds per loop


def code_rain(w, h, cols, seed=1, x0=0, opacity=0.3) -> str:
    """Falling columns of glyphs with a bright head and a fading tail."""
    rng = random.Random(seed)
    out = []
    for i in range(cols):
        n = rng.randint(9, 18)
        size = rng.choice((12, 14, 16))
        x = x0 + (i + rng.uniform(.2, .8)) * w / cols
        chars = "".join(rng.choice(RAIN) for _ in range(n))
        xs = " ".join([f"{x:.0f}"] * n)
        ys = " ".join(str(k * (size + 2) - n * (size + 2)) for k in range(n))
        dur = rng.uniform(3.5, 9)
        out.append(f'<text class="hx-rain" x="{xs}" y="{ys}" font-size="{size}" style="animation-duration:{dur:.1f}s;'
                   f'animation-delay:-{rng.uniform(0, dur):.1f}s">{esc(chars)}</text>')
    return f'<g opacity="{opacity}" fill="url(#hx-tail)">{"".join(out)}</g>'


def decode(text, x, y, cls, fill, anchor="middle", delay=0.0, extra="") -> str:
    """Text that starts as noise and decrypts from left to right, again and again."""
    rng = random.Random(text)
    attrs = f'x="{x:g}" y="{y:g}" text-anchor="{anchor}" fill="{fill}" {extra}'
    out = []
    for f in range(DECODE_FRAMES):
        solved = len(text) * f // DECODE_FRAMES
        noisy = text[:solved] + "".join(c if c == " " else rng.choice(SCRAMBLE) for c in text[solved:])
        out.append(f'<text class="{cls} hx-dk" {attrs} style="animation-delay:{delay + f * .09:.2f}s">{esc(noisy)}</text>')
    out.append(f'<text class="{cls} hx-dkf" {attrs} style="animation-delay:{delay:.2f}s">{esc(text)}</text>')
    return "".join(out)


def glitch(t, text, x, y, cls, fill, anchor="middle", delay=0.0, extra="") -> str:
    """decode() plus red and cyan ghost slices that tear sideways in bursts."""
    attrs = f'x="{x:g}" y="{y:g}" text-anchor="{anchor}" {extra}'
    ghosts = "".join(f'<text class="{cls} hx-g{i}" {attrs} fill="{c}" style="animation-delay:{delay + d:.2f}s">{esc(text)}</text>'
                     for i, c, d in ((1, t.c3, 0), (2, t.c2, .05), (3, t.text, .1)))
    return f'<g class="hx-shake" style="animation-delay:{delay:.2f}s">{decode(text, x, y, cls, fill, anchor, delay, extra)}</g>{ghosts}'


def loader(t, cx, y, width, n=26, height=7) -> str:
    """Segmented progress bar that fills up, flashes and restarts."""
    step = width / n
    return "".join(f'<rect class="hx-seg" x="{cx - width / 2 + i * step:.1f}" y="{y}" width="{step - 3:.1f}" height="{height}" '
                   f'fill="{t.c1}" style="animation-delay:{i * .07:.2f}s"/>' for i in range(n))


def radar(t, cx, cy, r, dur=4, blips=5, seed=1, squash=1.0) -> str:
    """Radar scope; blips light up exactly when the sweep passes over them."""
    rng = random.Random(seed)
    rings = "".join(f'<circle r="{r * k:.0f}"/>' for k in (1, .75, .5, .25))
    wedge = "".join(
        f'<path d="M0 0L{r * math.cos(a):.1f} {r * math.sin(a):.1f}A{r} {r} 0 0 1 {r * math.cos(b):.1f} {r * math.sin(b):.1f}Z" '
        f'opacity="{.05 + .06 * k:.2f}"/>' for k in range(7)
        for a, b in [(math.radians(-70 + k * 10), math.radians(-60 + k * 10))])
    dots = ""
    for _ in range(blips):
        deg, dist = rng.uniform(0, 360), rng.uniform(.3, .9) * r
        a = math.radians(deg)
        dots += (f'<circle class="hx-blip" cx="{dist * math.cos(a):.1f}" cy="{dist * math.sin(a):.1f}" r="{min(5, max(2.5, r * .035)):.1f}" '
                 f'fill="{rng.choice((t.c1, t.c1, t.c3))}" style="animation-duration:{dur}s;animation-delay:{deg / 360 * dur:.2f}s"/>')
    return (f'<g transform="translate({cx:g} {cy:g}) scale(1 {squash:g})"><g fill="none" stroke="{t.c1}" stroke-opacity=".35">{rings}'
            f'<path d="M{-r} 0H{r}M0 {-r}V{r}"/></g><g class="hx-turn" fill="{t.c1}" style="animation-duration:{dur}s">{wedge}'
            f'<path d="M0 0H{r}" stroke="{t.c1}" stroke-width="2"/></g>{dots}</g>')


def circuit(t, x, y, w, h, n=8, seed=1, opacity=0.6) -> str:
    """Circuit-board traces with data pulses racing along them."""
    rng = random.Random(seed)
    out = []
    for i in range(n):
        px, py = x, y + (i + .5) * h / n
        d = f"M{px:.0f} {py:.0f}"
        while px < x + w * rng.uniform(.6, .95):
            px += rng.uniform(.1, .25) * w
            d += f"H{px:.0f}"
            jog = rng.choice((-1, 1)) * rng.uniform(.4, 1.4) * h / n
            if y < py + jog < y + h:
                px, py = px + abs(jog), py + jog
                d += f"L{px:.0f} {py:.0f}"
        out.append(f'<path d="{d}" stroke="{t.line}" stroke-width="1.4"/><circle cx="{px:.0f}" cy="{py:.0f}" r="3.5" stroke="{t.heat[2]}"/>'
                   f'<path class="hx-pulse" d="{d}" pathLength="100" stroke="{rng.choice((t.c1, t.c1, t.c2))}" stroke-width="2.2" '
                   f'style="animation-duration:{rng.uniform(2, 4.5):.1f}s;animation-delay:-{rng.uniform(0, 4):.1f}s"/>')
    return f'<g fill="none" opacity="{opacity}">{"".join(out)}</g>'


def signal(t, w, y, amp, period=300, dur=4, color=None, opacity=0.8, seed=1) -> str:
    """Oscilloscope trace: spiky noise scrolling sideways forever."""
    rng = random.Random(seed)
    n = 24
    beat = [rng.uniform(-.14, .14) for _ in range(n)]
    beat[8:13] = [-.25, 1, -.8, .35, -.1]
    points = [f"{c * period + k * period / n:.0f} {y - amp * beat[k]:.1f}" for c in range(int(w // period) + 3) for k in range(n)]
    return (f'<path class="hx-sig" d="M{"L".join(points)}" fill="none" stroke="{color or t.c1}" stroke-width="1.8" stroke-linejoin="round" '
            f'opacity="{opacity}" style="--p:-{period}px;animation-duration:{dur}s"/>')


def hud(t, w, h, cut=16, rain=10, seed=1, trail=False, scan=6, rain_opacity=0.24):
    """Common card finish. Put .defs in <defs>, .css in <style>, .back first and .front last."""
    def outline(i):  # chamfered card, inset by i px
        return f"M{cut + i * .4:g} {i}H{w - cut - i * .4:g}L{w - i} {cut + i * .4:g}V{h - cut - i * .4:g}L{w - cut - i * .4:g} {h - i}H{cut + i * .4:g}L{i} {h - cut - i * .4:g}V{cut + i * .4:g}Z"
    burst = DECODE_FRAMES * .09 / DECODE_LOOP * 100
    defs = (
        f'<radialGradient id="hx-bg" cx=".5" cy="1" r="1"><stop offset="0" stop-color="#04200F"/>'
        f'<stop offset=".55" stop-color="#010703"/><stop offset="1" stop-color="{t.bg}"/></radialGradient>'
        f'<linearGradient id="hx-tail" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t.c1}" stop-opacity="0"/>'
        f'<stop offset=".85" stop-color="{t.c1}"/><stop offset="1" stop-color="#EFFFF5"/></linearGradient>'
        f'<linearGradient id="hx-beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t.c1}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{t.c1}" stop-opacity=".16"/></linearGradient>'
        f'<pattern id="hx-crt" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.4" fill="#000" opacity=".17"/></pattern>'
        f'<pattern id="hx-grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{t.line}" '
        f'stroke-opacity=".35"/></pattern><clipPath id="hx-card"><path d="{outline(0)}"/></clipPath>'
    )
    css = (
        f".hx-rain{{font-family:{MONO};font-weight:700;animation:hx-rain 6s linear infinite}}"
        f"@keyframes hx-rain{{to{{transform:translateY({h + 340}px)}}}}"
        f"@keyframes hx-scan{{0%{{transform:none}}70%,100%{{transform:translateY({h + 90}px)}}}}.hx-scan{{animation:hx-scan {scan}s linear infinite}}"
        "@keyframes hx-turn{to{transform:rotate(360deg)}}.hx-turn{animation:hx-turn 4s linear infinite}"
        "@keyframes hx-blip{0%{opacity:1}70%,100%{opacity:0}}.hx-blip{opacity:0;animation:hx-blip 4s ease-out infinite}"
        f"@keyframes hx-dk{{0%{{opacity:1}}{9 / DECODE_LOOP:g}%,100%{{opacity:0}}}}.hx-dk{{opacity:0;animation:hx-dk {DECODE_LOOP}s steps(1) infinite}}"
        f"@keyframes hx-dkf{{0%{{opacity:0}}{burst:.1f}%,100%{{opacity:1}}}}.hx-dkf{{animation:hx-dkf {DECODE_LOOP}s steps(1) infinite}}"
        "@keyframes hx-g1{0%,100%{opacity:0;clip-path:inset(0 0 100% 0)}40%{opacity:.9;clip-path:inset(12% -5% 62% -5%);transform:translateX(-14px)}"
        "41%{clip-path:inset(58% -5% 18% -5%);transform:translateX(11px)}42%{clip-path:inset(30% -5% 52% -5%);transform:translateX(-7px)}43%{opacity:0}"
        "75%{opacity:.9;clip-path:inset(66% -5% 6% -5%);transform:translateX(16px)}76%{clip-path:inset(20% -5% 60% -5%);transform:translateX(-10px)}77%{opacity:0}}"
        ".hx-g1,.hx-g2,.hx-g3{opacity:0;animation:hx-g1 5s steps(1) infinite}.hx-g2{animation-direction:reverse}.hx-g3{animation-duration:7s}"
        "@keyframes hx-shake{0%,39.9%,43%,74.9%,77%,100%{transform:none}40%{transform:translate(4px,-2px)}41%{transform:translate(-5px,1px) skewX(-6deg)}"
        "42%{transform:translate(3px,2px)}75%{transform:translate(-4px,1px) skewX(8deg)}76%{transform:translate(4px,-1px)}}"
        ".hx-shake{animation:hx-shake 5s steps(1) infinite}"
        "@keyframes hx-seg{0%{opacity:.14}4%{opacity:1}70%{opacity:1}74%{opacity:.3}78%{opacity:1}86%,100%{opacity:.14}}.hx-seg{animation:hx-seg 5s linear infinite both}"
        "@keyframes hx-pulse{from{stroke-dashoffset:12}to{stroke-dashoffset:-100}}.hx-pulse{stroke-dasharray:12 200;stroke-linecap:round;animation:hx-pulse 3s linear infinite}"
        "@keyframes hx-sig{to{transform:translateX(var(--p))}}.hx-sig{animation:hx-sig 4s linear infinite}"
        "@keyframes hx-trail{to{stroke-dashoffset:-1000}}.hx-trail{animation:hx-trail 5s linear infinite}"
        "@keyframes hx-blink{50%{opacity:0}}.hx-blink{animation:hx-blink 1s steps(1) infinite}"
        "@media(prefers-reduced-motion:reduce){.hx-rain,.hx-scan,.hx-turn,.hx-dk,.hx-dkf,.hx-g1,.hx-g2,.hx-g3,.hx-shake,.hx-seg,.hx-pulse,.hx-sig,"
        ".hx-trail,.hx-blink{animation:none}}"
    )
    back = (f'<path d="{outline(0)}" fill="{t.bg}"/><path d="{outline(0)}" fill="url(#hx-bg)"/><path d="{outline(0)}" fill="url(#hx-grid)"/>'
            f'<g clip-path="url(#hx-card)">{code_rain(w, h, rain, seed, opacity=rain_opacity) if rain else ""}</g>')
    s = 30
    ticks = f"M1 {cut + s}V{cut + .5}L{cut + .5} 1H{cut + s}M{w - cut - s} {h - 1}H{w - cut - .5}L{w - 1} {h - cut - .5}V{h - cut - s}"
    front = (f'<g clip-path="url(#hx-card)" pointer-events="none"><path d="{outline(0)}" fill="url(#hx-crt)"/>'
             f'<g class="hx-scan"><rect y="-80" width="{w}" height="78" fill="url(#hx-beam)"/><rect y="-3" width="{w}" height="1.5" fill="{t.c1}" opacity=".45"/></g></g>'
             f'<path d="{outline(1)}" fill="none" stroke="{t.c1}" stroke-opacity=".32" stroke-width="1.4"/>'
             f'<path d="{ticks}" fill="none" stroke="{t.c1}" stroke-width="3"/>')
    if trail:
        front += "".join(
            f'<path class="hx-trail" d="{outline(1.5)}" fill="none" stroke="{c}" stroke-width="2.6" pathLength="1000" '
            f'stroke-dasharray="{n} {1000 - n}" style="animation-delay:{d}s"/>' for c, n, d in ((t.c1, 110, 0), (t.c2, 50, -2.5)))
    return SimpleNamespace(defs=defs, css=css, back=back, front=front)

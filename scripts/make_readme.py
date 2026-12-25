#!/usr/bin/env python3
"""Generate README.md from data/profile.json.

Every image uses the single black-and-gold theme from theme.py.
"""
from urllib.parse import quote, urlencode

from theme import ROOT, THEME as t, load_profile


def hexs(color: str) -> str:
    return color.lstrip("#")


def image(src, alt, width="100%"):
    return f'<img src="{src}"{f" width={chr(34)}{width}{chr(34)}" if width else ""} alt="{alt}" />'


def asset(name, alt, width="100%"):
    return image(f"./assets/{t.name}/{name}", alt, width)


def badge(label, message, logo, url):
    q = urlencode({"style": "for-the-badge", "logo": logo, "logoColor": hexs(t.c1), "labelColor": hexs(t.bg)})
    src = f"https://img.shields.io/badge/{quote(label)}-{quote(message)}-{hexs(t.c1)}?{q}"
    return f'<a href="{url}"><img src="{src}" alt="{label}" /></a>'


def main():
    p = load_profile()
    user, links = p["handle"], p["links"]
    portfolio, linkedin, email = links["portfolio"], links["linkedin"], links["email"]

    typing = ("https://readme-typing-svg.demolab.com?" + urlencode({
        "font": "JetBrains Mono", "weight": 600, "size": 20, "duration": 2600, "pause": 900,
        "color": hexs(t.c1), "background": hexs(t.bg), "center": "true", "vCenter": "true", "width": 720,
        "lines": ";".join(p["typing"])}))
    stats = ("https://github-readme-stats.vercel.app/api?" + urlencode({
        "username": user, "show_icons": "true", "hide_rank": "true", "include_all_commits": "true",
        "bg_color": hexs(t.bg), "title_color": hexs(t.c1), "icon_color": hexs(t.c2),
        "text_color": hexs(t.text), "border_color": hexs(t.line), "border_radius": 14}))
    langs = ("https://github-readme-stats.vercel.app/api/top-langs/?" + urlencode({
        "username": user, "layout": "compact", "langs_count": 8, "bg_color": hexs(t.bg),
        "title_color": hexs(t.c1), "text_color": hexs(t.text), "border_color": hexs(t.line), "border_radius": 14}))
    snake = f"https://raw.githubusercontent.com/{user}/{user}/output/snake-{t.name}.svg"

    cards = []
    for proj in p["projects"]:
        img = asset(f"projects/{proj['slug']}.svg", f"{proj['title']} — {proj['tagline']}", "49%")
        cards.append(f'<a href="https://github.com/{user}/{proj["repo"]}">{img}</a>' if proj.get("repo") else img)

    contact = " ".join([
        badge("Portfolio", "Visit", "vercel", portfolio),
        badge("LinkedIn", "Connect", "linkedin", linkedin),
        badge("Email", "Say hello", "gmail", f"mailto:{email}"),
    ])
    feed = (asset("feed.svg", "Live feed of my latest commits, scrolling") if (ROOT / "assets/dark/feed.svg").exists() else "")
    views = (f'<img src="https://komarev.com/ghpvc/?username={user}&label=Profile+Views&color={hexs(t.c1)}'
             f'&style=for-the-badge" alt="Profile views" />')

    readme = f"""<!--
  ⚙️ GENERATED FILE — do not edit by hand.
  Edit data/profile.json, then run:  python scripts/build.py
  GitHub Actions refreshes stats and re-renders everything daily.
-->

<div align="center">

{asset("header.svg", f"{p['name']} — {p['headline']}")}

<a href="{portfolio}">{image(typing, "Typing animation", None)}</a>

<p>
{contact}
{views}
</p>

{asset("marquee.svg", "Scrolling ticker of skills and values")}

{asset("titles/about.svg", "01 · The Engineer")}

{asset("info-card.svg", "Identity card: a golden hologram of me resolves into my photo, next to quick facts")}

<p><em>I build intelligent systems end to end, from training explainable ML models<br />
to shipping them behind clean React interfaces on containerised AWS infrastructure.</em></p>

{asset("pillars.svg", "Expertise: AI and machine learning, full stack, cloud and DevOps")}

{asset("titles/terminal.svg", "02 · Live Terminal")}

{asset("terminal.svg", "Animated terminal session introducing Pranav")}

{asset("titles/arsenal.svg", "03 · Tech Arsenal")}

{asset("orbit.svg", "Animated orbit of the tech stack")}

{asset("skills.svg", "Skills by category: " + "; ".join(f"{label}: {chr(44).join(items)}" for label, items in p["skills"]))}

{asset("titles/work.svg", "04 · Featured Work")}

{chr(10).join(cards)}

{asset("titles/journey.svg", "05 · The Journey")}

{asset("timeline.svg", "Animated timeline from joining GitHub to today")}

{asset("titles/activity.svg", "06 · Contribution Matrix")}

{asset("contrib-heatmap.svg", "Contribution matrix with rolling counters, yearly totals and streaks")}

{feed}

{image(snake, "Snake eating my contribution graph")}

{asset("titles/insights.svg", "07 · GitHub Analytics")}

{image(stats, "GitHub stats", "49%")}
{image(langs, "Top languages", "49%")}

<a href="https://github.com/{user}/TensorTonic-Solutions"><img src="https://www.tensortonic.com/api/badge/{user}.svg" width="60%" alt="TensorTonic verified ML solutions" /></a>

{asset("titles/connect.svg", "08 · Let’s Build Together")}

<p>Open to <b>AI/ML</b>, <b>full-stack</b> and <b>DevOps</b> roles, internships and collaborations.<br />
The fastest way to reach me is <a href="mailto:{email}">{email}</a>.</p>

<p>{contact}</p>

{asset("footer.svg", "Thanks for visiting")}

</div>
"""
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    print("Wrote README.md")


if __name__ == "__main__":
    main()

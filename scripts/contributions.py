#!/usr/bin/env python3
"""Draw the contribution calendar as an animated SVG (standard library only).

Usage: contributions.py OUT_DIR   (needs GITHUB_TOKEN and GITHUB_REPOSITORY_OWNER)
       contributions.py OUT_DIR --sample   (made-up data, for previewing)
"""
import json
import os
import random
import sys
import urllib.request
from pathlib import Path

THEMES = {
    "dark": dict(bg="#1d1c20", line="#3b3a41", soft="#b3b4ba", accent="#7fd6c2", levels=["#2f2e34", "#3c5854", "#528077", "#68ab9d", "#7fd6c2"]),
    "light": dict(bg="#ffffff", line="#d2d2d8", soft="#55555e", accent="#0b7563", levels=["#e4e4e8", "#b1d3cd", "#7bb4ab", "#439587", "#0b7563"]),
}
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{weekday contributionLevel}}}}}}"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        {"Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        sys.exit(f"GitHub API error: {data['errors']}")
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def sample():
    rnd = random.Random(7)
    weeks = [{"contributionDays": [{"weekday": d, "contributionLevel": rnd.choices(LEVELS, [9, 4, 3, 2, 1])[0]} for d in range(7)]} for _ in range(53)]
    return {"totalContributions": 1234, "weeks": weeks}


def render(cal, t):
    pitch, size, x0, y0, cycle = 15, 11.5, 24, 50, 12
    n = len(cal["weeks"])
    w, h = x0 * 2 + n * pitch - 3, y0 + 7 * pitch + 18
    total = cal["totalContributions"]
    label = f"{total:,} contribution{'' if total == 1 else 's'} in the last year"
    css = ["".join(f".l{i}{{fill:{c}}}" for i, c in enumerate(t["levels"])),
           "@keyframes on{0%{opacity:.15}4%,90%{opacity:1}100%{opacity:.15}}",
           f"@keyframes sweep{{0%{{transform:translateX(0);opacity:1}}50%{{transform:translateX({n*pitch}px);opacity:1}}52%,100%{{transform:translateX({n*pitch}px);opacity:0}}}}",
           f".w{{animation:on {cycle}s linear infinite backwards}}.s{{opacity:0;animation:sweep {cycle}s linear infinite}}",
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{label}</title><style>{"".join(css)}</style>',
           f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{t["bg"]}" stroke="{t["line"]}"/>',
           f'<text x="{x0}" y="31" font-family="Inter,-apple-system,Segoe UI,Helvetica,Arial,sans-serif" font-size="14" font-weight="500" fill="{t["soft"]}">{label}</text>']
    for i, week in enumerate(cal["weeks"]):
        cells = "".join(f'<rect class="l{LEVELS.index(d["contributionLevel"])}" x="{x0+i*pitch}" y="{y0+d["weekday"]*pitch}" width="{size}" height="{size}" rx="2.5"/>'
                        for d in week["contributionDays"])
        out.append(f'<g class="w" style="animation-delay:{i/n*cycle/2:.2f}s">{cells}</g>')
    out.append(f'<rect class="s" x="{x0-3}" y="{y0-5}" width="2" height="{7*pitch+7}" rx="1" fill="{t["accent"]}"/></svg>\n')
    return "".join(out)


def main():
    out = Path(sys.argv[1])
    cal = sample() if "--sample" in sys.argv else fetch(os.environ["GITHUB_REPOSITORY_OWNER"], os.environ["GITHUB_TOKEN"])
    out.mkdir(parents=True, exist_ok=True)
    for name, t in THEMES.items():
        (out / f"contributions-{name}.svg").write_text(render(cal, t))


if __name__ == "__main__":
    main()

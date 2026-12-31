import json
import os
import urllib.request
from collections import Counter
from html import escape
from pathlib import Path

USER = "TUPEH"
OUT = Path("dist/stats")
OUT.mkdir(parents=True, exist_ok=True)

def api(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "TUPEH-profile-stats",
            "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
            "Accept": "application/vnd.github+json",
        }
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

user = api(f"https://api.github.com/users/{USER}")
repos = api(
    f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner"
)
repos = [r for r in repos if not r["fork"]]

stars = sum(r["stargazers_count"] for r in repos)
forks = sum(r["forks_count"] for r in repos)

languages = Counter()
for repo in repos:
    try:
        languages.update(api(repo["languages_url"]))
    except Exception:
        pass

def card(title, rows, dark):
    bg = "#0d1117" if dark else "#ffffff"
    fg = "#e6edf3" if dark else "#24292f"
    muted = "#8b949e" if dark else "#57606a"
    border = "#30363d" if dark else "#d0d7de"
    blue = "#58a6ff" if dark else "#0969da"

    items = ""
    for i, (label, value) in enumerate(rows):
        y = 88 + i * 27
        items += (
            f'<text x="28" y="{y}" fill="{muted}" '
            f'font-size="14">{escape(label)}</text>'
            f'<text x="465" y="{y}" text-anchor="end" '
            f'fill="{fg}" font-size="14" font-weight="600">'
            f'{escape(str(value))}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg"
    width="495" height="195" viewBox="0 0 495 195">
    <rect x=".5" y=".5" width="494" height="194"
    rx="8" fill="{bg}" stroke="{border}"/>
    <text x="28" y="43" fill="{fg}"
    font-size="19" font-weight="600">{title}</text>
    <rect x="28" y="57" width="437" height="2" fill="{blue}"/>
    {items}</svg>"""

stats = [
    ("Public repositories", len(repos)),
    ("Total stars", stars),
    ("Total forks", forks),
    ("Followers", user["followers"]),
]

for theme, dark in [("dark", True), ("light", False)]:
    (OUT / f"github-stats-{theme}.svg").write_text(
        card("GitHub Statistics", stats, dark), encoding="utf-8"
    )

total = sum(languages.values()) or 1
top = languages.most_common(6)
palette = ["#3572A5", "#dea584", "#f1e05a",
           "#3178c6", "#89e051", "#563d7c"]

def language_card(dark):
    bg = "#0d1117" if dark else "#ffffff"
    fg = "#e6edf3" if dark else "#24292f"
    muted = "#8b949e" if dark else "#57606a"
    border = "#30363d" if dark else "#d0d7de"

    bars = ""
    labels = ""
    x = 28

    for i, (name, size) in enumerate(top):
        width = 437 * size / total
        bars += (
            f'<rect x="{x:.2f}" y="72" width="{width:.2f}" '
            f'height="10" fill="{palette[i]}"/>'
        )
        x += width

        col = i % 2
        row = i // 2
        lx = 28 + col * 220
        ly = 112 + row * 27
        percent = size / total * 100

        labels += (
            f'<circle cx="{lx+5}" cy="{ly-4}" r="4" '
            f'fill="{palette[i]}"/>'
            f'<text x="{lx+16}" y="{ly}" fill="{fg}" '
            f'font-size="12">{escape(name)}</text>'
            f'<text x="{lx+195}" y="{ly}" text-anchor="end" '
            f'fill="{muted}" font-size="12">{percent:.1f}%</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg"
    width="495" height="195" viewBox="0 0 495 195">
    <rect x=".5" y=".5" width="494" height="194"
    rx="8" fill="{bg}" stroke="{border}"/>
    <text x="28" y="43" fill="{fg}"
    font-size="19" font-weight="600">Most Used Languages</text>
    <clipPath id="bar"><rect x="28" y="72"
    width="437" height="10" rx="5"/></clipPath>
    <g clip-path="url(#bar)">{bars}</g>
    {labels}</svg>"""

for theme, dark in [("dark", True), ("light", False)]:
    (OUT / f"top-langs-{theme}.svg").write_text(
        language_card(dark), encoding="utf-8"
    )

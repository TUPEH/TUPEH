import json
import os
import urllib.request
from datetime import date, timedelta
from html import escape
from pathlib import Path

USER = "TUPEH"
TOKEN = os.environ["GITHUB_TOKEN"]
OUT = Path("dist/stats")
OUT.mkdir(parents=True, exist_ok=True)

today = date.today()
start = today - timedelta(days=364)

query = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""

payload = {
    "query": query,
    "variables": {
        "login": USER,
        "from": f"{start}T00:00:00Z",
        "to": f"{today}T23:59:59Z",
    },
}

request = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json",
        "User-Agent": "TUPEH-profile-streak",
    },
)

with urllib.request.urlopen(request, timeout=30) as response:
    result = json.load(response)

if "errors" in result:
    raise RuntimeError(result["errors"])

calendar = result["data"]["user"]["contributionsCollection"][
    "contributionCalendar"
]

days = {}
for week in calendar["weeks"]:
    for item in week["contributionDays"]:
        days[date.fromisoformat(item["date"])] = item["contributionCount"]

total = calendar["totalContributions"]

# Current streak: if today has no contribution, start from yesterday.
current_day = today if days.get(today, 0) > 0 else today - timedelta(days=1)
current = 0

while days.get(current_day, 0) > 0:
    current += 1
    current_day -= timedelta(days=1)

# Longest streak in the returned contribution calendar.
longest = 0
running = 0

for day in sorted(days):
    if days[day] > 0:
        running += 1
        longest = max(longest, running)
    else:
        running = 0


def make_svg(dark):
    bg = "#0d1117" if dark else "#ffffff"
    fg = "#e6edf3" if dark else "#24292f"
    muted = "#8b949e" if dark else "#57606a"
    border = "#30363d" if dark else "#d0d7de"
    accent = "#58a6ff" if dark else "#0969da"

    metrics = [
        ("Current streak", current, "days"),
        ("Longest streak", longest, "days"),
        ("Contributions", total, "in the last year"),
    ]

    blocks = ""
    positions = [28, 190, 352]

    for (label, value, suffix), x in zip(metrics, positions):
        blocks += f"""
        <text x="{x}" y="91" fill="{muted}" font-size="12">
          {escape(label)}
        </text>
        <text x="{x}" y="133" fill="{fg}"
              font-size="31" font-weight="700">
          {value}
        </text>
        <text x="{x}" y="155" fill="{muted}" font-size="11">
          {escape(suffix)}
        </text>
        """

    return f"""<svg xmlns="http://www.w3.org/2000/svg"
      width="495" height="195" viewBox="0 0 495 195">
      <rect x=".5" y=".5" width="494" height="194"
        rx="8" fill="{bg}" stroke="{border}"/>
      <text x="28" y="43" fill="{fg}"
        font-size="19" font-weight="600">
        Contribution Streak
      </text>
      <rect x="28" y="57" width="437" height="2"
        fill="{accent}"/>
      {blocks}
    </svg>"""


for theme, dark in [("dark", True), ("light", False)]:
    (OUT / f"streak-{theme}.svg").write_text(
        make_svg(dark), encoding="utf-8"
    )

print(
    f"Generated streak SVGs: current={current}, "
    f"longest={longest}, contributions={total}"
)
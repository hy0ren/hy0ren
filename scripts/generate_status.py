#!/usr/bin/env python3
"""Draw the 8-bit Player Stats card.

The GitHub column is live: the nightly workflow runs this with GITHUB_TOKEN.
The IRL column is fixed resume facts. Writes dist/status-window.svg.
"""
import json
import math
import os
import urllib.request

from pixel import C, Svg, blocks, header, window

TOKEN = os.environ.get("GITHUB_TOKEN", "")
USER = os.environ.get("GH_USER", "hy0ren")
API = "https://api.github.com"
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "status-window"}


def api(url):
    req = urllib.request.Request(url, headers={**HEADERS, "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def gql(query):
    req = urllib.request.Request(f"{API}/graphql", data=json.dumps({"query": query}).encode(),
                                 headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())["data"]["user"]


repos = [r for r in api(f"{API}/users/{USER}/repos?per_page=100&type=owner") if not r["fork"]]
code_bytes = 0
for r in repos:
    try:
        code_bytes += sum(api(r["languages_url"]).values())
    except Exception:
        pass

# Lifetime totals: GitHub only reports contributions one year at a time.
lifetime = commits = 0
try:
    years = gql('query{user(login:"%s"){contributionsCollection{contributionYears}}}'
                % USER)["contributionsCollection"]["contributionYears"]
    for y in years:
        c = gql(f'query{{user(login:"{USER}"){{contributionsCollection(from:"{y}-01-01T00:00:00Z",'
                f'to:"{y}-12-31T23:59:59Z"){{contributionCalendar{{totalContributions}} '
                f'totalCommitContributions}}}}}}')["contributionsCollection"]
        lifetime += c["contributionCalendar"]["totalContributions"]
        commits += c["totalCommitContributions"]
except Exception:
    pass

# RPG curve: LV = 2 * sqrt(lifetime contributions). Early levels come fast, later ones take work.
level = min(99, int(2 * math.sqrt(lifetime)))
lo, hi = (level / 2) ** 2, ((level + 1) / 2) ** 2
exp = (lifetime - lo) / (hi - lo) if level < 99 else 1

GITHUB = [
    ("CONTRIBUTIONS", f"{lifetime:,}"),
    ("COMMITS", f"{commits:,}"),
    ("CODE SHIPPED", f"{code_bytes / 1e6:.1f} MB"),
    ("PUBLIC REPOS", str(len(repos))),
]
IRL = [
    ("STUDENTS TAUGHT", "300+"),
    ("AWS.COM AUTHORS", "300+"),
    ("TESTS WRITTEN", "799+"),
    ("HACKATHON WINS", "1"),
]

W, H = 960, 356
svg = Svg(W, H, f"Player stats. Level {level}. GitHub, all time: {lifetime} contributions, "
          f"{commits} commits, {code_bytes / 1e6:.1f} MB of code across {len(repos)} public repos. "
          "In real life: 300+ students taught as head TA, 300+ AWS.com authors using his tool, "
          "799+ tests written, 1 hackathon win.")
svg.rect(0, 0, W, H, C["N"])
header(svg, "PLAYER STATS", "GITHUB NUMBERS REFRESH EVERY NIGHT")
window(svg, 32, 128, 880, 196)

svg.text("LV", 68, 156, 3, C["w"])
svg.group("pop fc", "animation-delay:.3s")
svg.text(str(level), 68, 186, 10, C["G"], shadow=C["K"])
svg.end()
svg.text("EXP", 68, 284, 2, C["w"])
blocks(svg, 108, 284, max(1, round(exp * 10)), 10, w=10, h=14, gap=4, delay=0.6)

for col, (x0, x1, title, color, rows) in enumerate([
    (300, 588, "GITHUB, ALL TIME", "L", GITHUB),
    (624, 884, "IN REAL LIFE", "P", IRL),
]):
    svg.text(title, x0, 156, 2, C[color])
    for i, (label, value) in enumerate(rows):
        y = 188 + i * 30
        svg.text(label, x0, y, 2, C["W"])
        svg.group("rise", f"animation-delay:{0.5 + col * 0.3 + i * 0.1:.2f}s")
        svg.text(value, x1, y, 2, C["G"], align="right")
        svg.end()

os.makedirs("dist", exist_ok=True)
with open("dist/status-window.svg", "w") as f:
    f.write(svg.render())
print(f"level={level} lifetime={lifetime} commits={commits} code={code_bytes} repos={len(repos)}")

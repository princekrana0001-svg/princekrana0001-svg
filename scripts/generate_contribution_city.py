import json
import os
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape

USER = "princekrana0001-svg"
TOKEN = os.environ["GITHUB_TOKEN"]
OUT = Path("profile")
OUT.mkdir(exist_ok=True)

now = datetime.now(timezone.utc)
start = now - timedelta(days=364)
query = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            date
            weekday
          }
        }
      }
    }
  }
}
"""
payload = json.dumps({
    "query": query,
    "variables": {
        "login": USER,
        "from": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "to": now.strftime("%Y-%m-%dT%H:%M:%SZ")
    }
}).encode()
request = urllib.request.Request(
    "https://api.github.com/graphql",
    data=payload,
    headers={
        "Authorization": "Bearer " + TOKEN,
        "Content-Type": "application/json",
        "User-Agent": "prince-contribution-city"
    }
)
with urllib.request.urlopen(request, timeout=45) as response:
    result = json.load(response)

if result.get("errors"):
    raise RuntimeError("GitHub GraphQL error: " + json.dumps(result["errors"]))

calendar = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks = calendar["weeks"]
days = [day for week in weeks for day in week["contributionDays"]][-364:]
if len(days) < 300:
    raise RuntimeError("Contribution calendar returned too few days")

total = sum(day["contributionCount"] for day in days)
active = sum(1 for day in days if day["contributionCount"] > 0)
best = max(days, key=lambda day: day["contributionCount"])
best_date = datetime.strptime(best["date"], "%Y-%m-%d").strftime("%b %d")
average = round(total / 364, 1)

def level(count):
    if count == 0:
        return 0
    if count <= 2:
        return 1
    if count <= 5:
        return 2
    if count <= 9:
        return 3
    return 4

colors = ["#101c2b", "#123b55", "#087da0", "#00a8cf", "#00e5ff"]
cyan = "#00d4ff"
muted = "#8ba6ba"
white = "#eaf7ff"

# Isometric contribution city: one miniature tower for each day.
W, H = 1120, 520
parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
    '<defs>',
    '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#07111f"/><stop offset="1" stop-color="#0b2034"/></linearGradient>',
    '<linearGradient id="glow" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#00e5ff"/><stop offset="1" stop-color="#286cff"/></linearGradient>',
    '<filter id="softGlow" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
    '</defs>',
    '<rect width="1120" height="520" rx="18" fill="url(#bg)"/>',
    '<path d="M0 110 H1120 M0 470 H1120" stroke="#16334a" stroke-width="1"/>',
    '<text x="42" y="42" fill="#00d4ff" font-family="Verdana,Arial" font-size="13" font-weight="bold" letter-spacing="3">PRINCE RANA  /  GITHUB ACTIVITY</text>',
    '<text x="42" y="78" fill="#f0f8ff" font-family="Verdana,Arial" font-size="25" font-weight="bold">THE CONTRIBUTION CITY</text>',
    '<text x="43" y="99" fill="#8ba6ba" font-family="Verdana,Arial" font-size="11">A year of building, mapped as a living neon skyline</text>',
]

# Four compact live stats at the top.
stats = [
    ("CONTRIBUTIONS", f"{total:,}"),
    ("ACTIVE DAYS", f"{active:,}"),
    ("BEST DAY", f"{best['contributionCount']}"),
    ("DAILY AVG", f"{average}"),
]
for index, (label, value) in enumerate(stats):
    x = 560 + index * 135
    parts.append(f'<rect x="{x}" y="27" width="122" height="68" rx="9" fill="#0d263a" stroke="#17415b"/>')
    parts.append(f'<text x="{x+12}" y="50" fill="{muted}" font-family="Verdana,Arial" font-size="9" letter-spacing="1">{label}</text>')
    parts.append(f'<text x="{x+12}" y="78" fill="{cyan}" font-family="Verdana,Arial" font-size="22" font-weight="bold">{escape(value)}</text>')

# A faint distant skyline adds depth without obscuring the contribution towers.
for i in range(24):
    x = i * 49
    height = 18 + ((i * 17) % 45)
    parts.append(f'<rect x="{x}" y="{465-height}" width="24" height="{height}" fill="#0b1c2d" opacity="0.7"/>')

# Place 52 weeks x 7 weekdays in an isometric grid, back-to-front.
grid = days[-364:]
cells = []
for index, day in enumerate(grid):
    col = index // 7
    row = index % 7
    cells.append((col + row, col, row, day))
for _, col, row, day in sorted(cells):
    count = day["contributionCount"]
    cx = 480 + (col - row) * 12
    base_y = 135 + (col + row) * 5.55
    h = 0 if count == 0 else min(48, 7 + count * 4)
    top_y = base_y - h
    hw, hh = 10, 5
    color = colors[level(count)]
    side_left = "#0b263a" if count == 0 else colors[max(1, level(count)-1)]
    side_right = "#102f49" if count == 0 else colors[level(count)]
    # Left and right faces of the little isometric building.
    parts.append(f'<polygon points="{cx-hw},{top_y} {cx},{top_y+hh} {cx},{base_y+hh} {cx-hw},{base_y}" fill="{side_left}" stroke="#17364d" stroke-width="0.45"/>')
    parts.append(f'<polygon points="{cx+hw},{top_y} {cx},{top_y+hh} {cx},{base_y+hh} {cx+hw},{base_y}" fill="{side_right}" stroke="#17364d" stroke-width="0.45"/>')
    parts.append(f'<polygon points="{cx},{top_y-hh} {cx+hw},{top_y} {cx},{top_y+hh} {cx-hw},{top_y}" fill="{color}" stroke="#23506a" stroke-width="0.55"/>')
    if count >= 3:
        parts.append(f'<path d="M{cx} {top_y-hh+2} l0 {max(2,h-7)}" stroke="#b8f7ff" stroke-opacity="0.23" stroke-width="1"/>')
    title = escape(f"{day['date']}: {count} contributions")
    parts.append(f'<title>{title}</title>')

# Legend.
parts.append('<text x="42" y="493" fill="#8ba6ba" font-family="Verdana,Arial" font-size="10">LESS</text>')
for i, color in enumerate(colors):
    x = 82 + i * 20
    parts.append(f'<rect x="{x}" y="482" width="13" height="13" rx="2" fill="{color}"/>')
parts.append('<text x="190" y="493" fill="#8ba6ba" font-family="Verdana,Arial" font-size="10">MORE CONTRIBUTIONS</text>')
parts.append(f'<text x="1075" y="493" text-anchor="end" fill="#52748b" font-family="Verdana,Arial" font-size="10">PEAK DAY: {best_date}</text>')
parts.append('</svg>')
(OUT / "contribution-city.svg").write_text("".join(parts), encoding="utf-8")

# Companion 2D heatmap using the same daily data, preserving calendar-like readability.
W2, H2 = 1120, 190
heat = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W2}" height="{H2}" viewBox="0 0 {W2} {H2}">',
    '<rect width="1120" height="190" rx="16" fill="#07111f" stroke="#17364d"/>',
    '<text x="30" y="31" fill="#00d4ff" font-family="Verdana,Arial" font-size="12" font-weight="bold" letter-spacing="2">DAILY CONTRIBUTION HEATMAP</text>',
    '<text x="1090" y="31" text-anchor="end" fill="#8ba6ba" font-family="Verdana,Arial" font-size="10">LAST 52 WEEKS</text>',
]
# Calendar weeks are drawn column-wise, Sunday to Saturday.
for index, day in enumerate(grid):
    col = index // 7
    row = index % 7
    x = 115 + col * 18
    y = 52 + row * 17
    fill = colors[level(day["contributionCount"])]
    title = escape(f"{day['date']}: {day['contributionCount']} contributions")
    heat.append(f'<rect x="{x}" y="{y}" width="13" height="12" rx="2.5" fill="{fill}" stroke="#16364c" stroke-width="0.5"><title>{title}</title></rect>')
for row, label in enumerate(["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]):
    heat.append(f'<text x="28" y="{61+row*17}" fill="#7895aa" font-family="Verdana,Arial" font-size="9">{label}</text>')
heat.append('<text x="1090" y="180" text-anchor="end" fill="#7895aa" font-family="Verdana,Arial" font-size="9">Built from GitHub contribution calendar data</text>')
heat.append('</svg>')
(OUT / "contribution-heatmap.svg").write_text("".join(heat), encoding="utf-8")

print(f"Generated contribution city and heatmap: {total} contributions, {active} active days, peak {best['contributionCount']} on {best_date}.")

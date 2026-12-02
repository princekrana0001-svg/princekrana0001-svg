import json
import os
import urllib.request
from collections import Counter
from pathlib import Path

USER = "princekrana0001-svg"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = Path("profile")
OUT.mkdir(exist_ok=True)

def api(url):
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": "Bearer " + TOKEN,
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "profile-card-generator"
    })
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)

user = api("https://api.github.com/users/" + USER)
repos = []
for page in range(1, 6):
    batch = api("https://api.github.com/users/" + USER + "/repos?per_page=100&page=" + str(page) + "&type=owner")
    repos.extend(batch)
    if len(batch) < 100:
        break

stars = sum(r.get("stargazers_count", 0) for r in repos)
forks = sum(r.get("forks_count", 0) for r in repos)
langs = Counter()
for repo in repos:
    if not repo.get("fork"):
        try:
            langs.update(api(repo["languages_url"]))
        except Exception:
            pass
top = langs.most_common(6)
total = sum(langs.values()) or 1

def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def card_start(title):
    return '<svg xmlns="http://www.w3.org/2000/svg" width="495" height="165" viewBox="0 0 495 165"><rect x="1" y="1" width="493" height="163" rx="10" fill="#0d1117" stroke="#30363d"/><text x="24" y="30" fill="#00d4ff" font-family="Verdana,Arial" font-size="15" font-weight="bold">' + esc(title) + '</text>'

stats = card_start("GitHub Statistics")
items = [
    ("Public repos", user.get("public_repos", 0)),
    ("Followers", user.get("followers", 0)),
    ("Stars earned", stars),
    ("Forks", forks),
]
for i, (label, value) in enumerate(items):
    x = 28 + (i % 2) * 235
    y = 78 + (i // 2) * 58
    stats += '<text x="' + str(x) + '" y="' + str(y) + '" fill="#f0f6fc" font-family="Verdana,Arial" font-size="23" font-weight="bold">' + str(value) + '</text>'
    stats += '<text x="' + str(x) + '" y="' + str(y + 19) + '" fill="#8b949e" font-family="Verdana,Arial" font-size="11">' + esc(label) + '</text>'
stats += '</svg>'
(OUT / "stats.svg").write_text(stats, encoding="utf-8")

palette = ["#00d4ff", "#58a6ff", "#a371f7", "#3fb950", "#f0883e", "#db61a2"]
languages = card_start("Most Used Languages")
languages += '<rect x="24" y="48" width="447" height="9" rx="4" fill="#21262d"/>'
cursor = 24
for i, (name, count) in enumerate(top):
    width = 447 * count / total
    languages += '<rect x="' + str(cursor) + '" y="48" width="' + str(max(width, 1)) + '" height="9" fill="' + palette[i % len(palette)] + '"/>'
    cursor += width
for i, (name, count) in enumerate(top):
    col = i % 3
    row = i // 3
    x = 28 + col * 155
    y = 88 + row * 37
    languages += '<circle cx="' + str(x) + '" cy="' + str(y - 4) + '" r="4" fill="' + palette[i % len(palette)] + '"/>'
    languages += '<text x="' + str(x + 11) + '" y="' + str(y) + '" fill="#c9d1d9" font-family="Verdana,Arial" font-size="11">' + esc(name) + '</text>'
    languages += '<text x="' + str(x + 11) + '" y="' + str(y + 13) + '" fill="#8b949e" font-family="Verdana,Arial" font-size="9">' + str(round(count * 100 / total, 1)) + '%</text>'
languages += '</svg>'
(OUT / "top-langs.svg").write_text(languages, encoding="utf-8")
print("Generated profile/stats.svg and profile/top-langs.svg")

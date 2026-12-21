"""Render the streak and 30-day graph from the same GitHub calendar."""
import json
import subprocess
from datetime import date, datetime, timedelta, timezone
from pathlib import Path


def user_data(fields):
    query = 'query {user(login:"MohitXCode") {' + fields + '}}'
    response = subprocess.check_output(["gh", "api", "graphql", "-f", "query=" + query])
    return json.loads(response)["data"]["user"]


today = datetime.now(timezone.utc).date()
created = date.fromisoformat(user_data("createdAt")["createdAt"][:10])
fields = []
for year in range(created.year, today.year + 1):
    end = f', to:"{year}-12-31T23:59:59Z"' if year < today.year else ""
    fields.append(f'y{year}: contributionsCollection(from:"{year}-01-01T00:00:00Z"{end})'
                  '{contributionCalendar {weeks {contributionDays {date contributionCount}}}}')
counts = {}
for collection in user_data(" ".join(fields)).values():
    for week in collection["contributionCalendar"]["weeks"]:
        for item in week["contributionDays"]:
            counts[date.fromisoformat(item["date"])] = int(item["contributionCount"])
history = sorted((d, v) for d, v in counts.items() if created <= d <= today)
if len(history) != (today-created).days + 1 or any(v < 0 for _, v in history):
    raise ValueError("Incomplete calendar")


def streaks(records):
    current = best = 0
    last = best_end = None
    for d, count in records:
        if count:
            current += 1
            last = d
            if current > best:
                best, best_end = current, d
        elif d != records[-1][0]:  # Today still has time for a contribution.
            current = 0
    return current, last, best, best_end


def span(n, end):
    if not n:
        return "No active streak"
    start = end - timedelta(days=n-1)
    first = f"{start:%b} {start.day}" + (f", {start.year}" if start.year != end.year else "")
    final = f"{end:%b} {end.day}, {end.year}"
    return final if n == 1 else f"{first} – {final}"


current, last, best, best_end = streaks(history)
lifetime = sum(v for _, v in history)
cards = [(167, lifetime, "Total contributions", f"Since {created:%b %Y}"),
         (500, current, "Current streak", span(current, last)),
         (833, best, "Longest streak", span(best, best_end))]
svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="200" viewBox="0 0 1000 200">
<title>{lifetime:,} contributions · Current streak {current} days · Longest streak {best} days</title>
<style>
@media (prefers-reduced-motion:no-preference) {{
  .arc {{animation:draw 1.6s ease-out}}
  @keyframes draw {{from {{stroke-dasharray:0 1}} to {{stroke-dasharray:1 1}}}}
}}
</style>
<rect width="1000" height="200" rx="22" fill="#f6f4eb"/>
<path d="M333 40V160 M667 40V160" stroke="#c6d3c2" stroke-width="1.5"/>
<path class="arc" d="M453 84 A47 47 0 0 1 547 84" pathLength="1" fill="none" stroke="#ce714b" stroke-width="4" stroke-linecap="round"/>
<path d="M445 91H555" stroke="#779989" stroke-width="3" stroke-linecap="round"/>
<g font-family="Arial, sans-serif" text-anchor="middle">"""]
for x, value, label, detail in cards:
    size = 38 if x == 500 and value >= 100 else 48
    color = "#994529" if x == 500 else "#193b34"
    svg.append(f"""<text x="{x}" y="82" font-size="{size}" font-weight="bold" fill="#193b34">{value:,}</text>
<text x="{x}" y="128" font-size="24" font-weight="bold" fill="{color}">{label}</text>
<text x="{x}" y="161" font-size="19" fill="#365f54">{detail}</text>""")
svg.append("</g></svg>")
Path("assets/streak.svg").write_text("\n".join(svg) + "\n", encoding="utf8")

days = history[-30:]
total = sum(v for _, v in days)
peak = max(v for _, v in days)
step = next(n * 10**p for p in range(8) for n in (1, 2, 3, 4, 5, 6, 8) if n * 10**p * 2 >= peak)
points = [(76 + i * 30, 214 - 122 * v / (2 * step)) for i, (_, v) in enumerate(days)]
line = "M" + " ".join(f"{x},{y:.2f}" for x, y in points)
svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="274" viewBox="0 0 1000 274">
<title>{total} contributions in 30 days ending {days[-1][0]}</title>
<defs>
  <linearGradient id="sage" x2="0" y2="1">
    <stop stop-color="#779989" stop-opacity=".55"/>
    <stop offset="1" stop-color="#779989" stop-opacity=".08"/>
  </linearGradient>
</defs>
<style>
@media (prefers-reduced-motion:no-preference) {{
  .trace {{animation:draw 1.6s ease-out}}
  @keyframes draw {{from {{stroke-dasharray:0 1}} to {{stroke-dasharray:1 1}}}}
}}
</style>
<rect width="1000" height="274" rx="22" fill="#f6f4eb"/>
<g font-family="Arial, sans-serif" font-size="19" fill="#365f54">
<text x="32" y="49" font-size="26" font-weight="bold" fill="#193b34">{total:,} contributions</text>
<text x="966" y="48" text-anchor="end">Last 30 days</text>"""]
for i in range(3):
    y = 214 - 61*i
    svg.append(f'<path d="M76 {y}H946" stroke="#c6d3c2"/><text x="60" y="{y+6}" text-anchor="end">{i*step}</text>')
for i in (0, 6, 12, 18, 24, 29):
    d = days[i][0]
    svg.append(f'<text x="{points[i][0]}" y="250" text-anchor="middle">{d:%b} {d.day}</text>')
svg.append(f'<path d="{line} V214 H76Z" fill="url(#sage)"/>')
svg.append(f'<path class="trace" d="{line}" pathLength="1" stroke="#365f54" stroke-width="3.5" stroke-linejoin="round" fill="none"/>')
for i, (x, y) in enumerate(points):
    d, v = days[i]
    r, color = (6, "#ce714b") if i == 29 else (3, "#365f54")
    svg.append(f'<circle cx="{x}" cy="{y:.2f}" r="{r}" fill="{color}"><title>{d} · {v}</title></circle>')
svg.append("</g></svg>")
Path("assets/activity.svg").write_text("\n".join(svg) + "\n", encoding="utf8")

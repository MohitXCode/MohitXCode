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


def render(name, title, height, art):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="640" height="{height}" viewBox="0 0 640 {height}">
<title>{title}</title>
<style>
text {{font-family:Inter, "Segoe UI", Arial, sans-serif}}
.metric {{font-family:"Geist Mono", Consolas, monospace; font-size:23px}}
@media (prefers-reduced-motion:no-preference) {{
  @keyframes trace {{from {{stroke-dasharray:0 1}} to {{stroke-dasharray:1 1}}}}
  .trace {{animation:trace 1.4s ease-out}}
}}
</style>
<rect x=".5" y=".5" width="639" height="{height-1}" rx="12" fill="#fff" stroke="#e5e5e5"/>
<g fill="#525252" font-size="14">{art}</g>
</svg>
"""
    Path(f"assets/{name}.svg").write_text(svg, encoding="utf8")


current, _, best, _ = streaks(history)
total = sum(v for _, v in history)
metrics = '<path d="M213 15V61M426 15V61" stroke="#e5e5e5"/>'
for x, label, value in [(106, "Total contributions", f"{total:,}"),
                        (320, "Current streak", f"{current} day" + ("s" if current != 1 else "")),
                        (533, "Longest streak", f"{best} day" + ("s" if best != 1 else ""))]:
    color = "#2563eb" if x == 320 else "#0a0a0a"
    metrics += f"""
    <g text-anchor="middle">
      <text x="{x}" y="27">{label}</text>
      <text x="{x}" y="56" class="metric" fill="{color}">{value}</text>
    </g>"""
render("streak", f"{total} contributions, current streak {current} days, longest streak {best} days", 76, metrics)

days = history[-30:]
peak = max(v for _, v in days)
step = next(k * 10**p for p in range(8) for k in (1, 2, 3, 4, 5, 6, 8) if k * 2 * 10**p >= peak)
points = [(48 + 19.4*i, 108 - 60*v/(2*step)) for i, (_, v) in enumerate(days)]
line = "M" + " ".join(f"{x:.1f},{y:.2f}" for x, y in points)
recent = sum(v for _, v in days)
chart = f"""
<defs><linearGradient id="fade" x2="0" y2="1">
<stop stop-color="#2563eb" stop-opacity=".18"/><stop offset="1" stop-color="#2563eb" stop-opacity=".02"/>
</linearGradient></defs>
<text x="18" y="26" fill="#171717" font-weight="600">{recent:,} contributions</text>
<text x="620" y="26" text-anchor="end">Last 30 days</text>"""
for i in range(3):
    y = 108 - 30*i
    chart += f'<path d="M48 {y}H611" stroke="#e5e5e5"/><text x="38" y="{y+4}" text-anchor="end" font-size="12">{i*step}</text>'
for i in (0, 7, 14, 21, 29):
    d = days[i][0]
    chart += f'<text x="{points[i][0]:.1f}" y="131" text-anchor="middle" font-size="12">{d:%b} {d.day}</text>'
x, y = points[-1]
chart += f"""
<path d="{line}V108H48Z" fill="url(#fade)"/>
<path class="trace" d="{line}" pathLength="1" fill="none" stroke="#2563eb" stroke-width="2.2" stroke-linejoin="round"/>
<circle cx="{x:.1f}" cy="{y:.2f}" r="4" fill="#2563eb" stroke="white" stroke-width="1.5"/>"""
render("activity", f"{recent} contributions in 30 days ending {days[-1][0]}", 145, chart)

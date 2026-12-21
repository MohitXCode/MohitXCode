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


def text(x, y, label, size=21, serif=False, anchor="middle"):
    font = 'font-family="Georgia, Times New Roman, serif" letter-spacing="-2"' if serif else ''
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" {font}>{label}</text>'


def render(name, title, height, art):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}">
<title>{title}</title>
<defs>
  <clipPath id="edge"><rect width="1000" height="{height}" rx="26"/></clipPath>
  <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
    <path d="M0 24V0H24" fill="none" stroke="#b8caf5" stroke-width="1.2" opacity=".56"/>
  </pattern>
  <filter id="paper" x="-20%" y="-30%" width="140%" height="170%">
    <feDropShadow dx="0" dy="7" stdDeviation="6" flood-opacity=".11"/>
    <feDropShadow dx="0" dy="2" stdDeviation="1" flood-opacity=".09"/>
  </filter>
</defs>
<style>
@media (prefers-reduced-motion:no-preference) {{
  @keyframes trace {{from {{stroke-dasharray:0 1}} to {{stroke-dasharray:1 1}}}}
  .pen {{animation:trace 1.7s ease-out}}
}}
</style>
<g clip-path="url(#edge)" font-family="Arial, sans-serif" fill="#030302">
<rect width="1000" height="{height}" fill="#fff3e7"/>
{art}
</g></svg>
"""
    Path(f"assets/{name}.svg").write_text(svg, encoding="utf8")


current, last, best, best_end = streaks(history)
total = sum(v for _, v in history)
heading = """<path d="M40 54L352 46L348 69L42 75Z" fill="#fde99b"/>"""
heading += text(40, 67, "GitHub activity", 49, True, "start")
heading += """<path d="M368 45l13-21m-4 30 24-8m-24 19 17 7" fill="none" stroke="#ff4500" stroke-width="4" stroke-linecap="round"/>"""
notes = [
    (185, -2, "#9bd8a9", "Total contributions", total, f"Since {created:%b %Y}"),
    (500, 1, "#fde99b", "Current streak", current, span(current, last)),
    (815, -1, "#b8caf5", "Longest streak", best, span(best, best_end)),
]
for x, angle, color, label, value, detail in notes:
    number = f"{value:,}" if x == 185 else f"{value} day" + ("s" if value != 1 else "")
    heading += f"""
<g transform="translate({x} 112) rotate({angle} 0 90)">
  <rect x="-140" width="280" height="178" rx="5" fill="{color}" filter="url(#paper)"/>
  <path d="M-54-12l10 1 5-3 89 1-3 5 4 6-4 8 3 8-103 1 4-7-4-6 4-6Z" transform="rotate({-angle*3})" fill="white" opacity=".68"/>
  {text(0, 54, label, 23)}
  {text(0, 116, number, 58 if len(number) < 8 else 46, True)}
  {text(0, 153, detail, 19)}
</g>"""
render("streak", f"{total} contributions, current streak {current} days, longest streak {best} days", 326, heading)

days = history[-30:]
peak = max(v for _, v in days)
step = next(k * 10**p for p in range(8) for k in (1, 2, 3, 4, 5, 6, 8) if k * 2 * 10**p >= peak)
points = [(94 + 29*i, 251 - 140*v/(2*step)) for i, (_, v) in enumerate(days)]
line = "M" + " ".join(f"{x},{y:.2f}" for x, y in points)
recent = sum(v for _, v in days)
chart = f"""
<rect x="24" y="22" width="952" height="282" rx="16" fill="white" filter="url(#paper)"/>
<rect x="24" y="22" width="952" height="282" rx="16" fill="url(#grid)"/>
<path d="M47 56l279-6-3 23-273 4Z" fill="#9bd8a9"/>
{text(50, 71, f'{recent:,} contributions', 39, True, 'start')}
<g transform="translate(741 36) rotate(2)">
  <rect width="207" height="43" rx="21" fill="#030302"/>
  <g fill="white">{text(104, 29, 'Last 30 days', 22)}</g>
</g>"""
for i in range(3):
    y = 251 - 70*i
    chart += f'<path d="M94 {y}H935" stroke="#858582" stroke-dasharray="4 5"/>'
    chart += text(79, y+7, i*step, 19, anchor="end")
for i in (0, 6, 12, 18, 24, 29):
    d = days[i][0]
    chart += text(points[i][0], 285, f"{d:%b} {d.day}", 19)
chart += f"""
<path d="{line}V251H94Z" fill="#b8caf5" opacity=".6"/>
<path class="pen" d="{line}" pathLength="1" fill="none" stroke="#030302" stroke-width="3.5" stroke-linejoin="round"/>"""
for (x, y), (d, v) in zip(points, days):
    chart += f'<circle cx="{x}" cy="{y:.2f}" r="3.5"><title>{d} · {v}</title></circle>'
chart += f'<circle cx="{x}" cy="{y:.2f}" r="8" fill="#ff4500" stroke="white" stroke-width="2"/>'
render("activity", f"{recent} contributions in 30 days ending {days[-1][0]}", 328, chart)

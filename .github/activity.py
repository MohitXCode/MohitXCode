"""Draw a 30-day profile chart from GitHub's contribution calendar."""
import json
import subprocess
from datetime import date, timedelta
from pathlib import Path

query = """query {
  user(login:"MohitXCode") {
    contributionsCollection {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}"""
response = subprocess.check_output(["gh", "api", "graphql", "-f", "query=" + query])
weeks = json.loads(response)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
days = [(date.fromisoformat(d["date"]), int(d["contributionCount"]))
        for w in weeks for d in w["contributionDays"]][-30:]
if len(days) != 30 or any(d != days[0][0] + timedelta(days=i) or v < 0
                          for i, (d, v) in enumerate(days)):
    raise ValueError("Incomplete calendar")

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

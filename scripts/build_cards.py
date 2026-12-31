"""Builds the impact and activity cards in assets/. Standard library only.

With GITHUB_TOKEN set it refreshes assets/activity.json from the GitHub API first;
without it, the cards are drawn from the last saved data.
"""
import json, math, os, urllib.request
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

USER = "taopi74"
OUT = Path(__file__).resolve().parent.parent / "assets"
DATA = OUT / "activity.json"

BG, LINE, TEXT, MUTED = "#1b1d33", "#383b5c", "#ffffff", "#b4b6d0"
AMBER, MINT = "#f0996b", "#a9c4ff"
SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
W = 900


def svg(h, label, body, style=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-label="{label}">
<style>text{{font-family:{SANS};fill:{TEXT}}}.m{{fill:{MUTED}}}{style}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<defs><clipPath id="c"><rect width="{W}" height="{h}" rx="14"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="{W}" height="{h}" fill="{BG}"/>
{body}</g></svg>
'''


def text(x, y, s, size=16, weight=400, cls="", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" class="{cls}" {extra}>{s}</text>'


def impact():
    # Bar lengths are true to scale, from the low end of each "before" range (8-hour days).
    jobs = [("Compliance verification", "7–8 people, 3–4 days a week", "1 person, under 40 minutes", 40 / (3 * 8 * 60)),
            ("Payroll cross-check", "2–3 people, 4–5 hours a week", "Under 1.33 seconds, 99.98% accurate", 1.33 / (4 * 3600))]
    out = []
    for k, (name, before, after, ratio) in enumerate(jobs):
        x, full = 40 + k * 430, 390
        out += [text(x, 52, name, 23, 700),
                text(x, 92, before, 17, cls="m"),
                f'<rect x="{x}" y="104" width="{full}" height="16" rx="3" fill="{AMBER}"/>',
                text(x, 160, after, 17, 600, extra=f'style="fill:{MINT}"'),
                f'<rect x="{x}" y="172" width="{max(1.5, full * ratio):.1f}" height="16" rx="1" fill="{MINT}"/>']
    out.append(text(40, 224, "Time before and after automation. Bars are to scale, counting 8-hour days.", 14, cls="m"))
    return svg(248, "Compliance verification went from 7-8 people over 3-4 days to one person in under 40 minutes. "
                    "Payroll cross-check went from 4-5 hours to under 1.33 seconds at 99.98% accuracy.", "\n".join(out))


def activity(data):
    start = date.fromisoformat(data["start"])
    days = data["days"]
    weeks = [sum(days[i:i + 7]) for i in range(0, len(days), 7)]
    top, step, base = max(max(weeks), 1), 480 / len(weeks), 172
    out = [text(40, 52, "Last 12 months", 23, 700),
           text(520, 52, f"{sum(days):,} contributions", 17, cls="m", extra='text-anchor="end"')]
    month = None
    for i, n in enumerate(weeks):
        x, h = 40 + i * step, 3 if not n else 8 + 88 * math.sqrt(n / top)
        out.append(f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{step - 2.5:.1f}" height="{h:.1f}" rx="1.5" fill="{MINT if n else LINE}"/>')
        d = start + timedelta(days=7 * i + 6)
        if d.month != month and d.month % 3 == 1 and i < len(weeks) - 3:
            out.append(text(f"{x:.1f}", 196, d.strftime("%b"), 14, cls="m"))
        month = d.month
    langs = Counter(data["languages"]).most_common(5)
    out.append(text(580, 52, "Public repos by language", 23, 700))
    for i, (name, n) in enumerate(langs):
        y = 86 + i * 27
        out += [text(580, y, name, 16), f'<rect x="710" y="{y - 11}" width="{120 * n / langs[0][1]:.1f}" height="11" rx="2" fill="{AMBER}"/>',
                text(860, y, n, 16, cls="m", extra='text-anchor="end"')]
    return svg(220, f"{sum(days)} GitHub contributions in the last 12 months. Top languages: " + ", ".join(l for l, _ in langs), "\n".join(out))


def refresh(token):
    query = '''query($u:String!){user(login:$u){
      contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}
      repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{primaryLanguage{name}}}}}'''
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query, "variables": {"u": USER}}).encode(),
                                 {"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.load(r)
    if res.get("errors"):
        raise SystemExit(f"GitHub API error: {res['errors']}")
    u = res["data"]["user"]
    days = [d for w in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    return {"start": days[0]["date"], "days": [d["contributionCount"] for d in days],
            "languages": dict(Counter(n["primaryLanguage"]["name"] for n in u["repositories"]["nodes"] if n["primaryLanguage"]))}


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        DATA.write_text(json.dumps(refresh(token)) + "\n", encoding="utf-8")
    data = json.loads(DATA.read_text(encoding="utf-8"))
    for name, content in {"impact": impact(), "activity": activity(data)}.items():
        (OUT / f"{name}.svg").write_text(content, encoding="utf-8")

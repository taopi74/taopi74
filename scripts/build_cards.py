"""Builds the profile cards in assets/. Standard library only.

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

BG, LINE, TEXT, MUTED = "#0f2350", "#28407a", "#ffffff", "#a9bde4"
AMBER, MINT = "#ffc933", "#7cc4ff"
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


def hero():
    """A plane tows the name banner while a drone delivers and a rocket launches."""
    wave = lambda dy, xs: " L".join(f"{x},{128 + dy + 7 * math.sin((x - 60) / 74):.1f}" for x in xs)
    xs = range(60, 525, 6)
    cloud = '<path d="M0 0h92a17 17 0 0 0-8-32a27 27 0 0 0-50-9a21 21 0 0 0-30 17a13 13 0 0 0-4 24z" fill="#fff"/>'
    stars = "".join(f'<circle cx="{(i * 197) % 900}" cy="{8 + (i * 37) % 58}" r="{1 + i % 2 * .5}" fill="#fff" opacity=".7"/>' for i in range(22))
    rotor = lambda x: f'<path d="M{x} -9v-9" stroke="#16264a" stroke-width="4"/><ellipse class="s" cx="{x}" cy="-19" rx="25" ry="3" fill="#16264a"/>'
    body = f'''<defs><linearGradient id="k" x2="0" y2="1"><stop stop-color="#102a6b"/><stop offset=".55" stop-color="#3b86e0"/><stop offset="1" stop-color="#c4e8ff"/></linearGradient></defs>
<rect width="900" height="420" fill="url(#k)"/>{stars}
<g class="c1" opacity=".9"><g transform="translate(330 262)">{cloud}</g><g transform="translate(20 236) scale(.7)">{cloud}</g></g>
<g class="c2" opacity=".75"><g transform="translate(560 300) scale(1.2)">{cloud}</g></g>
<path d="M0 345Q150 300 330 338T650 330T900 322V420H0z" fill="#2c9a74"/>
<g transform="translate(800 0)"><path d="M-46 352V214M-46 232h22M-46 268h22M-46 304h22" stroke="#16264a" stroke-width="6"/>
<g class="r"><path class="f" d="M-13 31Q-16 60 0 92Q16 60 13 31z" fill="#ffc933"/><path class="f" d="M-7 31Q-8 48 0 66Q8 48 7 31z" fill="#fff"/>
<path d="M-18 4L-38 42L-18 34zM18 4L38 42L18 34z" fill="#f0433a"/><path d="M0-66C22-44 25-8 19 34H-19C-25-8-22-44 0-66z" fill="#fff"/><path d="M0-66C12-54 18-41 20-26H-20C-18-41-12-54 0-66z" fill="#f0433a"/>
<circle cy="-4" r="10" fill="#3b86e0" stroke="#16264a" stroke-width="4"/></g>
<g class="m" fill="#fff"><circle cx="-34" cy="350" r="20"/><circle cx="-8" cy="342" r="24"/><circle cx="22" cy="348" r="22"/><circle cx="50" cy="354" r="15"/></g></g>
<path d="M0 372Q200 340 430 366T900 350V420H0z" fill="#14533f"/>
<g class="b"><path d="M522 128L574 118" stroke="#16264a" stroke-width="2.5"/>
<path d="M{wave(-45, xs)} L{wave(45, reversed(xs))} L88,{128 + 7 * math.sin(28 / 74):.1f}z" fill="#fff"/>
<path id="n" d="M{wave(20, xs)}" fill="none"/><text font-size="56" font-weight="800" style="fill:#16264a" letter-spacing="-1"><textPath href="#n" startOffset="51%" text-anchor="middle">Tarqul Alam Opi</textPath></text>
<g transform="translate(646 124)"><path d="M-70-6L-86-42H-62L-40-16z" fill="#f0433a"/><path d="M-4-20Q8-44 32-38L46-16z" fill="#bfe4ff" stroke="#16264a" stroke-width="3"/>
<path d="M-74-8C-40-22 20-28 54-18Q70-10 68 3Q64 19 42 21H-16C-44 17-64 6-74-8z" fill="#ffc933"/><path d="M-62 1C-20-3 30-4 68-1Q68 8 64 12H-38Q-52 8-62 1z" fill="#f0433a"/>
<rect x="-20" y="4" width="58" height="11" rx="5.5" fill="#16264a"/><path d="M22 20L28 34" stroke="#16264a" stroke-width="4"/><circle cx="29" cy="38" r="8" fill="#16264a"/>
<ellipse class="p" cx="73" cy="1" rx="3.5" ry="31" fill="#16264a"/><circle cx="71" cy="1" r="6" fill="#fff"/></g></g>
<g class="d">{rotor(-46)}{rotor(46)}<path d="M-46-7H46" stroke="#16264a" stroke-width="6" stroke-linecap="round"/><rect x="-25" y="-15" width="50" height="24" rx="10" fill="#fff"/><circle cx="13" cy="-3" r="5.5" fill="#f0433a"/>
<path d="M-14 9L-17 27M14 9L17 27" stroke="#16264a" stroke-width="2"/><rect x="-22" y="27" width="44" height="31" rx="3" fill="#ffc933"/><path d="M0 27v31" stroke="#f0433a" stroke-width="7"/></g>'''
    body += text(40, 402, "AI engineer. LLM apps, RAG systems and automation that ships.", 20, 600)
    return svg(420, "Tarqul Alam Opi, AI engineer. LLM apps, RAG systems and automation that ships.", body, '''
.b{animation:b 5s ease-in-out infinite alternate}@keyframes b{from{transform:translateY(-5px)}to{transform:translateY(7px)}}
.d{transform:translate(205px,258px);animation:d 9s ease-in-out infinite alternate}@keyframes d{from{transform:translate(120px,268px)}50%{transform:translate(230px,240px)}to{transform:translate(330px,264px)}}
.r{transform:translateY(238px);animation:r 9s infinite}@keyframes r{0%,18%{transform:translateY(312px);animation-timing-function:ease-in}80%,100%{transform:translateY(-130px)}}
.m{opacity:0;animation:m 9s infinite}@keyframes m{0%,8%{opacity:0}18%,34%{opacity:.95}58%,100%{opacity:0}}
.p,.s,.f{transform-box:fill-box;transform-origin:center;animation:p .14s linear infinite alternate}.s{animation-name:s}.f{transform-origin:top;animation-name:f}
@keyframes p{to{transform:scaleY(.25)}}@keyframes s{to{transform:scaleX(.35)}}@keyframes f{to{transform:scaleY(.8)}}
.c1{animation:c 16s ease-in-out infinite alternate}.c2{animation:c 24s ease-in-out infinite alternate-reverse}@keyframes c{from{transform:translateX(-24px)}to{transform:translateX(34px)}}''')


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
    for name, content in {"hero": hero(), "impact": impact(), "activity": activity(data)}.items():
        (OUT / f"{name}.svg").write_text(content, encoding="utf-8")

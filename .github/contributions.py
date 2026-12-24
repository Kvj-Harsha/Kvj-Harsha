"""Real contributions behind glass. Each weekday drifts around
the ring a whole number of laps, so the field dissolves, then returns exactly."""
import json, os, urllib.request
from datetime import date, timedelta
from html import escape
from pathlib import Path

USER = "Kvj-Harsha"
WEEKS, PITCH = 53, 16
BANDS = [0, 1, 2, 0, 1]                       # years ago, top to bottom
YEARS = max(BANDS) + 1
W, H = WEEKS * PITCH, len(BANDS) * 7 * PITCH
SECONDS, HOLD = 64, 10                        # loop length, % at rest
PX, PY, PW, PH = 72, 40, W - 144, H - 80      # glass panel
LEVEL = {"NONE": .07, "FIRST_QUARTILE": .3, "SECOND_QUARTILE": .5,
         "THIRD_QUARTILE": .74, "FOURTH_QUARTILE": 1}
THEMES = {
    "dark": dict(ink="#e6e4df", glass="#0d1117", tint=.4, edge="#ffffff", rim=.22, soft=.62),
    "light": dict(ink="#1c1b19", glass="#ffffff", tint=.45, edge="#1c1b19", rim=.16, soft=.68),
}
NAME, BIO = "Harsha", "Applied AI/ML, IIIT Raichur"
PROJECTS = [
    ("open source", [("neuro-san", "Cognizant AI Lab agent framework. 3 merged"),
                     ("iiitr.ac.in", "institute sites. 80+ merged, private repos")]),
    ("ai", [("sentinel", "incident-triage agents that refuse to guess"),
            ("adaptive pipeline", "kafka + spark, scaled by verified agents"),
            ("radar", "what hard thresholds cost. SERI 2026 poster"),
            ("cleavagegnn", "peptide fragmentation, bond by bond"),
            ("ghost", "victorian prose or AI imitation")]),
    ("utility", [("pergx", "parallel regex search in C++, from perg"),
                 ("mapx", "coordinates to places, with CSV import"),
                 ("synk", "class timetables and exams on your phone")]),
    ("web", [("resorcex", "file sharing with short links and passwords"),
             ("studentsphere", "student portal, built with a team"),
             ("taskex", "shared tasks in real time. in progress")]),
]


def fetch(first, today):
    """Level for every day, one aliased query per year."""
    parts, start = [], first
    while start <= today:
        end = min(start + timedelta(days=364), today)
        parts.append(f'y{len(parts)}:contributionsCollection(from:"{start}T00:00:00Z",to:"{end}T23:59:59Z")'
                     "{contributionCalendar{weeks{contributionDays{date contributionLevel}}}}")
        start = end + timedelta(days=1)
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": f'{{user(login:"{USER}"){{{" ".join(parts)}}}}}'}).encode(),
        {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    if data.get("errors"):
        raise SystemExit(data["errors"])
    return {d["date"]: d["contributionLevel"] for y in data["data"]["user"].values()
            for w in y["contributionCalendar"]["weeks"] for d in w["contributionDays"]}


def field(levels, first, today):
    defs, rows = [], []
    for band, ago in enumerate(BANDS):
        for day in range(7):
            y, marks = (band * 7 + day) * PITCH, {}
            for x in range(WEEKS):
                d = first + timedelta(weeks=(YEARS - 1 - ago) * WEEKS + x, days=day)
                if d <= today:
                    marks.setdefault(levels.get(str(d), "NONE"), []).append(f"M{x * PITCH + 4} {y + 4}h8v8h-8z")
            key = f"{band}{day}"
            back = ago in BANDS[:band]             # a repeated year drifts the other way
            lane = 6 - day if back else day
            laps = lane - 3
            defs.append(f'<g id="d{key}">' + "".join(
                f'<path opacity="{LEVEL[k]}" d="{"".join(v)}"/>' for k, v in marks.items()) + "</g>")
            sign = -1 if laps > 0 else 1
            rows.append(f'<g class="r{lane}">' + "".join(
                f'<use href="#d{key}" x="{sign * i * W}"/>' for i in range(abs(laps) + 1)) + "</g>")
    return "".join(defs), "".join(rows)


def words(t):
    x, y = PX + 36, PY + 55
    out = [f'<text x="{x}" y="{y}" class="n">{escape(NAME)}</text>',
           f'<text x="{x}" y="{y + 25}" class="b">{escape(BIO)}</text>']
    y += 70
    for group, items in PROJECTS:
        out.append(f'<text x="{x}" y="{y}" class="q">{escape(group)}</text>')
        for name, what in items:
            out.append(f'<text x="{x + 118}" y="{y}" class="p">{escape(name)}</text>'
                       f'<text x="{x + 278}" y="{y}" class="w">{escape(what)}</text>')
            y += 22
        y += 14
    return "".join(out)


def svg(defs, rows, t):
    css = "".join(
        f".r{d}{{animation:k{d} {SECONDS}s cubic-bezier(.45,0,.55,1) infinite}}"
        f"@keyframes k{d}{{0%,{HOLD}%{{transform:translateX(0)}}100%{{transform:translateX({(d - 3) * W}px)}}}}"
        for d in range(7) if d != 3)
    ink, panel = t["ink"], f'x="{PX}" y="{PY}" width="{PW}" height="{PH}" rx="18"'
    cells = f'fill="{ink}" stroke="{ink}" stroke-width="4" stroke-linejoin="round"'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(NAME)}. {escape(BIO)}">
<style>{css}text{{fill:{ink};font:13px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}.n{{font:600 24px -apple-system,"Segoe UI",Helvetica,Arial,sans-serif}}.b{{font:15px -apple-system,"Segoe UI",Helvetica,Arial,sans-serif;opacity:.8}}.q{{opacity:{t["soft"]}}}.p{{font-weight:600}}.w{{opacity:.84}}@media(prefers-reduced-motion:reduce){{g{{animation:none!important}}}}</style>
<defs>{defs}<clipPath id="o"><rect width="{W}" height="{H}" rx="12"/></clipPath><clipPath id="c"><rect {panel}/></clipPath>
<filter id="f" filterUnits="userSpaceOnUse" x="{PX - 24}" y="{PY - 24}" width="{PW + 48}" height="{PH + 48}"><feGaussianBlur stdDeviation="7"/></filter>
<linearGradient id="e" x2=".6" y2="1"><stop stop-color="{t["edge"]}" stop-opacity="{t["rim"] * 1.8:.2f}"/><stop offset=".5" stop-color="{t["edge"]}" stop-opacity="{t["rim"] * .5:.2f}"/><stop offset="1" stop-color="{t["edge"]}" stop-opacity="{t["rim"]}"/></linearGradient></defs>
<g clip-path="url(#o)" {cells}>{rows}</g>
<rect {panel} fill="{t["glass"]}"/>
<g clip-path="url(#c)"><g filter="url(#f)" {cells}>{rows}</g></g>
<rect {panel} fill="{t["glass"]}" fill-opacity="{t["tint"]}" stroke="url(#e)"/>
{words(t)}
</svg>
'''


if __name__ == "__main__":
    today = date.today()
    sunday = today - timedelta(days=(today.weekday() + 1) % 7)
    first = sunday - timedelta(weeks=YEARS * WEEKS - 1)
    levels = fetch(first, today)
    defs, rows = field(levels, first, today)
    out = Path(__file__).parent.parent / "assets"
    out.mkdir(exist_ok=True)
    for name, theme in THEMES.items():
        (out / f"card-{name}.svg").write_text(svg(defs, rows, theme), encoding="utf-8")
    active = sum(v != "NONE" for v in levels.values())
    print(f"{first} to {today}: {active} active days")

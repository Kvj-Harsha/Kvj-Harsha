"""Real contributions behind glass. Each weekday drifts around
the ring a whole number of laps, so the field dissolves, then returns exactly."""
import json, os, urllib.request
from datetime import date, timedelta
from html import escape
from pathlib import Path

USER = "Kvj-Harsha"
WEEKS, PITCH = 53, 16
BANDS = [0, 1, 2, 0, 1, 2, 0]                 # years ago, top to bottom
YEARS = max(BANDS) + 1
W, H = WEEKS * PITCH, len(BANDS) * 7 * PITCH
SECONDS, HOLD = 64, 10                        # loop length, % at rest
PX, PY, PW, PH = 48, 40, W - 96, H - 80       # glass panel
LEVEL = {"NONE": .07, "FIRST_QUARTILE": .3, "SECOND_QUARTILE": .5,
         "THIRD_QUARTILE": .74, "FOURTH_QUARTILE": 1}
THEMES = {
    "dark": dict(ink="#e6e4df", glass="#0d1117", tint=.4, edge="#ffffff", rim=.22, soft=.62),
    "light": dict(ink="#1c1b19", glass="#ffffff", tint=.45, edge="#1c1b19", rim=.16, soft=.68),
}
NAME, BIO = "Harsha", "Applied AI/ML, IIIT Raichur"
GH = "https://github.com/"
ME = GH + USER + "/"
MERGED = GH + "search?type=pullrequests&q=is%3Amerged+author%3A" + USER + "+repo%3Acognizant-ai-lab%2F"
# (name, link, award, description)
PROJECTS = [
    ("open source", [
        ("neuro-san", MERGED + "neuro-san", "", "Cognizant AI Lab agent framework. 2 merged"),
        ("neuro-san studio", MERGED + "neuro-san-studio", "", "the playground for its agents. 1 merged"),
        ("IIIT Raichur sites", "https://iiitr.ac.in", "", "80+ merged pull requests, private repos")]),
    ("ai agents", [
        ("Sentinel", ME + "sentinel-agent", "Cognizant Hackathon winner.", "incident triage"),
        ("Adaptive Data Pipeline", ME + "self-adaptive-data-pipeline", "", "Kafka and Spark, scaled by verified agents"),
        ("Clinical Decision Support", ME + "agentic-clinical-DSS", "", "evidence-backed summaries for clinicians"),
        ("Sahakathanam", ME + "Sahakathanam", "", "shared storytelling in Indian languages")]),
    ("ml research", [
        ("Weak Targets in Radar", ME + "radar-weak-target-loss", "", "what hard thresholds miss. SERI 2026 poster"),
        ("Peptide Cleavage GNN", ME + "ms2-peptide-fragmentation-using-GNN", "", "how peptides break, predicted bond by bond"),
        ("CLIP Image-Text Search", ME + "mmrcs-mml-iiith", "", "find images by words, and words by image"),
        ("Underwater Vision", ME + "Hybrid-DIP-ViT-Underwater-Segmentation", "", "segmenting murky images with a light ViT")]),
    ("data", [
        ("Earthquake Pipeline", ME + "earthquakepipeline", "", "Azure, Databricks, Synapse and Power BI"),
        ("Azure Retail Data", ME + "AZdb_big-data-azure-e2e", "", "customer and order data for Databricks")]),
    ("utility", [
        ("pergx Code Search", ME + "pergx", "", "parallel regex search in C++, from perg"),
        ("Mapx Locator", ME + "Mapx", "", "coordinates to places, with CSV import"),
        ("Synk Timetable", ME + "synk", "", "classes and exams on your phone")]),
    ("web", [
        ("eDeepNA", ME + "eDeepNA", "Smart India Hackathon finalist.", "deep-sea eDNA"),
        ("EcoCarb", ME + "ecocarb", "National hackathon special mention.", "car CO2"),
        ("ResorceX File Sharing", ME + "ResorceX", "", "short links and password locks"),
        ("StudentSphere Portal", ME + "studentsphere", "", "campus life in one place, built with a team"),
        ("Taskex", ME + "taskex", "", "shared tasks in real time. in progress")]),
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
            back = BANDS[:band].count(ago) % 2    # a repeated year drifts the other way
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
        for name, _, award, what in items:
            out.append(f'<text x="{x + 118}" y="{y}" class="p">{escape(name)}</text>'
                       f'<text x="{x + 312}" y="{y}" class="w">'
                       + (f'<tspan class="a">{escape(award)}</tspan> ' if award else "") + f"{escape(what)}</text>")
            y += 22
        y += 14
    return "".join(out)


def links():
    """The same list as real links, for the README."""
    lines = []
    for group, items in PROJECTS:
        lines += ["", group]
        for name, url, award, what in items:
            text = f"<b>{escape(award)}</b> {escape(what)}" if award else escape(what)
            lines.append(f'<a href="{escape(url)}">{escape(name)}</a>{" " * (27 - len(name))}{text}')
    return "<pre>\n" + "\n".join(lines[1:]) + "\n</pre>"


def svg(defs, rows, t):
    css = "".join(
        f".r{d}{{animation:k{d} {SECONDS}s cubic-bezier(.45,0,.55,1) infinite}}"
        f"@keyframes k{d}{{0%,{HOLD}%{{transform:translateX(0)}}100%{{transform:translateX({(d - 3) * W}px)}}}}"
        for d in range(7) if d != 3)
    ink, panel = t["ink"], f'x="{PX}" y="{PY}" width="{PW}" height="{PH}" rx="18"'
    cells = f'fill="{ink}" stroke="{ink}" stroke-width="4" stroke-linejoin="round"'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(NAME)}. {escape(BIO)}">
<style>{css}text{{fill:{ink};font:13px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}.n{{font:600 24px -apple-system,"Segoe UI",Helvetica,Arial,sans-serif}}.b{{font:15px -apple-system,"Segoe UI",Helvetica,Arial,sans-serif;opacity:.8}}.q{{opacity:{t["soft"]}}}.p{{font-weight:600}}.w{{fill-opacity:.8}}.a{{fill-opacity:1;font-weight:600}}@media(prefers-reduced-motion:reduce){{g{{animation:none!important}}}}</style>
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
    root = Path(__file__).parent.parent
    out = root / "assets"
    out.mkdir(exist_ok=True)
    for name, theme in THEMES.items():
        (out / f"card-{name}.svg").write_bytes(svg(defs, rows, theme).encode())
    readme = (root / "README.md").read_text(encoding="utf-8")
    head, tail = readme[:readme.index("<pre>")], readme[readme.index("</pre>") + 6:]
    (root / "README.md").write_bytes((head + links() + tail).encode())
    active = sum(v != "NONE" for v in levels.values())
    print(f"{first} to {today}: {active} active days")

"""Draws dark.svg and light.svg: ASCII portrait, chat, and the live contribution graph."""
import json, os, urllib.request
from html import escape

USER = "adityashelke04"
CHAT = [
    ("them", "Who is behind this?"), ("me", "Aditya Shelke. Remember the name."),
    ("them", "What do you bring?"), ("me", "Python, SQL, APIs. And the answer."),
    ("them", "Who answers when it breaks?"), ("me", "I do. The team takes the credit."),
    ("them", "When is it finished?"), ("me", "When you stop noticing it."),
]
THEMES = {
    "dark": dict(bg="#151b23", ink="#f0f6fc", mut="#9198a1", line="#3d444d", them="#3d444d", me="#6b2a10", hot="#ff8a5c",
                 cells=["#212830", "#033a16", "#196c2e", "#2ea043", "#56d364"]),
    "light": dict(bg="#f6f8fa", ink="#1f2328", mut="#59636e", line="#d1d9e0", them="#dfe5eb", me="#ffd9c9", hot="#b93600",
                  cells=["#e4e8ec", "#aceebb", "#4ac26b", "#2da44e", "#116329"]),
}
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
W, PAD = 640, 24


def calendar():
    query = '{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{weekday contributionLevel}}}}}}' % USER
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query}).encode(),
                                 {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def draw(theme, portrait, cal):
    t, out = THEMES[theme], []
    for i, row in enumerate(portrait):
        out.append(f'<text class="a" x="{PAD}" y="{40 + i * 9.6:.1f}" textLength="202">{escape(row.ljust(42))}</text>')
    for i, (who, words) in enumerate(CHAT):
        words += "  ✓✓" if who == "me" else ""
        w, y = len(words) * 6.9 + 28, 24 + i * 34
        x = W - PAD - w if who == "me" else 252
        out.append(f'<g class="b" style="animation-delay:{i * .55:.2f}s"><rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="29" rx="13" fill="{t[who]}"/>'
                   f'<text x="{x + w / 2:.0f}" y="{y + 20}" text-anchor="middle">{escape(words)}</text></g>')
    out.append(f'<path d="M{PAD} 308H{W - PAD}" stroke="{t["line"]}"/>'
               f'<text class="m" x="{PAD}" y="331">sent → delivered → <tspan fill="{t["hot"]}" font-weight="700">read by you, just now</tspan></text>'
               f'<text x="{PAD}" y="369" style="font-weight:700">{cal["totalContributions"]:,} contributions delivered in the last year</text>')
    step = (W - 2 * PAD) / len(cal["weeks"])
    for x, week in enumerate(cal["weeks"]):
        for day in week["contributionDays"]:
            out.append(f'<rect x="{PAD + x * step:.1f}" y="{384 + day["weekday"] * step:.1f}" width="{step - 2.4:.1f}" height="{step - 2.4:.1f}" rx="2" fill="{t["cells"][LEVELS.index(day["contributionLevel"])]}"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 484" width="{W}" height="484">
<style>text{{font:15px -apple-system,"Segoe UI",Helvetica,Arial,sans-serif;fill:{t["ink"]};white-space:pre}}
.a{{font:700 8px ui-monospace,Consolas,"DejaVu Sans Mono",monospace}}.m{{font:13px ui-monospace,Consolas,"DejaVu Sans Mono",monospace;fill:{t["mut"]}}}
.b{{animation:in .35s ease-out backwards}}@keyframes in{{from{{opacity:0;transform:translateY(6px)}}}}
@media(prefers-reduced-motion:reduce){{.b{{animation:none}}}}</style>
<rect width="{W}" height="484" rx="10" fill="{t["bg"]}"/>
{chr(10).join(out)}
</svg>
'''


if __name__ == "__main__":
    cal = calendar()
    for theme in THEMES:
        with open(f"portrait-{theme}.txt", encoding="utf-8") as f:
            svg = draw(theme, f.read().splitlines(), cal)
        with open(f"{theme}.svg", "w", encoding="utf-8", newline="\n") as f:
            f.write(svg)

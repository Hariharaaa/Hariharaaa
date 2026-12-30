"""Fills the generated sections of README.md from data/. Run: python3 scripts/build_readme.py

Only the text between <!-- name:start --> and <!-- name:end --> is replaced. Everything else is yours to edit by hand.
"""
import json
import re
import sys
from html import escape
from pathlib import Path

import draw_inventions as inventions
import draw_resume as resume
import draw_stack as stack
from draw_activity import day, stamp, words

ROOT = Path(__file__).parent.parent
PROJECTS = json.loads((ROOT / "data/projects.json").read_text())
EVENTS = json.loads((ROOT / "data/achievements.json").read_text())
PROFILE = "https://github.com/Hariharaaa"
SITE = "https://hariharaaa.github.io/Hariharaaa/"
PDF = "assets/resume/Harihara-Srinivas-T-Resume.pdf"
STOPS = 8  # sections with a mark on the rack that runs under every heading. The second one is the vault, which has a film for a heading
HEADINGS = {  # which mark, the title and one line under it
    "gallery": (0, "The Invention Gallery", "Seven machines. Each one shows what its project does."),
    "diagnostics": (2, "WHAT HAPPENS IF SOMETHING GOES WRONG?", "Five hard questions, and the code that answers them."),
    "engraver": (3, "The Contribution Machine", "Twelve months on GitHub, engraved day by day."),
    "assembly": (4, "The Exploded Assembly", "What I build with, layer by layer."),
    "trophies": (5, "The Trophy Workshop", "Five results, each under its own name."),
    "blueprint": (6, "The Engineering Blueprint", "Where I've worked, what I study and what I've built."),
    "final": (7, "The Final Assembly", "Everything is in place. One card left to hand over."),
}

# (file, icon, word, small line above it, address)
LINKEDIN = ("linkedin", "in", "LinkedIn", "", "https://www.linkedin.com/in/harihara-srinivas-05798b333/")
EMAIL = ("email", "mail", "Email", "", "mailto:harihara0328@gmail.com")
PORTFOLIO = ("portfolio", "window", "Portfolio", "", "https://pre-portfolio-plum.vercel.app/")
ROWS = {
    "about": (LINKEDIN, EMAIL, ("resume", "file", "Resume", "", "#user-content-resume"), ("projects", "gear", "Projects", "", "#user-content-projects"), PORTFOLIO),
    "resume": (("view-resume", "file", "View Resume", "", PDF), ("download-resume", "down", "Download", "Resume PDF", f"{PROFILE}/Hariharaaa/raw/main/{PDF}")),
    "contact": (LINKEDIN, EMAIL, ("github", "code", "GitHub", "", PROFILE), PORTFOLIO, ("interactive", "globe", "Portfolio", "Interactive", SITE)),
}
BESIDE = ' width="94%" align="middle"'  # leaves room for the triangle
CODE = f"{PROFILE}/%s/blob/%s/%s"
PROOF = {  # where to check each answer in the diagnostics. Pinned to a commit, so the lines stay where they are
    "vantage": (("The score", CODE % ("Vantage", "66f7e2594eea15df910206b163483420f87467ba", "lib/analytics/health-score.ts")), ("What Gemini is told", CODE % ("Vantage", "66f7e2594eea15df910206b163483420f87467ba", "lib/ai/narrative-prompt.ts#L11-L12"))),
    "levee": (("The five rules", CODE % ("LEVee", "ad90ae56d1d8da2ec1fb838f5568065651bf4c15", "backend/policy/src/rules.ts#L1-L23")), ("The test", CODE % ("LEVee", "ad90ae56d1d8da2ec1fb838f5568065651bf4c15", "backend/agents/tests/concierge.test.ts"))),
    "dusk": (("What goes on the chain", CODE % ("DUSK", "b56e99e7ec5a60ed4772fc1c1138604d56befd4d", "midnight/contract/src/dusk.compact#L33-L38")), ("How a result is checked", CODE % ("DUSK", "b56e99e7ec5a60ed4772fc1c1138604d56befd4d", "midnight/contract/src/dusk.compact#L83-L90"))),
    "kavrix": (("The test", CODE % ("Kavrix", "69a093bddc286d90e90ef024aa864a167e42d02d", "ai/face/tests/test_privacy.py#L109-L123")),),
    "finotch": (("Finotch's privacy page", "https://finotch.vercel.app/privacy.html"),),
}


def slug(m, word):
    return f'{m["id"]}-{word.lower().replace(" ", "-")}'


def row(m):
    return [(slug(m, word), icon, word, "" if word.split()[-1] == m["name"] else m["name"], url) for icon, word, url in m["buttons"]]


def width(count):
    return 165 if count > 4 else 207  # pixels, so a row of five or of four fits the page on a desktop


def keys():
    """Every button once: (file, width, icon, word, small line)."""
    seen = {}
    for buttons in [*ROWS.values(), *(row(m) for m in inventions.MISSIONS)]:
        for file, icon, word, over, _ in buttons:
            seen.setdefault(file, (file, width(len(buttons)), icon, word, over))
    return list(seen.values())


def picture(name, alt, size=' width="100%"', phone=True):
    """Dark and light, and both again for phones. Those also go to tablets, where GitHub's sidebar leaves the README a narrow column."""
    small, light = "(max-width: 1011px)", "(prefers-color-scheme: light)"
    kinds = ((f"{small} and {light}", "-mobile-light"), (small, "-mobile"), (light, "-light")) if phone else ((light, "-light"),)
    sources = "".join(f'<source media="{media}" srcset="assets/{name}{end}.svg">' for media, end in kinds)
    return f'<picture>{sources}<img src="assets/{name}.svg"{size} alt="{escape(alt)}"></picture>'


def panel(name, alt, url=""):
    inside = picture(name, alt)
    return f'<p align="center">{f"<a href={chr(34)}{url}{chr(34)}>{inside}</a>" if url else inside}</p>\n'


def buttons(items):
    """The spaces between them let a phone break the row."""
    return '<p align="center">\n' + "\n".join(f'<a href="{url}">{picture("buttons/" + file, f"{over} {word}".strip(), "")}</a>' for file, _, word, over, url in items) + "\n</p>\n"


def begin(name):
    _, title, line = HEADINGS[name]
    return "<br>\n\n" + panel(f"headings/{name}", f"{title.rstrip('?').capitalize() + '?' if title.isupper() else title + '.'} {line}")


def cards(group):
    """Wide cards stand alone. Half cards go two by two, and their buttons follow, each with its project's name on it."""
    out, pair = [], []
    for m in (m for m in inventions.MISSIONS if m["group"] == group):
        if m["shape"] == "half":
            pair.append(m)
            if len(pair) < 2:
                continue
            shown, pair = pair, []
            images = [picture(f'cards/{x["id"]}', inventions.words_for(x), "", False) for x in shown]
            out.append('<p align="center">\n' + "\n".join(f'<a href="{x["buttons"][0][2]}">{image}</a>' if x["buttons"] else image for x, image in zip(shown, images)) + "\n</p>\n")
            rows = [row(x) for x in shown if x["buttons"]]
            out += map(buttons, [sum(rows, [])] if sum(map(len, rows)) < 5 else rows)
        else:
            out.append(panel(f'cards/{m["id"]}', inventions.words_for(m), m["buttons"][0][2]) + "\n" + buttons(row(m)))
    if pair:
        raise ValueError(f"{pair[0]['name']} has no neighbour. Half cards come in twos")
    return "\n".join(out)


def drawer(name, hint, rows):
    """One project's file: a table with the facts that exist, and nothing for those that don't."""
    (a, b), *rest = [(k, v) for k, v in rows if v]
    return f"<details>\n<summary><b>{name}</b>{hint}</summary>\n\n| {a} | {b} |\n| :--- | :--- |\n" + "".join(f"| **{k}** | {v} |\n" for k, v in rest) + "\n</details>\n"


def archive():
    """Every project as text: the problem, how it was built, what came of it, who made it and the links."""
    studies = {p["id"] for p in PROJECTS["featured"]}
    known = {m["name"] for m in inventions.MISSIONS}
    rest = [p for p in PROJECTS["more"] if p["name"] not in known]
    out = ""
    for m in inventions.MISSIONS:
        opens = [f"[{word}]({url})" for _, word, url in m["buttons"]] + ([f"[How it works]({SITE}#{m['id']})"] if m["id"] in studies else [])
        out += drawer(m["name"], f": {m['line'][0].lower() + m['line'][1:] if m['line'].split()[0] not in ('AI',) else m['line']}".rstrip("."),
                      (("Problem", m["problem"]), ("Implementation", m["built"]), ("Outcome", m["result"]), ("Built with", ", ".join(m["stack"])), ("Team", m["team"]), ("Open", " · ".join(opens) or "No public link yet")))
    out += "\n<br>\n\n**More from the same workshop**\n\n"
    for p in rest:
        opens = [f"[{'Source Code' if 'github.com' in p['url'] else 'Website'}]({p['url']})"] if "url" in p else []
        out += drawer(p["name"], f", {p['category'].lower() if p['category'] != 'Web3 and games' else p['category']}",
                      (("What it does", p["text"][0].upper() + p["text"][1:]), ("Outcome", p.get("result")), ("Built with", ", ".join(p["stack"])), ("Status", p.get("note")), ("Open", " · ".join(opens + [f"[{a}]({b})" for a, b in p["links"]]))))
    title, line = inventions.ARCHIVE
    return f'<details>\n<summary>{picture("archive", f"{title}. {line}", BESIDE)}</summary>\n<br>\n\n{out}\n</details>\n'


def events():
    """The dates behind the trophies, and the hackathons that brought none."""
    rows = "".join(f'| {e["date"]} | {e["event"]} | {e["host"]} | {e["status"]} | [{e["project"]}]({e["link"]}) |\n' for e in EVENTS)
    return f"<details>\n<summary><b>The dates, and the projects behind them</b></summary>\n\n| When | Event | Where | Result | Project |\n| :--- | :--- | :--- | :--- | :--- |\n{rows}\n</details>\n"


def diagnostics():
    out = begin("diagnostics") + "\n" + panel("console", inventions.CONTROL)
    for name, project, ask, short, long, _ in inventions.ASKS:
        proof = " · ".join(f'<a href="{url}">{word}</a>' for word, url in PROOF[name])
        out += (f'\n<details>\n<summary>{picture(f"tests/{name}-question", f"{project}: {ask}", BESIDE)}</summary>\n'
                f'<p align="center">{picture(f"tests/{name}-answer", f"{short} {long}")}</p>\n<p align="center">Check it: {proof}</p>\n</details>\n')
    return out


def link(url, label):
    """For text that comes from GitHub: escaped, and it can only ever point at my own GitHub pages."""
    if not url.startswith(PROFILE + "/"):
        raise ValueError(f"unexpected address in the activity data: {url[:80]}")
    return f'<a href="{escape(url)}">{escape(label if len(label) < 90 else label[:88].rstrip() + "…")}</a>'


def activity(data):
    """Only what GitHub reported. A list with nothing in it is left out, heading and all."""
    repo = lambda name: link(f"{PROFILE}/{name}", name)
    out = [panel("generated/engraver", words(data)).strip()]
    if data["commits"]:
        out.append("<details>\n<summary><b>Open the latest public commits</b></summary>\n<ul>\n" + "".join(f'<li>{day(c["date"])}, {repo(c["repo"])}: {link(c["url"], c["message"])}</li>\n' for c in data["commits"]) + "</ul>\n</details>")
    if data["releases"]:
        out.append("<b>Latest releases</b><br>" + "<br>".join(f'{link(r["url"], r["tag"])}, {repo(r["repo"])}, {day(r["date"], True)}' for r in data["releases"]))
    return "\n\n".join(out + [f'<p align="center"><sub>Last synced {stamp(data)}. Checked every hour and saved when something changes, or once a day when nothing does. This is a record of past work, not a sign that I\'m online.</sub></p>\n'])


def fill(readme, data=None):
    data = data or json.loads((ROOT / "data/activity.json").read_text())
    said = " ".join(f"{who}: {words}" for who, words in inventions.TALK)
    title, line = inventions.VAULT
    sections = {
        "hero": panel("hero", inventions.HERO, SITE),
        "about": panel("about", inventions.ABOUT_WORDS) + "\n" + buttons(ROWS["about"]),
        "projects": begin("gallery") + "\n" + cards("mission"),
        "blockchain": "<br>\n\n" + panel("vault", f"{title}. {line}") + "\n" + cards("chain"),
        "archive": "<br>\n\n" + archive(),
        "diagnostics": diagnostics(),
        "activity": begin("engraver") + "\n" + activity(data),
        "stack": begin("assembly") + "\n" + panel("stack", stack.words()),
        "trophies": begin("trophies") + "\n" + panel("trophies", resume.trophy_words()) + "\n" + events(),
        "resume": begin("blueprint") + "\n" + panel("resume", resume.words(), PDF) + "\n" + buttons(ROWS["resume"]),
        "closing": begin("final") + "\n" + panel("closing", f"{inventions.CARD} {said}") + "\n" + buttons(ROWS["contact"]),
    }
    for name, body in sections.items():
        pattern = re.compile(rf"(<!-- {name}:start -->\n).*?(<!-- {name}:end -->)", re.S)
        readme, hits = pattern.subn(lambda m: m[1] + body + m[2], readme)
        if hits != 1:
            sys.exit(f"README.md needs exactly one {name}:start and {name}:end pair, found {hits}. Nothing was written.")
    return readme


if __name__ == "__main__":
    path = ROOT / "README.md"
    old = path.read_text()
    new = fill(old)
    if "--check" in sys.argv:
        sys.exit("README.md is out of date. Run python3 scripts/build_readme.py" if new != old else 0)
    path.write_text(new)

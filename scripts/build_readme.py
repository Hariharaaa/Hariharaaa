"""Fills the generated sections of README.md from data/. Run: python3 scripts/build_readme.py

Only the text between <!-- name:start --> and <!-- name:end --> is replaced. Everything else is yours to edit by hand.
"""
import json
import re
import sys
from html import escape
from pathlib import Path

from draw_activity import day, stamp, words
from draw_brand import HERO, principles_words, toolkit_words
from draw_posters import AWARD_WORDS, CLOSING, COMPACT_WORDS
from draw_timeline import summary

ROOT = Path(__file__).parent.parent
PROJECTS = json.loads((ROOT / "data/projects.json").read_text())
PROFILE = "https://github.com/Hariharaaa"
POSTERS = ("vantage", "yonder", "levee")  # one picture each; the rest share one
SITE = "https://hariharaaa.github.io/Hariharaaa/"


CUTS = (("(min-width: 1100px) and ", ""), ("", "-mobile"))


def picture(src, alt, mobile=True, kind="webp", moves=False):
    """Desktop sources come first: GitHub drops the width condition when a visitor forces a theme.

    With `moves`, the animated version comes before the still one, and only for visitors who haven't asked for less motion.
    """
    rows = [(f"{motion}{wide}(prefers-color-scheme: {theme})", f"assets/{src}{cut}-{theme}{film}.{kind}")
            for motion, film in ([("(prefers-reduced-motion: no-preference) and ", "-motion")] if moves else []) + [("", "")]
            for wide, cut in (CUTS if mobile else (("", ""),)) for theme in ("dark", "light")]
    sources = "".join(f'  <source media="{media}" srcset="{file}">\n' for media, file in rows)
    return f'<picture>\n{sources}  <img src="assets/{src}-dark.{kind}" width="100%" alt="{escape(alt)}">\n</picture>'


def plain(src, alt, kind="svg", **more):
    return f"<p>{picture(src, alt, kind=kind, **more)}</p>\n"


def mermaid(flow):
    """The same diagram the companion site draws. Top to bottom, so it stays readable on a phone."""
    out = ["```mermaid", "flowchart TB"]
    for node in flow["nodes"]:
        left, right = ("{{", "}}") if node.get("hub") else ("[", "]")
        out.append(f'    {node["id"]}{left}"{node["label"].replace(chr(10), "<br/>")}"{right}')
    for a, b, *text in flow["edges"]:
        out.append(f"    {a} -->" + (f'|"{text[0]}"|' if text else "") + f" {b}")
    return "\n".join(out + ["```"])


def fold(summary, name, flow=None):
    body = (ROOT / f"data/walkthroughs/{name}.md").read_text().strip()
    if flow:
        body = body.replace("{{flow}}", mermaid(flow))
    return f"<details>\n<summary>{summary}</summary>\n<br>\n\n{body}\n\n</details>\n"


def links(p):
    """What to open first, then the working model on the companion site, then the rest."""
    out = [f"**[{p['action']}]({p['url']})**", f"[Interactive walkthrough]({SITE}#{p['id']})"] + [f"[{a}]({b})" for a, b in p["links"]]
    return " · ".join(out) + f" &nbsp; <sub>{' · '.join(p['stack'])}</sub>\n\n"


def featured():
    """Three projects get a poster each. The others share one, and keep to a paragraph."""
    big, small = [], ""
    for p in PROJECTS["featured"]:
        study = fold(f"<b>Case study</b>: {p['inside']}", p["id"], p["flow"])
        if p["id"] in POSTERS:
            play = fold(f"<b>Try it here</b>: {p['play'][0].lower() + p['play'][1:]}", p["id"] + "-play")
            big.append(f'<p><a href="{p.get("cover", p["url"])}">{picture("projects/" + p["id"], p["alt"])}</a></p>\n\n**{p["headline"]}.** {p["description"]}\n\n{p["insight"]}\n\n' + links(p) + study + play)
        else:
            small += f'**{p["headline"]}.** {p["description"]} {p["insight"]}\n\n' + links(p) + study + "\n"
    return "\n---\n\n".join(big + [f'<p><a href="{SITE}#work">{picture("projects/compact", COMPACT_WORDS)}</a></p>\n\n{small}'])


def more():
    items = PROJECTS["more"]
    out = "\n".join(f'<p><a href="{p["coverUrl"]}">{picture("projects/" + p["cover"], p["alt"], False, "svg")}</a></p>' for p in items if "cover" in p) + "\n"
    for group in dict.fromkeys(p["group"] for p in items):
        out += f"\n**{group}**\n\n"
        for p in (p for p in items if p["group"] == group):
            name = f"**[{p['name']}]({p['url']})**" if "url" in p else f"**{p['name']}**"
            out += "- " + " · ".join([f"{name}: {p['text']}"] + [f"[{a}]({b})" for a, b in p["links"]] + ([p["note"]] if "note" in p else [])) + "\n"
    names = ", ".join(p["name"] for p in items[:5])
    return f"<details>\n<summary><b>{len(items)} more projects</b>: {names} and others</summary>\n<br>\n\n{out}\n</details>\n"


def link(url, label):
    """For text that comes from GitHub: escaped, and it can only ever point at my own GitHub pages."""
    if not url.startswith(PROFILE + "/"):
        raise ValueError(f"unexpected address in the activity data: {url[:80]}")
    return f'<a href="{escape(url)}">{escape(label if len(label) < 90 else label[:88].rstrip() + "…")}</a>'


def activity(data):
    """Only what GitHub reported. A list with nothing in it is left out, heading and all."""
    repo = lambda name: link(f"{PROFILE}/{name}", name)
    out = [plain("generated/activity", words(data)).strip()]
    if data["commits"]:
        first, *rest = [f'{day(c["date"])}, {repo(c["repo"])}: {link(c["url"], c["message"])}' for c in data["commits"]]
        out.append(f"<b>Latest public commit</b><br>{first}")
        if rest:
            out.append("<details>\n<summary>The ones before it</summary>\n<ul>\n" + "".join(f"<li>{c}</li>\n" for c in rest) + "</ul>\n</details>")
    if data["recent"]:
        out.append(f'<b>Recently active</b><br>{" · ".join(repo(r["repo"]) for r in data["recent"])}')
    if data["releases"]:
        out.append("<b>Latest releases</b><br>" + "<br>".join(f'{link(r["url"], r["tag"])}, {repo(r["repo"])}, {day(r["date"], True)}' for r in data["releases"]))
    return "\n\n".join(out + [f"<sub>{stamp(data)}. Checked every hour and saved when something changes, or once a day when nothing does. This is a record of past work, not a sign that I'm online.</sub>\n"])


def fill(readme, data=None):
    data = data or json.loads((ROOT / "data/activity.json").read_text())
    for name, body in (("hero", plain("hero/hero", HERO, "webp", moves=True)), ("projects", featured()), ("more", more()), ("principles", plain("principles/principles", principles_words())), ("achievements", plain("timeline/award", AWARD_WORDS, "webp") + plain("timeline/timeline", summary())),
                       ("toolkit", plain("toolkit/toolkit", toolkit_words())), ("activity", activity(data)), ("closing", plain("hero/closing", " ".join(CLOSING), "webp"))):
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

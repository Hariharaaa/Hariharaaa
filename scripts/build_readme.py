"""Fills the generated sections of README.md from data/. Run: python3 scripts/build_readme.py

Only the text between <!-- name:start --> and <!-- name:end --> is replaced. Everything else is yours to edit by hand.
"""
import json
import re
import sys
from html import escape
from pathlib import Path

from draw_activity import day, stamp, words
from draw_brand import principles_words, toolkit_words
from draw_projects import WIDE
from draw_timeline import summary

ROOT = Path(__file__).parent.parent
PROJECTS = json.loads((ROOT / "data/projects.json").read_text())
PROFILE = "https://github.com/Hariharaaa"
HEIGHT = 'height="64"'


def picture(src, alt, mobile=True, img='width="100%"'):
    """Desktop sources come first: GitHub drops the width condition when a visitor forces a theme."""
    cuts = [("(min-width: 641px) and ", ""), ("", "-mobile")] if mobile else [("", "")]
    sources = "".join(f'  <source media="{wide}(prefers-color-scheme: {theme})" srcset="assets/{src}{cut}-{theme}.svg">\n' for wide, cut in cuts for theme in ("dark", "light"))
    return f'<picture>\n{sources}  <img src="assets/{src}-dark.svg" {img} alt="{escape(alt)}">\n</picture>'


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


def featured():
    """Wide artworks run across the page, square ones sit beside their text and swap sides."""
    out, side = [], "right"
    for p in PROJECTS["featured"]:
        links = " · ".join([f"**[{p['action']}]({p['url']})**"] + [f"[{a}]({b})" for a, b in p["links"]])
        claim = p["headline"].removeprefix(p["name"]).strip()  # the name is already above it, large
        name = f'<h3>{picture("names/" + p["id"], p["name"], False, HEIGHT)}</h3>\n\n**{claim[0].upper() + claim[1:]}.**\n\n'
        art = f'<p><a href="{p.get("cover", p["url"])}">%s</a></p>\n\n'
        story = f"{p['problem']}\n\n{p['description']}\n\n{p['proof']}"
        if p["id"] in WIDE:
            body = name + art % picture("projects/" + p["id"], p["alt"]) + story + "\n\n"
        else:
            side = "left" if side == "right" else "right"
            body = art % picture("projects/" + p["id"], p["alt"], False, f'align="{side}" width="410"') + name + story + '<br clear="all">\n\n'
        out.append(body + f"{links} &nbsp; <sub>{' · '.join(p['stack'])}</sub>\n\n"
                   + fold(f"<b>Case study</b>: {p['inside']}", p["id"], p["flow"])
                   + (fold(f"<b>Try it here</b>: {p['play'][0].lower() + p['play'][1:]}", p["id"] + "-play") if "play" in p else ""))
    return "\n---\n\n".join(out)


def more():
    items = PROJECTS["more"]
    out = "\n".join(f'<p><a href="{p["coverUrl"]}">{picture("projects/" + p["cover"], p["alt"], False)}</a></p>' for p in items if "cover" in p) + "\n"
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
    repo = lambda name: link(f"{PROFILE}/{name}", name)
    out = picture("generated/activity", words(data)) + "\n\n"
    if data["commits"]:
        first = data["commits"][0]
        out += f'<b>Latest public commit</b><br>{link(first["url"], first["message"])}<br>{repo(first["repo"])}, {day(first["date"], True)}\n\n'
    if data["commits"][1:]:
        out += "<b>Before that</b>\n<ul>\n" + "".join(f'<li>{day(c["date"])}, {repo(c["repo"])}: {link(c["url"], c["message"])}</li>\n' for c in data["commits"][1:]) + "</ul>\n\n"
    out += f'<b>Recently active</b><br>{" · ".join(repo(r["repo"]) for r in data["recent"])}\n\n<b>Releases</b><br>'
    out += "<br>".join(f'{link(r["url"], r["tag"])}, {repo(r["repo"])}, {day(r["date"], True)}' for r in data["releases"]) or "None published on GitHub yet."
    return out + f"\n\n<sub>{stamp(data)}. Checked every hour and saved when something changes, or once a day when nothing does.</sub>\n"


def fill(readme, data=None):
    data = data or json.loads((ROOT / "data/activity.json").read_text())
    for name, body in (("projects", featured()), ("more", more()), ("principles", picture("principles/principles", principles_words()) + "\n"), ("achievements", picture("timeline/timeline", summary()) + "\n"),
                       ("toolkit", picture("toolkit/toolkit", toolkit_words()) + "\n"), ("activity", activity(data))):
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

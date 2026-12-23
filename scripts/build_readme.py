"""Fills the project sections of README.md from data/. Run: python3 scripts/build_readme.py

Only the text between <!-- name:start --> and <!-- name:end --> is replaced. Everything else is yours to edit by hand.
"""
import json
import re
import sys
from html import escape
from pathlib import Path

from draw_timeline import summary

ROOT = Path(__file__).parent.parent
PROJECTS = json.loads((ROOT / "data/projects.json").read_text())


def mermaid(flow):
    """The same diagram the companion site draws. Top to bottom, so it stays readable on a phone."""
    out = ["```mermaid", "flowchart TB"]
    for node in flow["nodes"]:
        left, right = ("{{", "}}") if node.get("hub") else ("[", "]")
        out.append(f'    {node["id"]}{left}"{node["label"].replace(chr(10), "<br/>")}"{right}')
    for a, b, *words in flow["edges"]:
        out.append(f"    {a} -->" + (f'|"{words[0]}"|' if words else "") + f" {b}")
    return "\n".join(out + ["```"])


def fold(summary, name, flow=None):
    body = (ROOT / f"data/walkthroughs/{name}.md").read_text().strip()
    if flow:
        body = body.replace("{{flow}}", mermaid(flow))
    return f"<details>\n<summary>{summary}</summary>\n<br>\n\n{body}\n\n</details>\n"


def wordmark(p):
    src = f"assets/names/{p['id']}"
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{src}-dark.svg"><source media="(prefers-color-scheme: light)" '
            f'srcset="{src}-light.svg"><img src="{src}-dark.svg" height="54" alt="{p["name"]}"></picture>')


def featured():
    out = []
    for i, p in enumerate(PROJECTS["featured"]):
        side = "left" if i % 2 == 0 else "right"
        links = " · ".join([f"**[{p['action']} →]({p['url']})**"] + [f"[{a}]({b})" for a, b in p["links"]])
        claim = p["headline"].removeprefix(p["name"]).strip()  # the name is already above it, large
        out.append(f'<a href="{p.get("cover", p["url"])}"><img align="{side}" src="assets/projects/{p["id"]}.svg" width="420" alt="{p["alt"]}"></a>\n\n'
                   f"<h3>{wordmark(p)}</h3>\n\n**{claim[0].upper() + claim[1:]}**\n\n{p['description']}\n\n{p['proof']}<br clear=\"all\">\n\n"
                   f"{links} &nbsp; <sub>{' · '.join(p['stack'])}</sub>\n\n"
                   + fold(f"<b>Inside {p['name']}</b>: {p['inside']}", p["id"], p["flow"])
                   + (fold(f"<b>Try it here</b>: {p['play'][0].lower() + p['play'][1:]}", p["id"] + "-play") if "play" in p else ""))
    return "\n---\n\n".join(out)


def more():
    items = PROJECTS["more"]
    out = " ".join(f'<a href="{p["coverUrl"]}"><img src="assets/projects/{p["cover"]}.svg" width="420" alt="{p["alt"]}"></a>' for p in items if "cover" in p) + "\n"
    for group in dict.fromkeys(p["group"] for p in items):
        out += f"\n**{group}**\n\n"
        for p in (p for p in items if p["group"] == group):
            name = f"**[{p['name']}]({p['url']})**" if "url" in p else f"**{p['name']}**"
            out += "- " + " · ".join([f"{name}: {p['text']}"] + [f"[{a}]({b})" for a, b in p["links"]] + ([p["note"]] if "note" in p else [])) + "\n"
    names = ", ".join(p["name"] for p in items[:5])
    return f"<details>\n<summary><b>{len(items)} more projects</b>: {names} and others</summary>\n<br>\n\n{out}\n</details>\n"


def achievements():
    # The description lives here too, so screen readers get every event
    sources = "".join(f'  <source media="{wide}(prefers-color-scheme: {theme})" srcset="assets/timeline/timeline{size}-{theme}.svg">\n'
                      for wide, size in (("(min-width: 641px) and ", ""), ("", "-mobile")) for theme in ("dark", "light"))
    return f'<picture>\n{sources}  <img src="assets/timeline/timeline-dark.svg" width="100%" alt="{escape(summary())}">\n</picture>\n'


def fill(readme):
    for name, body in (("projects", featured()), ("more", more()), ("achievements", achievements())):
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

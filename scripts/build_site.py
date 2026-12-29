"""Puts the companion site together in _site/: the pages, plus the data, case studies and artwork they share with the README."""
import json
import re
import shutil
from html import escape
from pathlib import Path

from draw_brand import THEMES
from draw_mark import R, STRANDS, camera, frames, sculpture, tubes
from svgkit import svg

ROOT = Path(__file__).parent.parent
OUT = ROOT / "_site"


def to_html(markdown):
    """Enough Markdown for the case studies: paragraphs, one level of bullets and bold text."""
    out = []
    for block in markdown.strip().split("\n\n"):
        lines = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escape(block, quote=False)).split("\n")
        words, bullets = [x for x in lines if not x.startswith("- ")], [x[2:] for x in lines if x.startswith("- ")]
        out += [f"<p>{' '.join(words)}</p>"] * bool(words) + [f"<ul>{''.join(f'<li>{b}</li>' for b in bullets)}</ul>"] * bool(bullets)
    return "".join(out)


def build():
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(ROOT / "site", OUT)
    shutil.copytree(ROOT / "data", OUT / "data", ignore=shutil.ignore_patterns("walkthroughs"))
    shutil.copytree(ROOT / "assets/projects", OUT / "assets/projects")
    studies = {p["id"]: [to_html(part) for part in (ROOT / f"data/walkthroughs/{p['id']}.md").read_text().split("{{flow}}")]
               for p in json.loads((ROOT / "data/projects.json").read_text())["featured"]}
    (OUT / "data/studies.json").write_text(json.dumps(studies, ensure_ascii=False))
    # the mark: its geometry for WebGL, and a drawing of it for everyone else
    shape = {"radius": R, "strands": STRANDS, "tubes": [{"call": tube["name"] == "call", "points": [[round(v, 3) for v in f[:4]] for f in frames(tube["path"])]} for tube in tubes()]}
    (OUT / "data/mark.json").write_text(json.dumps(shape, separators=(",", ":")))
    (OUT / "mark.svg").write_text(svg(640, 430, "HST", sculpture(THEMES["dark"], camera(-27, 13, 1, 315, 215), wire=1.35, lamps=(.1,))))


if __name__ == "__main__":
    build()
    print("Built _site/. Preview it with: python3 -m http.server 4173 -d _site")

"""Puts the companion site together in _site/: the pages, plus the data, case studies and artwork they share with the README."""
import json
import re
import shutil
from html import escape
from pathlib import Path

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
    shutil.copytree(ROOT / "data", OUT / "data", ignore=shutil.ignore_patterns("walkthroughs", "resume.*"))
    shutil.copytree(ROOT / "assets/hero", OUT / "assets/hero")
    (OUT / "films").mkdir()
    for m in json.loads((ROOT / "data/projects.json").read_text())["missions"]:
        for kind in (".webp", ".avif", "-light.webp", "-light.avif"):
            shutil.copy(ROOT / f"art/{m['id']}{kind}", OUT / "films")
    shutil.copy(ROOT / "assets/resume/Harihara-Srinivas-T-Resume.pdf", OUT / "resume.pdf")
    shutil.copytree(ROOT / "assets/models", OUT / "models")
    studies = {p["id"]: [to_html(part) for part in (ROOT / f"data/walkthroughs/{p['id']}.md").read_text().split("{{flow}}")]
               for p in json.loads((ROOT / "data/projects.json").read_text())["featured"]}
    (OUT / "data/studies.json").write_text(json.dumps(studies, ensure_ascii=False))


if __name__ == "__main__":
    build()
    print("Built _site/. Preview it with: python3 -m http.server 4173 -d _site")

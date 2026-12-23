"""Puts the companion site together in _site/: the pages, plus the data and artwork they share with the README."""
import shutil
from pathlib import Path

ROOT = Path(__file__).parent.parent
OUT = ROOT / "_site"

shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(ROOT / "site", OUT)
shutil.copytree(ROOT / "data", OUT / "data", ignore=shutil.ignore_patterns("walkthroughs"))
shutil.copytree(ROOT / "assets/projects", OUT / "assets/projects")
print("Built _site/. Preview it with: python3 -m http.server 4173 -d _site")

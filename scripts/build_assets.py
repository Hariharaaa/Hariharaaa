"""Draws every hand-designed image in assets/. Run: python3 scripts/build_assets.py

assets/generated/ is not touched here: that folder belongs to scripts/update_activity.py.
"""
import json
from pathlib import Path

import draw_brand as brand
import draw_projects as projects
import draw_timeline as timeline

ROOT = Path(__file__).parent.parent
ASSETS = ROOT / "assets"
DRAWINGS = {"hero/hero": brand.hero, "hero/hero-mobile": brand.hero_mobile, "principles/principles": brand.principles, "principles/principles-mobile": brand.principles_mobile,
            "toolkit/toolkit": brand.toolkit, "toolkit/toolkit-mobile": brand.toolkit_mobile, "timeline/timeline": timeline.desktop, "timeline/timeline-mobile": timeline.mobile}


def main():
    files = {f"projects/{file}": body for file, body in projects.artworks().items()}
    for theme in brand.THEMES:
        files |= {f"{name}-{theme}.svg": draw(theme) for name, draw in DRAWINGS.items()}
        for p in json.loads((ROOT / "data/projects.json").read_text())["featured"]:
            files[f"names/{p['id']}-{theme}.svg"] = brand.name(theme, p["name"])
    for file, body in files.items():
        path = ASSETS / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body)
        print(f"{len(body) / 1024:6.1f} KB  {file}")


if __name__ == "__main__":
    main()

"""Draws every SVG in assets/. Run: python3 scripts/build_assets.py

The WebP pictures are renders, made on a computer with Blender: see scripts/compose.py.
assets/generated/ is not touched here: that folder belongs to scripts/update_activity.py.
"""
from pathlib import Path

import draw_brand as brand
import draw_timeline as timeline
from draw_projects import dropwise

ROOT = Path(__file__).parent.parent
ASSETS = ROOT / "assets"
DRAWINGS = {"projects/dropwise": dropwise, "principles/principles": brand.principles, "principles/principles-mobile": brand.principles_mobile,
            "toolkit/toolkit": brand.toolkit, "toolkit/toolkit-mobile": brand.toolkit_mobile, "timeline/timeline": timeline.desktop, "timeline/timeline-mobile": timeline.mobile}


def main():
    files = {f"{name}-{theme}.svg": draw(theme) for theme in brand.THEMES for name, draw in DRAWINGS.items()}
    for file, body in files.items():
        path = ASSETS / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body)
        print(f"{len(body) / 1024:6.1f} KB  {file}")


if __name__ == "__main__":
    main()

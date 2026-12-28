"""Draws every hand-designed image in assets/. Run: python3 scripts/build_assets.py

assets/generated/ is not touched here: that folder belongs to scripts/update_activity.py.
"""
import json
from pathlib import Path

import draw_brand as brand
import draw_projects as projects
import draw_sea as sea
import draw_timeline as timeline
from svgkit import measure, svg

ROOT = Path(__file__).parent.parent
ASSETS = ROOT / "assets"


def name(word, color):
    """A project's name as large lettering. README headings can't go bigger without GitHub drawing a rule under them."""
    # 260 wide whatever the word, so in a narrow window every name moves below its cover instead of being squeezed beside it
    return svg(260, 54, word, sea.slab(word, 6, 39, min(40, 40 * 244 / measure(word, 40, "slab")), color, rim=.24))


def main():
    files = {f"projects/{name}.svg": draw() for name, draw in projects.BANNERS.items()}
    files |= {"rope.svg": sea.rope(), "timeline/timeline.svg": timeline.desktop(), "timeline/timeline-mobile.svg": timeline.mobile()}
    for p in json.loads((ROOT / "data/projects.json").read_text())["featured"]:
        files[f"projects/{p['id']}.svg"] = sea.poster(projects.COVERS[p["id"]](), p["alt"], p["bounty"])
        files[f"names/{p['id']}.svg"] = name(p["name"], p["accent"])
    for theme in brand.THEMES:
        files[f"hero/hero-{theme}.svg"] = sea.hero(theme)
        files[f"hero/hero-mobile-{theme}.svg"] = sea.hero_mobile(theme)
        files[f"footer/footer-{theme}.svg"] = sea.footer(theme)
        files |= {f"icons/{key}-{theme}.svg": brand.button(theme, *spec) for key, spec in brand.BUTTONS.items()}
        files |= {f"stack/{key}-{theme}.svg": brand.stack(theme, *spec) for key, spec in brand.STACK.items()}
    for file, body in files.items():
        path = ASSETS / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body)
        print(f"{len(body) / 1024:6.1f} KB  {file}")


if __name__ == "__main__":
    main()

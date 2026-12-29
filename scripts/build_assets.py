"""Draws every hand-designed image in assets/. Run: python3 scripts/build_assets.py

assets/generated/ is not touched here: that folder belongs to scripts/update_activity.py.
"""
import json
from pathlib import Path

import draw_brand as brand
import draw_projects as projects
import draw_timeline as timeline
from svgkit import svg, text

ROOT = Path(__file__).parent.parent
ASSETS = ROOT / "assets"


def name(word, color):
    """A project's name as large lettering. README headings can't go bigger without GitHub drawing a rule under them."""
    # 260 wide whatever the word, so in a narrow window every name moves below its cover instead of being squeezed beside it
    return svg(260, 54, word, text(word, 0, 42, 46, color, "display", track=-1))


def main():
    files = {f"projects/{name}.svg": draw() for name, draw in (projects.COVERS | projects.BANNERS).items()}
    for p in json.loads((ROOT / "data/projects.json").read_text())["featured"]:
        files[f"names/{p['id']}-dark.svg"] = name(p["name"], p["accent"])
        files[f"names/{p['id']}-light.svg"] = name(p["name"], p["accentLight"])
    for theme in brand.THEMES:
        files[f"hero/hero-{theme}.svg"] = brand.hero(theme)
        files[f"hero/hero-mobile-{theme}.svg"] = brand.hero_mobile(theme)
        files[f"footer/footer-{theme}.svg"] = brand.footer(theme)
        files[f"timeline/timeline-{theme}.svg"] = timeline.desktop(theme)
        files[f"timeline/timeline-mobile-{theme}.svg"] = timeline.mobile(theme)
        files |= {f"icons/{key}-{theme}.svg": brand.button(theme, *spec) for key, spec in brand.BUTTONS.items()}
        files |= {f"stack/{key}-{theme}.svg": brand.stack(theme, *spec) for key, spec in brand.STACK.items()}
    for file, body in files.items():
        path = ASSETS / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body)
        print(f"{len(body) / 1024:6.1f} KB  {file}")


if __name__ == "__main__":
    main()

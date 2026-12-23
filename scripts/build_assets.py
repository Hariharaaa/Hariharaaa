"""Draws every hand-designed image in assets/. Run: python3 scripts/build_assets.py

assets/generated/ is not touched here: that folder belongs to scripts/update_activity.py.
"""
from pathlib import Path

import draw_brand as brand
import draw_projects as projects
import draw_timeline as timeline

ASSETS = Path(__file__).parent.parent / "assets"


def main():
    files = {f"projects/{name}.svg": draw() for name, draw in (projects.COVERS | projects.BANNERS).items()}
    for theme in brand.THEMES:
        files[f"hero/hero-{theme}.svg"] = brand.hero(theme)
        files[f"hero/hero-mobile-{theme}.svg"] = brand.hero_mobile(theme)
        files[f"footer/footer-{theme}.svg"] = brand.footer(theme)
        files[f"timeline/timeline-{theme}.svg"] = timeline.desktop(theme)
        files[f"timeline/timeline-mobile-{theme}.svg"] = timeline.mobile(theme)
        files |= {f"icons/{key}-{theme}.svg": brand.button(theme, *spec) for key, spec in brand.BUTTONS.items()}
        files |= {f"stack/{key}-{theme}.svg": brand.stack(theme, *spec) for key, spec in brand.STACK.items()}
    for name, body in files.items():
        path = ASSETS / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body)
        print(f"{len(body) / 1024:6.1f} KB  {name}")


if __name__ == "__main__":
    main()

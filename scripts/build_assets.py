"""Draws every SVG in assets/. Run: python3 scripts/build_assets.py

The films inside them come from art/, made on a computer with Blender: see scripts/compose.py.
assets/generated/ is not touched here: that folder belongs to scripts/update_activity.py.
"""
from pathlib import Path

import draw_inventions as inventions
import draw_resume as resume
import draw_stack as stack
from build_readme import HEADINGS, STOPS, keys
from draw_workshop import DARK, LIGHT, button, heading

ASSETS = Path(__file__).parent.parent / "assets"
PHONE = 148  # how wide a button is on a phone, in pixels: two fit side by side


def drawings():
    """Yields (name, body). Everything as wide as the page also comes in a version for phones, and everything comes dark and light."""
    for T in (DARK, LIGHT):
        end = T.end
        for name, draw in (("hero", inventions.hero), ("about", inventions.about), ("vault", inventions.vault), ("archive", inventions.archive),
                           ("console", inventions.control), ("closing", inventions.closing), ("trophies", resume.shelf)):
            yield name + end, draw(T)
            yield f"{name}-mobile{end}", draw(T, True)
        for name, part in (("stack", stack), ("resume", resume)):
            yield name + end, part.desktop(T)
            yield f"{name}-mobile{end}", part.mobile(T)
        for name, (stop, title, line) in HEADINGS.items():
            yield f"headings/{name}{end}", heading(T, (stop, STOPS), title, line)
            yield f"headings/{name}-mobile{end}", heading(T, (stop, STOPS), title, line, True)
        for m in inventions.MISSIONS:
            if m["shape"] == "half":
                yield f'cards/{m["id"]}{end}', inventions.half_card(T, m)
            else:
                yield f'cards/{m["id"]}{end}', inventions.wide_card(T, m)
                yield f'cards/{m["id"]}-mobile{end}', inventions.wide_card(T, m, True)
        for i, (name, *_) in enumerate(inventions.ASKS):
            for phone, size in ((False, ""), (True, "-mobile")):
                yield f"tests/{name}-question{size}{end}", inventions.question(T, i, phone)
                yield f"tests/{name}-answer{size}{end}", inventions.answer(T, i, phone)
        for i, (name, wide, icon, word, over) in enumerate(keys()):
            body = button(T, icon, word, over, hot=icon == "medal", order=i % 5)
            for size, kind in ((wide, ""), (PHONE, "-mobile")):
                yield f"buttons/{name}{kind}{end}", body.replace('width="300" height="104"', f'width="{size}" height="{size * 104 / 300:.1f}"', 1)


def main():
    files = dict(drawings())  # draw everything before writing anything
    for name, body in files.items():
        path = ASSETS / f"{name}.svg"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body)
    for path in ASSETS.glob("**/*.svg"):
        if path.parent.name != "generated" and str(path.relative_to(ASSETS))[:-4] not in files:
            print(f"left over: {path.relative_to(ASSETS)}")
    print(f"{len(files)} drawings, {sum(map(len, files.values())) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()

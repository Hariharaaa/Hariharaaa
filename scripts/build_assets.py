"""Draws every SVG in assets/. Run: python3 scripts/build_assets.py

The films inside them come from art/, made on a computer with Blender: see scripts/compose.py.
assets/generated/ is not touched here: that folder belongs to scripts/update_activity.py.
"""
from pathlib import Path

import draw_missions as missions
import draw_resume as resume
import draw_stack as stack
from build_readme import HEADINGS, keys
from draw_space import button, heading

ASSETS = Path(__file__).parent.parent / "assets"
PHONE = 148  # how wide a button is on a phone, in pixels: two fit side by side


def drawings():
    """Yields (name, body). Everything as wide as the page also comes in a version for phones."""
    for name, draw in (("hero", missions.hero), ("about", missions.about), ("control", missions.control), ("closing", missions.closing)):
        yield name, draw()
        yield f"{name}-mobile", draw(True)
    for name, part in (("stack", stack), ("resume", resume)):
        yield name, part.desktop()
        yield f"{name}-mobile", part.mobile()
    for world, title, line in HEADINGS:
        yield f"headings/{world}", heading(world, title, line)
        yield f"headings/{world}-mobile", heading(world, title, line, True)
    for m in missions.MISSIONS:
        if m["shape"] == "half":
            yield f'cards/{m["id"]}', missions.half_card(m)
        else:
            yield f'cards/{m["id"]}', missions.wide_card(m)
            yield f'cards/{m["id"]}-mobile', missions.wide_card(m, True)
    for i, (name, *_) in enumerate(missions.ASKS):
        for phone, end in ((False, ""), (True, "-mobile")):
            yield f"control/{name}-question{end}", missions.question(i, phone)
            yield f"control/{name}-answer{end}", missions.answer(i, phone)
    for i, (name, wide, icon, word, over) in enumerate(keys()):
        body = button(icon, word, over, hot=icon == "medal", order=i % 5)
        for size, end in ((wide, ""), (PHONE, "-mobile")):
            yield f"buttons/{name}{end}", body.replace('width="300" height="104"', f'width="{size}" height="{size * 104 / 300:.1f}"', 1)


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

"""The one project cover that is drawn, not rendered. The others come from blender/ and scripts/draw_posters.py."""
import math

from draw_brand import THEMES, plate
from svgkit import Story, n, text


def dropwise(theme):
    """40 streams, 5 requests each: 9 return from cache, 14 go small, 17 go large (45 / 72 / 83 of 200)."""
    t, w, h, s = THEMES[theme], 1200, 420, Story(12, 0)
    gate, small, large = 520, (960, 130, 54), (948, 300, 84)
    art, lit = "", []
    for i in range(40):
        y0, y = 60 + i * 7.7, 210 + (i - 19.5) * 2.6
        head = f"M60 {n(y0 + 9 * math.sin(i / 4))}C240 {n(y0 - 8)} 340 {n(y)} {gate} {n(y)}"
        if i < 9:  # answered from cache: turns back at the gate
            r = 26 + (8 - i) * 5
            d = f"{head}C{n(gate + r * 1.3)} {n(y)} {n(gate + r * 1.3)} {n(y - 2 * r)} {gate} {n(y - 2 * r)}S{gate - 70} {n(y - 2 * r - 3)} {gate - 110} {n(y - 2 * r - 2)}"
        else:
            (cx, cy, r), k = (small, (i - 9) / 13 - .5) if i < 23 else (large, (i - 23) / 16 - .5)
            ey = cy + k * r * 1.7
            d = f"{head}C{gate + 170} {n(y)} {gate + 200} {n(ey)} {n(cx - math.sqrt(max(r * r - (ey - cy) ** 2, 0)))} {n(ey)}"
        art += f'<path d="{d}" stroke="{t["accent"] if i < 9 else t["mid"]}" stroke-width="1.4" opacity="{1 if i < 9 else .6}"/>'
        if i in (3, 6, 14, 20, 28, 35):
            lit.append((d, t["accent"] if i < 9 else t["ink"]))
    art = f'<g fill="none">{art}</g>' + "".join(s.run(d, c, 4 + 12 * k, 30 + 12 * k, c, 2, 7) for k, (d, c) in enumerate(lit))
    art += "".join(f'<path d="M{gate + 5 * k} 128V292" stroke="{t["ink"]}" stroke-width="1.5"/>' for k in (-1, 0, 1))
    for (cx, cy, r), count, word in ((small, "72", "small model"), (large, "83", "large model")):
        art += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{t["lift"]}" stroke="{t["ink"]}" stroke-width="1.6"/>' + text(count, cx, cy + r * .26, r * .8, t["ink"], "light", "middle") + text(word, cx + r + 18, cy + 7, 21, t["mid"])
    art += text("45", 396, 70, 46, t["accent"], "light", "end") + text("from cache", 396, 98, 21, t["mid"], anchor="end") + text("200 requests", 60, 396, 21, t["mid"])
    return plate(t, w, h, "Dropwise: of 200 requests, 45 are answered from cache, 72 go to a small model and 83 to a large one.", art, "", s)

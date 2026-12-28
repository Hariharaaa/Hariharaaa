"""Hackathons and awards as a treasure map. The strongest result is where the X is."""
import json
import math
from pathlib import Path

from draw_sea import INK, PAPER, RED, STRAW, paper
from svgkit import Story, fit, measure, motion, n, noise, smooth, svg, text

EVENTS = json.loads((Path(__file__).parent.parent / "data/achievements.json").read_text())
# One marker per kind of result. A status that isn't listed here stops the build, so nothing gets oversold by accident.
MARKS = {
    "Winner": "star", "Award recipient": "star", "Finalist": "ring", "Milestone completed": "check",
    "Project submitted": "up", "Participant": "dot",
}
# The same colours in darker ink, so they read on old paper
ON_PAPER = {"#34D399": "#04603F", "#38BDF8": "#045479", "#A78BFA": "#5B21B6", "#FB7185": "#A3123A", "#FBBF24": "#803B07"}
FADED = "#5E3F1F"


def mark(status, c, r):
    line = f'fill="none" stroke="{c}" stroke-width="{n(r * .24)}" stroke-linecap="round" stroke-linejoin="round"'
    out = f'<circle r="{n(r)}" fill="{PAPER}" stroke="{c}" stroke-width="{n(r * .2)}"/>'
    kind = MARKS[status]
    if kind == "star":
        pts = [(q * math.sin(k * math.pi / 5), -q * math.cos(k * math.pi / 5)) for k in range(10) for q in [r * (.62 if k % 2 == 0 else .28)]]
        return f'<circle r="{n(r)}" fill="{c}"/><path d="M{"L".join(f"{n(x)} {n(y)}" for x, y in pts)}z" fill="{PAPER}" stroke="{PAPER}" stroke-width="1.5" stroke-linejoin="round"/>'
    if kind == "check":
        return out + f'<path d="M{n(-r * .4)} 0L{n(-r * .1)} {n(r * .32)}L{n(r * .42)} {n(-r * .3)}" {line}/>'
    if kind == "up":
        return out + f'<path d="M0 {n(r * .42)}V{n(-r * .4)}M{n(-r * .34)} {n(-r * .06)}L0 {n(-r * .4)}L{n(r * .34)} {n(-r * .06)}" {line}/>'
    return out + f'<circle r="{n(r * (.36 if kind == "dot" else .55))}" fill="{c if kind == "dot" else "none"}" stroke="{c}" stroke-width="{0 if kind == "dot" else n(r * .2)}"/>'


def pin(s, x, y, e, r, at):
    bump = s.at({(0, at): "transform:none", at + 3: "transform:scale(1.16)", (at + 9, 100): "transform:none"}, ease="ease-out")
    c = ON_PAPER[e["color"]]
    return s.ring(x, y, r, c, at, at + 13, 2.1, 2.4) + f'<g transform="translate({n(x)} {n(y)})"><g{bump}>{mark(e["status"], c, r)}</g></g>'


def isle(x, y, w, h, seed):
    """An island with ripples around it, the way old charts draw them."""
    out = ""
    for k, look in ((18, 'fill="none" stroke-width="1.500" opacity=".35"'), (9, 'fill="none" stroke-width="1.800" opacity=".6"'), (0, 'fill="#D2AE66" stroke-width="3"')):
        pts = []
        for i in range(24):
            a = i * math.pi / 12
            bump = 1 + .22 * noise(math.cos(a) * 1.3 + 5, math.sin(a) * 1.3 + 5, seed)
            pts.append((x + math.cos(a) * (w + k) * bump, y + math.sin(a) * (h + k * .8) * bump))
        out += f'<path d="{smooth(pts + pts[:1], 1)}" stroke="{FADED}" {look}/>'
    return out


def route(points):
    """A smooth course through every stop."""
    d = f"M{n(points[0][0])} {n(points[0][1])}"
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        mx = (x1 + x2) / 2
        d += f"C{n(mx)} {n(y1)} {n(mx)} {n(y2)} {n(x2)} {n(y2)}"
    return d


def cross(x, y, r):
    d = f"M{n(x - r)} {n(y - r)}L{n(x + r)} {n(y + r)}M{n(x + r)} {n(y - r)}L{n(x - r)} {n(y + r)}"
    return f'<path d="{d}" stroke="{INK}" stroke-width="{n(r * .75)}" stroke-linecap="round"/><path d="{d}" stroke="{RED}" stroke-width="{n(r * .48)}" stroke-linecap="round"/>'


def compass(x, y, r):
    star = "".join(f'<path transform="rotate({a})" d="M0 {-r * k}L{r * .16:g} {-r * .16:g}L0 0z" fill="{INK}"/><path transform="rotate({a})" d="M0 {-r * k}L{-r * .16:g} {-r * .16:g}L0 0z" fill="{STRAW if k == 1 else PAPER}" stroke="{INK}" stroke-width="1.200"/>'
                   for k, turns in ((.68, (45, 135, 225, 315)), (1, (0, 90, 180, 270))) for a in turns)
    return (f'<g transform="translate({x} {y})" opacity=".85"><circle r="{r * .8:g}" fill="none" stroke="{INK}" stroke-width="1.500"/><circle r="{r * .7:g}" fill="none" stroke="{INK}" stroke-width="1"/>{star}'
            + text("N", 0, -r - 6, r * .42, INK, "slab", "middle") + "</g>")


NBSP = "~"  # keeps a month with its year


def wrap(s, width, size, style="text"):
    rows = [""]
    for word in s.split(" "):
        longer = f"{rows[-1]} {word}".strip()
        if measure(longer.replace(NBSP, " "), size, style) <= width:
            rows[-1] = longer
        else:
            rows.append(word)
    return [r.removesuffix(" ·").replace(NBSP, " ") for r in rows]


def summary():
    return "Timeline. " + ". ".join(f"{e['date']}: {e['event']}, {e['status'].lower()}, {e['project']}" for e in EVENTS) + "."


def desktop():
    w, h, s = 1200, 430, Story(14, 0)
    step = (w - 60) / len(EVENTS)
    stops = [(48 + step * (i + .4), (176, 226, 150, 222, 168, 214)[i % 6]) for i in range(len(EVENTS))]
    peak = next(i for i, e in enumerate(EVENTS) if e.get("top"))
    course = route([(24, 236)] + stops + [(w - 20, 150)])
    out = paper(w, h, 7, 6)
    out += "".join(f'<path d="M{x} {y}q7-9 14 0t14 0" fill="none" stroke="{FADED}" stroke-width="2" stroke-linecap="round" opacity=".5"/>'
                   for x, y in ((210, 120), (330, 92), (640, 96), (760, 130), (868, 80), (1000, 110), (60, 128), (585, 270), (1100, 262)))
    out += text("The voyage so far", 44, 76, 38, INK, "slab") + compass(1120, 82, 38)
    for i, (x, y) in enumerate(stops):
        out += isle(x, y, 62 if i == peak else 38, 40 if i == peak else 24, i + 3)
    out += f'<path d="{course}" fill="none" stroke="{RED}" stroke-width="4.500" stroke-dasharray="13 11" stroke-linecap="round"/>' + s.run(course, STRAW, 2, 84, "#fff", 4, 5)
    for i, ((x, y), e) in enumerate(zip(stops, EVENTS)):
        at = 2 + 82 * (i + .6) / (len(EVENTS) + .4)
        if i == peak:
            out += s.ring(x, y, 26, RED, at, at + 13, 2.1, 3) + cross(x, y, 21) + f'<g transform="translate({n(x + 44)} {n(y - 30)})">{mark(e["status"], ON_PAPER[e["color"]], 14)}</g>'
        else:
            out += pin(s, x, y, e, 15, at)
        lx, ly = x - step * .4, 312
        out += (f'<path d="M{n(x)} {n(y + (54 if i == peak else 38))}V{ly - 26}" stroke="{FADED}" stroke-width="2" stroke-dasharray="2 6" stroke-linecap="round"/>'
                + text(e["status"], lx, ly, 16.5, ON_PAPER[e["color"]], "strong"))
        rows = wrap(e["event"], step - 18, 19, "strong")
        for j, row in enumerate(rows):
            out += text(row, lx, ly + 28 + 25 * j, 19, INK, "strong")
        for j, row in enumerate(wrap(f"{e['project']} · {e['date'].replace(' ', NBSP)}", step - 18, 17.5)):
            out += text(row, lx, ly + 28 + 25 * (len(rows) + j), 17.5, FADED)
    return svg(w, h, summary(), motion(s) + out)


def mobile():
    w, s = 640, Story(14, 0)
    top = next(e for e in EVENTS if e.get("top"))
    rest = [e for e in reversed(EVENTS) if e is not top]
    h, x, c = 346 + len(rest) * 98, 72, ON_PAPER[top["color"]]
    out = paper(w, h, 7, 6) + text("The voyage so far", 40, 84, 42, INK, "slab") + compass(570, 84, 34)
    out += isle(96, 190, 50, 40, 5) + s.ring(96, 190, 26, RED, 3, 16, 2.1, 3) + cross(96, 190, 22)
    out += text(top["event"], 176, 176, 40, INK, "display") + text(top["host"], 177, 210, 26, FADED) + text(f"{top['status']} · {top['project']}", 177, 246, 25, c, "strong")
    ys = [324 + i * 98 for i in range(len(rest))]
    line = f"M96 244C96 280 {x} 284 {x} {ys[0]}V{ys[-1]}"
    out += f'<path d="{line}" fill="none" stroke="{RED}" stroke-width="5" stroke-dasharray="14 12" stroke-linecap="round"/>' + s.run(line, STRAW, 12, 80, "#fff", 5, 8)
    for i, (y, e) in enumerate(zip(ys, rest)):
        out += (pin(s, x, y, e, 21, 16 + 64 * i / (len(rest) - 1)) + text(fit(e["event"], 380, 27, "strong"), 116, y, 27, INK, "strong")
                + text(e["status"], 116, y + 35, 25, ON_PAPER[e["color"]], "strong") + text(e["project"], 116 + measure(e["status"], 25, "strong") + 16, y + 35, 25, FADED)
                + text(e["date"], w - 38, y, 22, FADED, anchor="end"))
    return svg(w, h, summary(), motion(s) + out)

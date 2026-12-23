"""Hackathons and awards as an elevation profile. The strongest result is the summit."""
import json
import math
from pathlib import Path

from draw_brand import THEMES
from svgkit import Story, fit, measure, mix, motion, n, noise, smooth, svg, text

EVENTS = json.loads((Path(__file__).parent.parent / "data/achievements.json").read_text())
# One marker per kind of result. A status that isn't listed here stops the build, so nothing gets oversold by accident.
MARKS = {
    "Winner": "star", "Award recipient": "star", "Finalist": "ring", "Milestone completed": "check",
    "Project submitted": "up", "Participant": "dot",
}
ON_LIGHT = {"#34D399": "#059669", "#38BDF8": "#0284C7", "#A78BFA": "#7C3AED", "#FB7185": "#E11D48", "#FBBF24": "#B45309"}


def mark(t, status, c, r):
    line = f'fill="none" stroke="{c}" stroke-width="{n(r * .24)}" stroke-linecap="round" stroke-linejoin="round"'
    out = f'<circle r="{n(r)}" fill="{t["bg"]}" stroke="{c}" stroke-width="{n(r * .2)}"/>'
    kind = MARKS[status]
    if kind == "star":
        pts = [(q * math.sin(k * math.pi / 5), -q * math.cos(k * math.pi / 5)) for k in range(10) for q in [r * (.62 if k % 2 == 0 else .28)]]
        return f'<circle r="{n(r)}" fill="{c}"/><path d="M{"L".join(f"{n(x)} {n(y)}" for x, y in pts)}z" fill="{t["bg"]}" stroke="{t["bg"]}" stroke-width="1.5" stroke-linejoin="round"/>'
    if kind == "check":
        return out + f'<path d="M{n(-r * .4)} 0L{n(-r * .1)} {n(r * .32)}L{n(r * .42)} {n(-r * .3)}" {line}/>'
    if kind == "up":
        return out + f'<path d="M0 {n(r * .42)}V{n(-r * .4)}M{n(-r * .34)} {n(-r * .06)}L0 {n(-r * .4)}L{n(r * .34)} {n(-r * .06)}" {line}/>'
    return out + f'<circle r="{n(r * (.36 if kind == "dot" else .55))}" fill="{c if kind == "dot" else "none"}" stroke="{c}" stroke-width="{0 if kind == "dot" else n(r * .2)}"/>'


def pin(t, s, x, y, e, r, at):
    c = e["color"] if t["bg"] == "#0D1117" else ON_LIGHT[e["color"]]
    bump = s.at({(0, at): "transform:none", at + 3: "transform:scale(1.16)", (at + 9, 100): "transform:none"}, ease="ease-out")
    return s.ring(x, y, r, c, at, at + 13, 2.1, 2.4) + f'<g transform="translate({n(x)} {n(y)})"><g{bump}>{mark(t, e["status"], c, r)}</g></g>'


NBSP = "~"  # keeps a month with its year


def wrap(s, width, size):
    rows = [""]
    for word in s.split(" "):
        longer = f"{rows[-1]} {word}".strip()
        if measure(longer.replace(NBSP, " "), size) <= width:
            rows[-1] = longer
        else:
            rows.append(word)
    return [r.removesuffix(" ·").replace(NBSP, " ") for r in rows]


def summary():
    return "Timeline. " + ". ".join(f"{e['date']}: {e['event']}, {e['status'].lower()}, {e['project']}" for e in EVENTS) + "."


def desktop(theme):
    t, w, h, s = THEMES[theme], 1200, 340, Story(14, 0)
    step = w / len(EVENTS)
    xs = [30 + step * i for i in range(len(EVENTS))]
    peak = next(i for i, e in enumerate(EVENTS) if e.get("top"))
    px, base = xs[peak], 206

    def ground(x, k=0):
        rise = 150 * math.exp(-((x - px) / (92 + 9 * k)) ** 2) + 26 * math.exp(-((x - xs[-1]) / 120) ** 2)
        return base - rise * (1 - k * .115) - 13 * noise(x / 120, k * .22, 61) * (1 - .06 * k) + k * 5

    ridge = [[(x, ground(x, k)) for x in range(-10, w + 20, 10)] for k in range(8)]
    c = "#34D399" if theme == "dark" else "#059669"
    out = (f'<defs><linearGradient id="hill" x2="0" y2="1"><stop stop-color="{c}" stop-opacity=".2"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></linearGradient>'
           f'<linearGradient id="r" gradientUnits="userSpaceOnUse" x1="0" x2="{w}" y1="0" y2="0"><stop stop-color="{t["violet"]}" stop-opacity=".2"/><stop offset=".08" stop-color="{t["violet"]}"/>'
           f'<stop offset="{px / w:.3f}" stop-color="{c}"/><stop offset=".7" stop-color="{t["sky"]}"/><stop offset="1" stop-color="{t["sky"]}" stop-opacity=".3"/></linearGradient></defs>')
    line = smooth(ridge[0], 8)
    out += f'<path d="{line}V{base + 24}H-10z" fill="url(#hill)"/>'
    for k in range(7, 0, -1):
        out += f'<path d="{smooth(ridge[k], 8)}" fill="none" stroke="url(#r)" stroke-width="1.3" opacity="{.42 - .045 * k:.2f}"/>'
    out += f'<path d="{line}" fill="none" stroke="url(#r)" stroke-width="3"/>' + s.run(line, t["sky"], 2, 80, t["head"], 3.4, 7)
    lengths = [0]
    for a, b in zip(ridge[0], ridge[0][1:]):
        lengths.append(lengths[-1] + math.dist(a, b))
    for i, (x, e) in enumerate(zip(xs, EVENTS)):
        y = ground(x)
        at = 2 + 78 * lengths[min(range(len(ridge[0])), key=lambda j: abs(ridge[0][j][0] - x))] / lengths[-1]
        out += pin(t, s, x, y, e, 24 if i == peak else 14, at)
        if i == peak:
            out += (text(e["event"], x + 44, y - 4, 36, t["ink"], "display") + text(e["host"], x + 45, y + 26, 19, t["dim"]))
        lx, ly = x - 14, 254
        color = e["color"] if theme == "dark" else ON_LIGHT[e["color"]]
        out += (f'<path d="M{n(x)} {n(y + (30 if i == peak else 19))}V{ly - 26}" stroke="{t["line"]}" stroke-width="1.6" stroke-dasharray="2 5" stroke-linecap="round"/>'
                + text(e["status"], lx, ly, 17.5, color, "strong"))
        rows = [] if i == peak else wrap(e["event"], step - 24, 17.5)
        for j, row in enumerate(rows + wrap(f"{e['project']} · {e['date'].replace(' ', NBSP)}", step - 24, 17.5)):
            out += text(row, lx, ly + 26 * (j + 1), 17.5, t["ink"] if j < len(rows) else t["dim"])
    return svg(w, h, summary(), motion(s) + out)


def mobile(theme):
    t, w, s = THEMES[theme], 640, Story(14, 0)
    top = next(e for e in EVENTS if e.get("top"))
    rest = [e for e in reversed(EVENTS) if e is not top]
    h, x = 218 + len(rest) * 92, 30
    c = top["color"] if theme == "dark" else ON_LIGHT[top["color"]]
    out = (f'<rect x="1.5" y="1.5" width="{w - 3}" height="158" rx="22" fill="{c}" fill-opacity=".1" stroke="{c}" stroke-opacity=".5" stroke-width="2.5"/>'
           + pin(t, s, 66, 80, top, 34, 3) + text(top["event"], 124, 62, 40, t["ink"], "display")
           + text(top["host"], 125, 98, 26, t["dim"]) + text(f"{top['status']} · {top['project']} · {top['date']}", 125, 134, 24, c))
    ys = [222 + i * 92 for i in range(len(rest))]
    line = f"M{x} {ys[0]}V{ys[-1]}"
    out += f'<path d="{line}" stroke="{t["line"]}" stroke-width="3"/>' + s.run(line, t["sky"], 12, 80, t["head"], 4, 14)
    for i, (y, e) in enumerate(zip(ys, rest)):
        color = e["color"] if theme == "dark" else ON_LIGHT[e["color"]]
        out += (pin(t, s, x, y, e, 19, 12 + 68 * i / (len(rest) - 1)) + text(fit(e["event"], 400, 29, "strong"), 76, y, 29, t["ink"], "strong")
                + text(e["status"], 76, y + 34, 25, color) + text(e["project"], 76 + measure(e["status"], 25) + 16, y + 34, 25, t["dim"])
                + text(e["date"], w, y, 24, t["dim"], "mono", "end"))
    return svg(w, h, summary(), motion(s) + out)

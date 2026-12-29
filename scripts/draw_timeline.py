"""Hackathons and awards on one line. The award stands above it, everything else sits on it."""
import json
from pathlib import Path

from draw_brand import THEMES, plate
from svgkit import Story, fit, measure, n, text

EVENTS = json.loads((Path(__file__).parent.parent / "data/achievements.json").read_text())
# How full the mark is for each kind of result. A status that isn't listed here stops the build, so nothing gets oversold by accident.
MARKS = {"Winner": "award", "Award recipient": "award", "Finalist": "full", "Milestone completed": "full", "Project submitted": "half", "Participant": "open"}


def mark(t, status, x, y, r):
    kind = MARKS[status]
    c = t["accent"] if kind == "award" else t["ink"]
    out = f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{c if kind in ("award", "full") else t["plate"]}" stroke="{c}" stroke-width="2"/>'
    return out + (f'<path d="M{n(x)} {n(y - r)}a{n(r)} {n(r)} 0 0 0 0 {n(2 * r)}z" fill="{c}"/>' if kind == "half" else "")


def wrap(s, width, size):
    rows = [""]
    for word in s.split(" "):
        longer = f"{rows[-1]} {word}".strip()
        if measure(longer, size) <= width:
            rows[-1] = longer
        else:
            rows.append(word)
    return rows


def summary():
    return "Timeline. " + ". ".join(f"{e['date']}: {e['event']}, {e['status'].lower()}, {e['project']}" for e in EVENTS) + "."


def desktop(theme):
    t, w, h, s = THEMES[theme], 1200, 420, Story(14, 0)
    step, axis = 1130 / len(EVENTS), 236
    out = f'<path d="M0 {axis}H{w}" stroke="{t["mid"]}" stroke-width="1.4"/>' + s.run(f"M0 {axis}H{w}", t["ink"], 4, 60, t["ink"], 2, 9)
    for i, e in enumerate(EVENTS):
        x = 52 + step * i
        top = e.get("top")
        if top:
            out += (f'<path d="M{n(x)} {axis}V58" stroke="{t["accent"]}" stroke-width="2.5"/>' + s.run(f"M{n(x)} {axis}V58", t["accent"], 24, 40, t["ink"], 2.5, 20)
                    + text(e["event"], x + 26, 112, 72, t["ink"], "light", track=-1.5) + text(e["host"], x + 30, 150, 23, t["mid"]))
        out += s.ring(x, axis, 9, t["accent"] if top else t["ink"], 4 + 56 * x / w, 18 + 56 * x / w, 2.6, 1.6) + mark(t, e["status"], x, axis, 11 if top else 7)
        y = axis + 48
        out += text(e["status"], x - 8, y, 17.5, t["accent"] if top else t["ink"], "strong")
        rows = ([] if top else wrap(e["event"], step - 22, 19)) + [e["project"]]
        for j, row in enumerate(rows):
            out += text(row, x - 8, y + 28 * (j + 1), 19, t["ink"])
        out += text(e["date"], x - 8, y + 28 * (len(rows) + 1), 19, t["mid"])
    return plate(t, w, h, summary(), out, "", s)


def mobile(theme):
    t, w, s = THEMES[theme], 640, Story(14, 0)
    top = next(e for e in EVENTS if e.get("top"))
    rest = [e for e in reversed(EVENTS) if e is not top]
    first, row = 302, 96
    h, x = first + row * (len(rest) - 1) + 76, 48
    out = (f'<path d="M{x} 44V{first - 50}" stroke="{t["accent"]}" stroke-width="4"/>' + text(top["event"], 80, 98, 68, t["ink"], "light", track=-1.5) + text(top["host"], 84, 142, 29, t["mid"])
           + text(top["status"], 84, 196, 28, t["accent"], "strong") + text(f"{top['project']}, {top['date']}", 84, 232, 28, t["ink"]))
    line = f"M{x} {first - 50}V{first + row * (len(rest) - 1)}"
    out += f'<path d="{line}" stroke="{t["mid"]}" stroke-width="2"/>' + s.run(line, t["ink"], 10, 80, t["ink"], 3, 12)
    for i, e in enumerate(rest):
        y = first + i * row
        out += (mark(t, e["status"], x, y - 8, 10) + text(fit(e["event"], 400, 29, "strong"), 84, y, 29, t["ink"], "strong") + text(e["date"], w - 36, y, 25, t["mid"], anchor="end")
                + text(f"{e['status']}, {e['project']}", 84, y + 36, 26, t["mid"]))
    return plate(t, w, h, summary(), out, "", s)

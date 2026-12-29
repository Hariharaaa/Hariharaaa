"""Hackathons and milestones, one row each. The award has a picture of its own, in scripts/draw_posters.py."""
import json
from pathlib import Path

from draw_brand import THEMES, plate
from svgkit import Story, n, text

EVENTS = json.loads((Path(__file__).parent.parent / "data/achievements.json").read_text())
# How full the mark is for each kind of result. A status that isn't listed here stops the build, so nothing gets oversold by accident.
MARKS = {"Winner": "award", "Award recipient": "award", "Finalist": "full", "Milestone completed": "full", "Project submitted": "half", "Participant": "open"}


def mark(t, status, x, y, r):
    kind = MARKS[status]
    c = t["accent"] if kind == "award" else t["ink"]
    out = f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{c if kind in ("award", "full") else t["plate"]}" stroke="{c}" stroke-width="2"/>'
    return out + (f'<path d="M{n(x)} {n(y - r)}a{n(r)} {n(r)} 0 0 0 0 {n(2 * r)}z" fill="{c}"/>' if kind == "half" else "")


def summary():
    return "Timeline. " + ". ".join(f"{e['date']}: {e['event']}, {e['status'].lower()}, {e['project']}" for e in EVENTS if not e.get("top")) + "."


REST = [e for e in reversed(EVENTS) if not e.get("top")]  # newest first


def desktop(theme):
    """One row for each event, in columns. How full the mark is says what kind of result it was."""
    t, w, row, s = THEMES[theme], 1200, 60, Story(14, 0)
    h, x = 28 + row * len(REST), 218
    line = f"M{x} 44V{44 + row * (len(REST) - 1)}"
    out = f'<path d="{line}" stroke="{t["faint"]}" stroke-width="1.4"/>' + s.run(line, t["ink"], 10, 80, t["ink"], 2, 12)
    for i, e in enumerate(REST):
        y = 44 + i * row
        if i:
            out += f'<path d="M{x + 34} {y - row / 2}H{w - 44}" stroke="{t["line"]}" stroke-width="1.4"/>'
        out += text(e["date"], 44, y + 7, 19, t["mid"]) + mark(t, e["status"], x, y, 7.5) + text(e["event"], x + 36, y + 7, 21, t["ink"], "strong") + text(e["status"], 640, y + 7, 19, t["mid"]) + text(e["project"], 910, y + 7, 19, t["ink"])
    return plate(t, w, h, summary(), out, "", s)


def mobile(theme):
    t, w, row, s = THEMES[theme], 640, 104, Story(14, 0)
    h, x = 24 + row * len(REST), 50
    line = f"M{x} 56V{56 + row * (len(REST) - 1)}"
    out = f'<path d="{line}" stroke="{t["faint"]}" stroke-width="2"/>' + s.run(line, t["ink"], 10, 80, t["ink"], 2, 12)
    for i, e in enumerate(REST):
        y = 56 + i * row
        out += mark(t, e["status"], x, y, 10) + text(e["event"], x + 34, y + 3, 29, t["ink"], "strong") + text(e["date"], w - 34, y + 3, 25, t["mid"], anchor="end") + text(f"{e['status']}, {e['project']}", x + 34, y + 41, 26, t["mid"])
    return plate(t, w, h, summary(), out, "", s)

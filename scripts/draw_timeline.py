"""Awards and hackathons. The award gets a seal of its own, everything else sits on a line beside it."""
import json
import math
from pathlib import Path

from draw_brand import THEMES, plate
from svgkit import Story, n, smooth, text

EVENTS = json.loads((Path(__file__).parent.parent / "data/achievements.json").read_text())
# How full the mark is for each kind of result. A status that isn't listed here stops the build, so nothing gets oversold by accident.
MARKS = {"Winner": "award", "Award recipient": "award", "Finalist": "full", "Milestone completed": "full", "Project submitted": "half", "Participant": "open"}


def mark(t, status, x, y, r):
    kind = MARKS[status]
    c = t["accent"] if kind == "award" else t["ink"]
    out = f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{c if kind in ("award", "full") else t["plate"]}" stroke="{c}" stroke-width="2"/>'
    return out + (f'<path d="M{n(x)} {n(y - r)}a{n(r)} {n(r)} 0 0 0 0 {n(2 * r)}z" fill="{c}"/>' if kind == "half" else "")


def summary():
    return "Timeline. " + ". ".join(f"{e['date']}: {e['event']}, {e['status'].lower()}, {e['project']}" for e in EVENTS) + "."


def seal(t, x, y, r):
    """Engraved like a banknote: one curve wound round a circle. It only ever stands for a real award."""
    out = ""
    for inner, outer, petals, turns in ((.66, 1, 18, 4), (.40, .72, 12, 4), (.18, .40, 8, 3)):
        for k in range(turns):
            pts = []
            for i in range(petals * 10 + 1):
                a = math.tau * i / (petals * 10)
                q = r * ((inner + outer) / 2 + (outer - inner) / 2 * math.sin(petals * a + math.tau * k / turns))
                pts.append((x + q * math.cos(a), y + q * math.sin(a)))
            out += smooth(pts, 1.5)
    return f'<path d="{out}" fill="none" stroke="{t["accent"]}" stroke-width="1" opacity=".85"/><circle cx="{x}" cy="{y}" r="{n(r * .11)}" fill="{t["accent"]}"/>'


def award(t, s, x, y, r, tx, size):
    top = next(e for e in EVENTS if e.get("top"))
    turn = s.at({0: "transform:rotate(0)", 100: "transform:rotate(360deg)"}, dur=160, ease="linear", delay=0)
    small = size * .37
    return (f'<g transform="translate({x} {y})"><g{turn}>{seal(t, 0, 0, r)}</g></g>' + text(top["status"], tx + 2, y - size * .86, small, t["accent"], "strong")
            + text(top["event"], tx, y + size * .22, size, t["ink"], "light", track=-size / 45) + text(top["host"], tx + 2, y + size * .86, small, t["mid"])
            + text(f"{top['project']}, {top['date']}", tx + 2, y + size * 1.4, small, t["ink"]))


def rows(t, s, x, y, right, step, size):
    """Everything else, newest first, on one line. How full the mark is says what kind of result it was."""
    rest = [e for e in reversed(EVENTS) if not e.get("top")]
    line = f"M{x} {y}V{n(y + step * (len(rest) - 1))}"
    out = f'<path d="{line}" stroke="{t["mid"]}" stroke-width="1.5"/>' + s.run(line, t["ink"], 10, 80, t["ink"], 2, 12)
    for i, e in enumerate(rest):
        yy = y + i * step
        out += (mark(t, e["status"], x, yy, size * .36) + text(e["event"], x + size * 1.4, yy + size * .1, size, t["ink"], "strong") + text(e["date"], right, yy + size * .1, size * .9, t["mid"], anchor="end")
                + text(f"{e['status']}, {e['project']}", x + size * 1.4, yy + size * 1.36, size * .92, t["mid"]))
    return out


def desktop(theme):
    t, w, h, s = THEMES[theme], 1200, 400, Story(14, 0)
    out = award(t, s, 152, 200, 108, 296, 54) + f'<path d="M700 44V{h - 44}" stroke="{t["line"]}" stroke-width="1.5"/>' + rows(t, s, 752, 62, 1156, 65, 21)
    return plate(t, w, h, summary(), out, "", s)


def mobile(theme):
    t, w, h, s = THEMES[theme], 640, 980, Story(14, 0)
    out = f'<g transform="translate(0 0)">{award(t, s, 320, 190, 146, -900, 10)}</g>'
    top = next(e for e in EVENTS if e.get("top"))
    out += (text(top["status"], 38, 398, 28, t["accent"], "strong") + text(top["event"], 35, 466, 72, t["ink"], "light", track=-1.6)
            + text(f"{top['host']}. {top['project']}, {top['date']}", 38, 512, 25, t["mid"]) + f'<path d="M36 556H{w - 36}" stroke="{t["line"]}" stroke-width="2"/>' + rows(t, s, 50, 606, w - 36, 78, 28))
    return plate(t, w, h, summary(), out, "", s)

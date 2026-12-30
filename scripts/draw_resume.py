"""The resume as a mission dossier: a lit timeline, the crew's education and builds, and the medals. All of it comes from data/resume.json."""
import json
from pathlib import Path

from draw_activity import GLOW
from draw_space import CYAN, LINE, ORANGE, SPACE, TITAN, WHITE, clean, label, medal, panel, para, stars, wrap
from svgkit import Story, measure, n, text

R = json.loads((Path(__file__).parent.parent / "data/resume.json").read_text())


def words():
    jobs = " ".join(f"{e['title']}, {e['at']}, {e['when']}: {'; '.join(e['points'])}." for e in R["experience"])
    study = R["education"]
    return (f"Resume of {R['name']}, {R['role']}, {R['place']}. Experience. {jobs} Education. {study['title']}, {study['subject']}, {study['at']}, {study['when']}, {study['grade']}. "
            f"Projects. {' '.join(f'{a}: {b}.' for a, b in R['projects'])} Achievements. " + " ".join(f"{a['title']}: {a['result']}{', ' + a['note'] if 'note' in a else ''}." for a in R["achievements"]))


def squared(s, x, y, size, fill, style="text"):
    """Our lettering has no small 2, so R² gets one made from the big one."""
    if "²" not in s:
        return text(s, x, y, size, fill, style)
    a, b = s.split("²", 1)
    at = x + measure(a, size, style)
    return text(a, x, y, size, fill, style) + text("2", at + size * .04, y - size * .34, size * .6, fill, style) + text(b, at + size * .42, y, size, fill, style)


def lines(s, x, y, width, size, fill=TITAN, gap=1.42):
    out = ""
    for line in wrap(s.replace("²", "2"), width, size):
        out += squared(line.replace("R2", "R²"), x, y, size, fill)
        y += size * gap
    return out, y


def timeline(s, x, y, width, size, step):
    """Each job is a waypoint. A light runs down the line and wakes them in turn."""
    out, spots = "", []
    for i, e in enumerate(R["experience"]):
        c = ORANGE if e.get("now") else CYAN
        spots.append((y - size * .5, c))
        out += text(e["title"], x + 46, y, size * 1.42, WHITE, "strong") + text(clean(e["at"]), x + 46, y + size * 1.55, size, c, "strong") + text(e["when"], x + 46 + measure(e["at"], size, "strong") + 16, y + size * 1.55, size * .95, TITAN)
        yy = y + size * 3.15
        for point in e["points"]:
            body, after = para(point, x + 68, yy, width - 68, size)
            out += f'<path d="M{x + 47} {n(yy - size * .33)}h9" stroke="{c}" stroke-width="2"/>' + body
            yy = after + size * .10
        y = yy + step
    top, low = spots[0][0], spots[-1][0]
    rail = f"M{x + 12} {n(top)}V{n(low)}"
    out = f'<path d="{rail}" stroke="{LINE}" stroke-width="3"/>' + s.run(rail, CYAN, 6, 70, WHITE, 3, 14) + out
    for i, (at, c) in enumerate(spots):
        out += (s.ring(x + 12, at, 9, c, 8 + i * 28, 30 + i * 28, 3, 2) + f'<circle cx="{x + 12}" cy="{n(at)}" r="17" fill="{c}" opacity=".14"/><circle cx="{x + 12}" cy="{n(at)}" r="9" fill="{SPACE}" stroke="{c}" stroke-width="3"/><circle cx="{x + 12}" cy="{n(at)}" r="3.6" fill="{c}"/>')
    return out, y - step


def orbit(s, cx, cy, r):
    """The degree as a transfer orbit: four years, and a small light on its way round."""
    ring = f"M{n(cx - r)} {cy}A{r} {n(r * .42)} 0 1 1 {n(cx + r)} {cy}A{r} {n(r * .42)} 0 1 1 {n(cx - r)} {cy}"
    out = f'<path d="{ring}" fill="none" stroke="{TITAN}" stroke-width="1.4" opacity=".5"/><path d="{ring}" fill="none" stroke="{CYAN}" stroke-width="2.4" stroke-linecap="round" pathLength="100" stroke-dasharray="12 88"{s.at({0: "stroke-dashoffset:0px", 100: "stroke-dashoffset:-100px"}, dur=11, delay=0, ease="linear")}/>'
    return out + f'<circle cx="{cx}" cy="{cy}" r="{n(r * .24)}" fill="url(#world)"/><circle cx="{cx}" cy="{cy}" r="{n(r * .30)}" fill="none" stroke="{CYAN}" stroke-width="1" opacity=".35"/>'


def school(s, x, y, width, size, r):
    e = R["education"]
    out = text(e["title"], x, y, size * 1.3, WHITE, "strong") + text(e["subject"], x, y + size * 1.6, size, WHITE) + text(e["at"], x, y + size * 3.1, size, CYAN, "strong") + text(f"{e['when']} · {e['grade']}", x, y + size * 4.6, size, TITAN)
    return out + orbit(s, x + width - r - 4, y + size * 1.6, r), y + size * 4.6


def builds(x, y, width, size):
    out = ""
    for name, what in R["projects"]:
        body, after = lines(what, x, y + size * 1.5, width, size)
        out += text(name, x, y, size * 1.1, WHITE, "strong") + body
        y = after + size * .95
    return out, y


def medals(s, spots, r, size, width):
    out = ""
    for i, (a, (x, y)) in enumerate(zip(R["achievements"], spots)):
        out += medal(a["medal"], x, y, r, s, i)
        body, after = para(a["title"], x, y + r * 1.72, width, size, WHITE, "strong", 1.3, "middle")
        hot = ORANGE if i == 0 else CYAN
        out += body + text(a["result"], x, after + size * .15, size * .95, hot, "strong", "middle") + (text(a["note"], x, after + size * 1.5, size * .92, TITAN, anchor="middle") if "note" in a else "")
    return out


DEFS = GLOW + '<radialGradient id="world" cx=".34" cy=".3" r=".85"><stop stop-color="#8FC2FF"/><stop offset=".45" stop-color="#2B62C9"/><stop offset="1" stop-color="#050B1C"/></radialGradient>'


def head(x, y, big, small):
    return text(R["name"], x, y, big, WHITE, "display") + text(f"{R['role']} · {R['place']}", x + 2, y + small * 1.9, small, TITAN)


def desktop():
    w, s = 1200, Story(16, 88)
    out = f'<ellipse cx="960" cy="120" rx="520" ry="260" fill="url(#haze)" opacity=".18"/>' + head(48, 104, 58, 22)
    out += label("Mission dossier", w - 48, 76, 16, anchor="end") + f'<path d="M48 186H{w - 48}M640 226V880" stroke="{LINE}" stroke-width="1.5"/>'
    out += label("Experience", 48, 240, 16)
    jobs, _ = timeline(s, 48, 300, 540, 19.5, 46)
    study, y = school(s, 690, 300, 462, 19.5, 62)
    out += jobs + label("Education", 690, 240, 16) + study
    out += f'<path d="M690 {n(y + 34)}H{w - 48}" stroke="{LINE}" stroke-width="1.5"/>' + label("Resume projects", 690, y + 78, 16)
    work, _ = builds(690, y + 124, 462, 19)
    out += work + f'<path d="M48 916H{w - 48}" stroke="{LINE}" stroke-width="1.5"/>' + label("Achievements", 48, 962, 16)
    out += medals(s, [(156 + i * 222, 1060) for i in range(5)], 56, 19, 196)
    return panel(w, 1290, words(), stars(w, 180, 22, 31, s=s) + out, DEFS, s)


def mobile():
    w, s = 640, Story(16, 88)
    out = f'<ellipse cx="480" cy="120" rx="380" ry="240" fill="url(#haze)" opacity=".2"/>' + label("Mission dossier", 36, 74, 21) + text(R["name"], 34, 138, 54, WHITE, "display") + text(R["role"], 36, 184, 27, TITAN) + text(R["place"], 36, 222, 27, TITAN)
    rule = lambda y: f'<path d="M36 {n(y)}H{w - 36}" stroke="{LINE}" stroke-width="2"/>'
    out += rule(258) + label("Experience", 36, 312, 21)
    jobs, y = timeline(s, 36, 378, w - 72, 26, 56)
    out += jobs + rule(y + 26) + label("Education", 36, y + 80, 21)
    study, y = school(s, 36, y + 138, w - 72, 26, 64)
    out += study + rule(y + 46) + label("Resume projects", 36, y + 100, 21)
    work, y = builds(36, y + 156, w - 72, 26)
    out += work + rule(y + 4) + label("Achievements", 36, y + 58, 21)
    top = y + 158
    spots = [(320, top), (180, top + 330), (460, top + 330), (180, top + 660), (460, top + 660)]
    out += medals(s, spots, 66, 25, 256)
    return panel(w, round(top + 930), words(), stars(w, 250, 16, 31, s=s) + out, DEFS, s)

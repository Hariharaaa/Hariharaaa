"""The trophy shelf and the resume on its drafting table. What they say comes from data/resume.json."""
import json
from pathlib import Path

from draw_workshop import AMBER, ORANGE, WHITE, film, label, lamp, panel, para, rule, shade, shrink, signal, wrap
from svgkit import Story, measure, n, text

R = json.loads((Path(__file__).parent.parent / "data/resume.json").read_text())
SIZE = (1200, 560)  # of both films


# ---- the shelf ---------------------------------------------------------------------------------------------

SHELF = ("moon", "metro", "gold", "shield", "n5")  # from left to right, as in blender/workshop/achievements.py
SPOTS, COLUMNS = (159, 347, 540, 740, 946), (161, 380, 600, 820, 1039)  # where they stand in the film, and their words under it


def trophy_words():
    return ("The trophy workshop. A robotic arm sets five machined medals on a shelf. " + " ".join(f"{a['title']}: {a['result']}{', ' + a['note'] if 'note' in a else ''}." for a in R["achievements"]))


def won(a):
    """Only what was won is orange."""
    return a["medal"] == "gold"


def shelf(T, phone=False):
    s, by = Story(12, 0), {a["medal"]: a for a in R["achievements"]}
    if phone:
        w, art, row = 640, 330, 176
        out = film(T, "trophies", (0, 0, w, art), SIZE, (30, 24, 1040, 536)).replace("<image", '<image id="shelf"', 1)
        out += f'<rect y="{art - 2}" width="{w}" height="3" fill="{ORANGE}"/>'
        for i, a in enumerate(R["achievements"]):  # the most important first, each beside a close look at its medal
            y = art + 26 + i * row
            out += f'<svg x="36" y="{y}" width="140" height="140" viewBox="{SPOTS[SHELF.index(a["medal"])] - 95} 205 190 190"><rect x="-999" y="-999" width="3999" height="3999" fill="#0E1013"/><use href="#shelf"/></svg><rect x="36" y="{y}" width="140" height="140" rx="14" fill="none" stroke="{ORANGE if won(a) else T.soft}" stroke-width="2.400"/>'
            words, yy = para(a["title"], 204, y + 36, 396, 28, T.ink, "strong", 1.22)
            out += words + text(a["result"], 204, yy + 2, 26, T.hot if won(a) else T.ink) + (text(a["note"], 204, yy + 36, 25, T.soft) if "note" in a else "")
        return panel(T, w, art + 26 + 5 * row + 6, trophy_words(), out, "", s)
    w, art = 1200, 560
    out = film(T, "trophies", (0, 0, w, art), SIZE) + f'<rect y="{art - 2}" width="{w}" height="3" fill="{ORANGE}"/>'
    for medal, x in zip(SHELF, COLUMNS):
        a = by[medal]
        words, y = para(a["title"], x, art + 48, 208, 20.5, T.ink, "strong", 1.24, "middle")
        y = max(y, art + 48 + 2 * 20.5 * 1.24)
        out += words + text(a["result"], x, y + 6, shrink(a["result"], 208, 20, "strong"), T.hot if won(a) else T.ink, "strong", "middle") + (text(a["note"], x, y + 34, 19, T.soft, anchor="middle") if "note" in a else "")
    out += "".join(f'<path d="M{(a + b) / 2:g} {art + 30}V{art + 158}" stroke="{T.line}" stroke-width="1.600"/>' for a, b in zip(COLUMNS, COLUMNS[1:]))
    return panel(T, w, art + 184, trophy_words(), out, "", s)


# ---- the resume ----------------------------------------------------------------------------------------------

def words():
    jobs = " ".join(f"{e['title']}, {e['at']}, {e['when']}: {'; '.join(e['points'])}." for e in R["experience"])
    study = R["education"]
    return (f"Resume of {R['name']}, {R['role']}, {R['place']}, on a drafting table where a machine draws the plan of the Intelligence Core. Experience. {jobs} Education. {study['title']}, {study['subject']}, {study['at']}, {study['when']}, {study['grade']}. "
            f"Projects. {' '.join(f'{a}: {b}.' for a, b in R['projects'])}")


def squared(s, x, y, size, fill, style="text"):
    """Our lettering has no small 2, so R² gets one made from the big one."""
    if "²" not in s:
        return text(s, x, y, size, fill, style)
    a, b = s.split("²", 1)
    at = x + measure(a, size, style)
    return text(a, x, y, size, fill, style) + text("2", at + size * .04, y - size * .34, size * .6, fill, style) + text(b, at + size * .42, y, size, fill, style)


def lines(s, x, y, width, size, fill, gap=1.42):
    out = ""
    for line in wrap(s.replace("²", "2"), width, size):
        out += squared(line.replace("R2", "R²"), x, y, size, fill)
        y += size * gap
    return out, y


def sheet(T, x, y, w, h):
    """Drawing paper: a fine grid, a double border with fold marks, and the steel clip that holds it."""
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{n(h)}" fill="{"#15181C" if T.dark else "#FBFBFC"}"/><rect x="{x}" y="{y}" width="{w}" height="{n(h)}" fill="url(#grid)"/>'
    out += f'<rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="{n(h - 2)}" fill="none" stroke="{T.soft}" stroke-width="1.400"/><rect x="{x + 13}" y="{y + 13}" width="{w - 26}" height="{n(h - 26)}" fill="none" stroke="{T.soft}" stroke-width="2.200"/>'
    cx = x + w / 2
    out += "".join(f'<path d="M{n(a)} {n(b)}{d}" stroke="{T.soft}" stroke-width="1.400"/>' for a, b, d in ((cx, y + h - 13, "v13"), (x, y + h / 2, "h13"), (x + w - 13, y + h / 2, "h13")))
    out += (f'<rect x="{n(cx - 120)}" y="{y - 17}" width="240" height="34" rx="6" fill="url(#mt)" stroke="{T.back if T.dark else "#8A9199"}" stroke-width="1.400"/><path d="M{n(cx - 114)} {y - 15}h228" stroke="#fff" stroke-opacity=".5" stroke-width="1.300"/><path d="M{n(cx - 120)} {y + 12}h240" stroke="{ORANGE}" stroke-width="2.200"/>'
            + "".join(f'<circle cx="{n(cx + i * 96)}" cy="{y - 2}" r="6" fill="#101215" stroke="{T.shine}" stroke-width="1.200"/>' for i in (-1, 1)))
    return out + rule(T, x + 13, y + 13, w / 2 - 146, 9, False, .8) + rule(T, cx + 133, y + 13, w / 2 - 146, 9, False, .8)


def grid(T):
    return f'<pattern id="grid" width="100" height="100" patternUnits="userSpaceOnUse"><path d="M0 20H100M0 40H100M0 60H100M0 80H100M20 0V100M40 0V100M60 0V100M80 0V100" stroke="{T.soft}" stroke-width=".6" opacity=".16"/><path d="M0 0H100M0 0V100" stroke="{T.soft}" stroke-width="1" opacity=".26"/></pattern>'


def heading(T, s, word, x, y, w, size):
    """A section of the plan, with its dimension line."""
    at = x + measure(word.upper(), size, "monob") + len(word) * size * .06 + 16
    k = y - size * .36
    return label(word, x, y, size, T.hot) + f'<path d="M{n(at)} {n(k)}H{n(x + w)}M{n(at)} {n(k - 6)}v12M{n(x + w)} {n(k - 6)}v12" stroke="{T.hot}" stroke-width="1.500" opacity=".7"/>'


def timeline(T, s, x, y, width, size, step):
    """Each job is a node. A pen runs down the line and lights them in turn."""
    out, spots = "", []
    for i, e in enumerate(R["experience"]):
        spots.append(y - size * .5)
        out += text(e["title"], x + 50, y, size * 1.42, T.ink, "strong") + text(e["at"], x + 50, y + size * 1.6, size, T.hot, "strong")
        beside = x + 50 + measure(e["at"], size, "strong") + 16
        if beside + measure(e["when"], size * .95) > x + width:  # no room next to the name, so under it
            beside, y = x + 50, y + size * 1.4
        out += text(e["when"], beside, y + size * 1.6, size * .95, T.soft)
        yy = y + size * 3.2
        for point in e["points"]:
            body, after = para(point, x + 74, yy, width - 74, size, T.soft)
            out += f'<path d="M{x + 51} {n(yy - size * .33)}h11" stroke="{T.hot}" stroke-width="2.200"/>' + body
            yy = after + size * .10
        y = yy + step
    top, low = spots[0], spots[-1]
    rail = f"M{x + 14} {n(top)}V{n(low)}"
    line = f'<path d="{rail}" stroke="{T.soft}" stroke-width="2.400" stroke-dasharray="14 5 3 5"/>' + s.run(rail, ORANGE, 8, 70, WHITE, 3.4, 12)
    for i, at in enumerate(spots):
        line += f'<circle cx="{x + 14}" cy="{n(at)}" r="17" fill="{"#15181C" if T.dark else "#FBFBFC"}" stroke="{T.soft}" stroke-width="1.500"/><path d="M{x - 9} {n(at)}h46M{x + 14} {n(at - 23)}v46" stroke="{T.soft}" stroke-width="1.100" opacity=".7"/>' + signal(s, x + 14, at, ORANGE if i == 0 else AMBER, 8 + i * 30, 12 + i * 30, 6.5)
    return line + out, y - step


def school(T, s, x, y, width, size):
    """The degree, on a four-year rule."""
    e = R["education"]
    out = text(e["title"], x, y, size * 1.42, T.ink, "strong") + text(e["subject"], x, y + size * 1.6, size, T.ink) + text(e["at"], x, y + size * 3.1, size, T.hot, "strong") + text(e["grade"], x + width, y + (0 if measure(e["title"], size * 1.42, "strong") + measure(e["grade"], size * 1.2, "strong") < width else size * 1.6), size * 1.2, T.ink, "strong", "end")
    first, last = (int(v) for v in e["when"].split(" to "))
    y += size * 5.1
    at = lambda i: x + 10 + i * (width - 20) / (last - first)
    out += f'<path d="M{n(at(0))} {n(y)}H{n(at(last - first))}" stroke="{T.soft}" stroke-width="2"/>' + s.run(f"M{n(at(0))} {n(y)}H{n(at(last - first))}", ORANGE, 10, 60, WHITE, 3)
    for i in range(last - first + 1):
        out += f'<path d="M{n(at(i))} {n(y - 10)}v20" stroke="{T.soft}" stroke-width="2"/>' + text(str(first + i), at(i), y + size * 1.9, size * .95, T.ink if i in (0, last - first) else T.soft, "strong" if i in (0, last - first) else "text", "start" if i == 0 else "end" if i == last - first else "middle")
    return out, y + size * 1.9


def builds(T, x, y, width, size):
    out = ""
    for name, what in R["projects"]:
        body, after = lines(what, x, y + size * 1.5, width, size, T.soft)
        out += text(name, x, y, size * 1.14, T.ink, "strong") + body
        y = after + size * .95
    return out, y


def desktop(T):
    w, s, art = 1200, Story(16, 88), 512
    out = film(T, "drafting", (0, 0, w, art), SIZE, (0, 30, 1200, 512)) + f'<rect y="{art - 2}" width="{w}" height="3" fill="{ORANGE}"/>'
    x, top, wide = 36, art + 50, w - 72
    left, right, col, size = x + 44, 676, 520, 20
    y = top + 118
    head = text(R["name"], left - 2, y, 62, T.ink, "display") + text(f"{R['role']}, {R['place']}", left, y + 42, 23, T.soft)
    y += 100
    jobs, low = timeline(T, s, left, y + 66, col, size, 40)
    study, yy = school(T, s, right, y + 66, w - 80 - right, size)
    work, foot = builds(T, right, yy + 128, w - 80 - right, 19.5)
    body = head + heading(T, s, "Experience", left, y, col - 20, 17) + jobs + heading(T, s, "Education", right, y, w - 80 - right, 17) + study + heading(T, s, "Projects", right, yy + 66, w - 80 - right, 17) + work
    h = max(low, foot) + 24 - top
    return panel(T, w, top + h + 36, words(), out + sheet(T, x, top, wide, h) + body, grid(T), s)


def mobile(T):
    w, s, art = 640, Story(16, 88), 360
    out = film(T, "drafting", (0, 0, w, art), SIZE, (190, 30, 900, 506)) + f'<rect y="{art - 2}" width="{w}" height="3" fill="{ORANGE}"/>'
    top, x, wide = art + 46, 54, 532
    y = top + 100
    body = text(R["name"], x - 2, y, shrink(R["name"], wide, 60, "display"), T.ink, "display") + text(R["role"], x, y + 46, shrink(R["role"], wide, 27), T.soft) + text(R["place"], x, y + 84, 27, T.soft)
    y += 154
    jobs, low = timeline(T, s, x, y + 70, wide, 26.5, 44)
    body += heading(T, s, "Experience", x, y, wide, 23) + jobs
    y = low + 40
    study, low = school(T, s, x, y + 70, wide, 26.5)
    body += heading(T, s, "Education", x, y, wide, 23) + study
    y = low + 78
    work, low = builds(T, x, y + 66, wide, 26.5)
    h = low + 10 - top
    return panel(T, w, top + h + 30, words(), out + sheet(T, 24, top, w - 48, h) + body + heading(T, s, "Projects", x, y, wide, 23) + work, grid(T), s)

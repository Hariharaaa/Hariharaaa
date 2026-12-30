"""A year of public contributions, engraved by a machine.

Every day is a square in the usual calendar grid: weeks run left to right, Sunday is at the top. The brighter a square, the more
happened that day. An engraving head travels over the calendar row by row and lights the days that have something on them. The
calendar can be read the whole time. The bed and the head are pictures from Blender (blender/workshop/places.py), everything that
depends on the numbers is drawn here, so an update takes a second and needs nothing but Python.
"""
import datetime as dt
import math

from draw_workshop import AMBER, ART, DARK, DRUM, EDGE, GREEN, LIGHT, ORANGE, WHITE, cog, data_uri, drums, label, lamp, panel, shrink
from svgkit import Story, fit, measure, n, text

LOOP, REST = 34, 95.5  # seconds, and the percentage at which the picture opens: everything lit, the head parked
START, END, PARK = 5, 88, 94  # percent: at the first square, past the last one, back home
TONES = ("#74301A", "#B8451A", ORANGE, "#FFB65C")  # few contributions to many
EMPTY, SILVER = "#22262B", "#B9BFC6"  # the bed is dark in both finishes
BEDS = {False: (11.4, 3.10, -5.28, .74, 5.28, -.94), True: (6.8, 5.40, -3.02, 1.86, 3.02, -2.12)}  # width, height and the sunk field, as in places.py


def day(s, year=False):
    d = dt.date.fromisoformat(s[:10])
    return f"{d.day} {d:%b}" + (f" {d.year}" if year else "")


def stamp(data):
    return f"{day(data['refreshed'], True)}, {data['refreshed'][11:16]} UTC"


def words(data):
    latest = f" Latest public commit: {data['commits'][0]['repo']}, {day(data['commits'][0]['date'], True)}." if data["commits"] else ""
    return (f"{data['total']} public contributions in the last 12 months, engraved on a calendar by a machine: every day is a square, and the busier the day, the brighter it glows. "
            f"{data['active']} active public repositories with {data['stars']} stars. Mostly {', '.join(name for name, _ in data['languages'] if name != 'Other')}.{latest} Last synced {stamp(data)}.")


def level(count, best):
    return min(3, int(4 * math.sqrt(count / best) - .001)) if count else -1


def calendar(data):
    """Every day with its week and its row, Sunday first, as on GitHub."""
    first = dt.date.fromisoformat(data["days"][0][0])
    lead = (first.weekday() + 1) % 7
    for date, count in data["days"]:
        d = dt.date.fromisoformat(date)
        yield d, *divmod((d - first).days + lead, 7), count


def square(x, y, r):
    return f"M{n(x - r)} {n(y - r)}h{n(2 * r)}v{n(2 * r)}h{n(-2 * r)}z"


def engraver(T, s, data, cx, cy, u, phone):
    """The machine, `u` pixels to a unit, its bed centred on cx, cy."""
    wide, high, x0, y1, x1, y0 = BEDS[phone]
    left, top, right, foot = cx + x0 * u, cy - y1 * u, cx + x1 * u, cy - y0 * u
    size, gutter = (21, 50) if phone else (15.5, 42)
    many = 27 if phone else 54  # weeks in one row of the calendar. A phone gets two half-years, one above the other
    pitch = (right - left - gutter - 8) / many
    block = 7 * pitch + size * 1.75
    space = (foot - top - block * (2 if phone else 1)) / (3 if phone else 2)
    at = lambda week, row: (left + gutter + (week % many + .5) * pitch, top + space + size * 1.75 + (week // many) * (block + space) + (row + .5) * pitch)
    days = list(calendar(data))
    best = max((c for *_, c in days), default=0) or 1

    # the calendar
    empty = months = ""
    lit = []
    for d, week, row, count in days:
        x, y = at(week, row)
        if count:
            lit.append((x, y, week // many * 7 + row, level(count, best)))
        else:
            empty += square(x, y, pitch * .39)
        if d.day <= 7 and row == 0 and week % many < many - 2:
            months += text(f"{d:%b}", x - pitch * .4, y - pitch * .5 - size * .42, size, SILVER, "mono")
    for k in range(2 if phone else 1):
        for row, word in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
            _, y = at(k * many, row)
            months += text(word, left + gutter - size * .5, y + size * .34, size * .9, SILVER, "mono", "end")
    edge = lambda d: f'<path d="{d}" fill="{EMPTY}" stroke="#050607" stroke-width="1"/>'
    part = lambda name, x, y, w, h: f'<image x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" href="{data_uri(ART / (name + T.end + ".webp"))}"/>'
    bed = part("bed-tall" if phone else "bed", cx - wide * u / 2, cy - high * u / 2, wide * u, high * u)
    bed += f'<rect x="{n(left)}" y="{n(top)}" width="{n(right - left)}" height="{n(foot - top)}" rx="{n(.05 * u)}" fill="#08090B" opacity=".55"/>'
    out = bed + months + edge(empty)

    # the way of the head: along one row, back along the next
    rows, step = (14 if phone else 7), .7
    beat = (END - START) / rows
    a, b = at(0, 0)[0] - pitch, at(many - 1, 0)[0] + pitch
    rail = cy - (y1 + .36) * u
    home = rail + .26 * u + 4  # the tool waits just above the squares
    way = [(0, a, home), (START - 2, a, home), (START, a, at(0, 0)[1])]
    for k in range(rows):
        y, t = at(k // 7 * many, k % 7)[1], START + k * beat
        far = b if k % 2 == 0 else a
        way += [(t, way[-1][1], y), (t + beat - step, far, y)]
    way += [(END + 1.4, way[-1][1], home), (PARK, a, home), (100, a, home)]
    frames = lambda css: {round(t, 2): css(x, y) for t, x, y in way}
    side, down = s.at(frames(lambda x, y: f"transform:translateX({n(x)}px)"), ease="linear"), s.at(frames(lambda x, y: f"transform:translateY({n(y)}px)"), ease="linear")

    # the days with something on them. Their colour is always there; they start to glow when the head has been
    glow, cells, hot, groups = "", ["", "", "", ""], "", {}
    for x, y, k, tone in lit:
        t = START + k * beat + (beat - step) * ((x - a) if k % 2 == 0 else (b - x)) / (b - a)
        cells[tone] += square(x, y, pitch * .39)
        groups.setdefault(round(t * 5) / 5, []).append((x, y, tone))
    for tone, d in enumerate(cells):
        out += f'<path d="{d}" fill="{TONES[tone]}" opacity=".62"/>' if d else ""
    for t, group in sorted(groups.items()):
        on = s.at({(0, t): "opacity:0", (round(t + .5, 1), 97): "opacity:1", 100: "opacity:0"}, ease="linear")
        flash = s.at({(0, t): "opacity:0", round(t + .3, 1): "opacity:1", (round(t + 2.4, 1), 100): "opacity:0"}, ease="linear")
        glow += f"<g{on}>" + "".join(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(pitch * (.8 + .28 * tone))}" fill="url(#ember)" opacity="{.28 + .2 * tone:.2f}"/><path d="{square(x, y, pitch * .39)}" fill="{TONES[tone]}"/>' for x, y, tone in group) + "</g>"
        hot += f'<g opacity="0"{flash}>' + "".join(f'<path d="{square(x, y, pitch * .39)}" fill="#FFF3DC"/><path d="M{n(x + pitch * .5)} {n(y - pitch * .3)}l{n(pitch * .5)} {n(-pitch * .35)}M{n(x - pitch * .4)} {n(y - pitch * .5)}l{n(-pitch * .4)} {n(-pitch * .45)}M{n(x + pitch * .45)} {n(y + pitch * .5)}l{n(pitch * .3)} {n(pitch * .5)}" stroke="{AMBER}" stroke-width="1.600" stroke-linecap="round"/>' for x, y, _ in group) + "</g>"
    out += glow + hot

    # the moving parts: belt, rollers, carriage, ram, tool, laser and the two pointers
    work = s.at({(0, START - 1): "opacity:0", (START, END): "opacity:1", (END + 1, 100): "opacity:0"}, ease="linear")
    turn = .115 * u  # a roller's radius
    spin = s.at(frames(lambda x, y: f"transform:rotate({n((x - a) / turn * 180 / math.pi)}deg)"), ease="linear")
    belt = f'<g clip-path="url(#rail)"><g transform="translate({n(a)})"{side}><path d="M{n(-2 * wide * u)} {n(rail)}H{n(2 * wide * u)}" stroke="#4A5058" stroke-width="{n(.055 * u)}" stroke-dasharray="{n(.028 * u)} {n(.034 * u)}"/></g></g>'
    rollers = "".join(f'<g transform="translate({n(x)} {n(rail)})"><g{spin}><path d="{cog(16, turn)}" fill="#8A929B" stroke="#15181C" stroke-width="1" fill-rule="evenodd"/><circle cy="{n(-turn * .6)}" r="{n(turn * .15)}" fill="{ORANGE}"/></g></g>' for x in (left - .17 * u, right + .17 * u))
    beam = f'<path d="M0 {n(top)}V{n(foot)}" stroke="{ORANGE}" stroke-width="1.400" opacity=".55"/>'
    mark = f'<path d="M{n(-.07 * u)} {n(foot + .02 * u)}h{n(.14 * u)}l{n(-.07 * u)} {n(-.09 * u)}z" fill="{ORANGE}"/>'
    ram = part("ram", -.6 * u, -5.6 * u, 1.2 * u, 6 * u)
    tool = f'<g opacity="0"{work}><circle r="{n(.16 * u)}" fill="url(#ember)"/><circle r="{n(.030 * u)}" fill="#FFF3DC"/></g>'
    p, q = .34 * u, .20 * u
    clamp = (f'<rect x="{n(-p)}" y="{n(rail - q)}" width="{n(2 * p)}" height="{n(2 * q)}" rx="5" fill="url(#clamp)" stroke="#0B0C0E" stroke-width="1.200"/><path d="M{n(-p + 5)} {n(rail - q + 1.5)}H{n(p - 5)}" stroke="#fff" stroke-opacity=".6" stroke-width="1.200"/><path d="M{n(-p)} {n(rail + q - 5)}H{n(p)}" stroke="{ORANGE}" stroke-width="2.400"/>'
             + "".join(f'<circle cx="{n(i * p * .72)}" cy="{n(rail + j * q * .45 - 1)}" r="{n(.032 * u)}" fill="#1A1D21"/>' for i in (-1, 1) for j in (-1, 1)))
    dial = f'<g transform="translate(0 {n(home)})"{down}><path d="M{n(left - .02 * u)} {n(-.07 * u)}v{n(.14 * u)}l{n(.09 * u)} {n(-.07 * u)}z" fill="{ORANGE}"/></g>'
    out += belt + rollers + dial + f'<g transform="translate({n(a)})"{side}><g opacity="0"{work}>{beam}</g>{mark}<g transform="translate(0 {n(home)})"{down}>{tool}{ram}</g>{clamp}</g>'
    defs = ('<radialGradient id="ember"><stop stop-color="#FF8A4A" stop-opacity=".9"/><stop offset=".4" stop-color="#FF5A1F" stop-opacity=".35"/><stop offset="1" stop-color="#FF5A1F" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="clamp" x2="0" y2="1"><stop stop-color="#D9DDE2"/><stop offset=".5" stop-color="#8A929B"/><stop offset="1" stop-color="#4A5058"/></linearGradient>'
            f'<clipPath id="rail"><rect x="{n(left - .17 * u)}" y="{n(rail - .1 * u)}" width="{n(right - left + .34 * u)}" height="{n(.2 * u)}"/></clipPath>')
    return out, defs


def key(T, data, x, y, w, size, drop=0):
    """How to read it, and the busiest day."""
    out, r = "", size * .42
    d, *_, count = max(calendar(data), key=lambda v: (v[-1], v[0]))
    at = x + w - 4 * size * 1.15 - measure("More", size) - size * .4
    out += text("Fewer", at - size * .4, y, size, T.soft, anchor="end") + text("More", x + w, y, size, T.soft, anchor="end")
    for i, tone in enumerate(TONES):
        out += f'<path d="{square(at + (i + .5) * size * 1.15, y - size * .35, r)}" fill="{tone}"/>'
    return out + (text(f"Busiest day: {count} on {day(d.isoformat())}", x, y + drop, size, T.soft) if count else "")


def languages(T, x, y, w, h, data, size, step, cols=1):
    """Four strengths of one orange. The names and numbers underneath carry the meaning."""
    out, at, names = "", x, data["languages"]
    tones = (ORANGE, "#C4481D", "#83351B", "#7E858E")
    for i, (name, share) in enumerate(names):
        c = tones[-1] if name == "Other" else tones[min(i, 2)]
        wide = (w - 3 * (len(names) - 1)) * share / 100
        if wide > 0:
            out += f'<rect x="{n(at)}" y="{n(y)}" width="{n(wide)}" height="{h}" rx="3" fill="{c}"/>'
            at += wide + 3
        each = (w - (cols - 1) * size * 1.8) / cols
        xx, yy = x + i % cols * (each + size * 1.8), y + h + size * 1.9 + i // cols * step
        out += f'<circle cx="{n(xx + size * .34)}" cy="{n(yy - size * .34)}" r="{n(size * .3)}" fill="{c}"/>' + text(name, xx + size * 1.1, yy, size, T.ink) + text(f"{share}%", xx + each, yy, size, T.soft, anchor="end")
    return out


def commits(T, data, x, y, width, size, count, gap):
    out = ""
    for i, c in enumerate(data["commits"][:count]):
        yy = y + i * gap
        out += (text(fit(c["repo"], width * .68, size, "strong"), x, yy, size, T.ink, "strong") + text(day(c["date"]), x + width, yy, size * .92, T.soft, anchor="end")
                + text(fit(c["message"], width, size * .94), x, yy + size * 1.38, size * .94, T.soft))
    return out


def count(T, s, value, what, x, y, size, small, a):
    """A mechanical counter with its name under it."""
    row, _ = drums(T, s, f"{value:,}", x, y, size, a, a + 8)
    return row + text(what, x, y + size * 1.34 + small * 1.5, small, T.soft)


def synced(T, s, data, x, y, size):
    return lamp(s, x + size * .6, y - size * .34, GREEN, size * .32) + text(f"Last synced {stamp(data)}", x + size * 1.7, y, size, T.soft)


def desktop(T, data):
    s, w, h = Story(LOOP, REST), 1200, 790
    out, defs = engraver(T, s, data, 600, 200, 101, False)
    out += key(T, data, 62, 396, 1076, 18.5) + f'<path d="M48 424H{w - 48}M452 452V{h - 74}M792 452V{h - 74}" stroke="{T.line}" stroke-width="1.600"/>'
    out += count(T, s, data["total"], "public contributions, last 12 months", 56, 456, 72, 20, 4)
    out += count(T, s, data["active"], "active public repos", 56, 612, 44, 19, 7) + count(T, s, data["stars"], "stars on them", 274, 612, 44, 19, 9)
    out += label("Languages", 486, 474, 17, T.hot) + languages(T, 486, 496, 272, 14, data, 20, 34)
    out += label("Latest public commits", 826, 474, 17, T.hot) + commits(T, data, 826, 512, 318, 20, 3, 70)
    out += synced(T, s, data, 56, h - 34, 18.5) + text("Every square is a real day. Checked every hour.", w - 56, h - 34, 18.5, T.soft, anchor="end")
    return panel(T, w, h, words(data), out, DRUM + defs, s)


def mobile(T, data):
    s, w, h = Story(LOOP, REST), 640, 1456
    out, defs = engraver(T, s, data, 320, 262, 89, True)
    out += key(T, data, 40, 550, 560, 24.5, 38) + f'<path d="M36 616H{w - 36}M36 992H{w - 36}M36 1222H{w - 36}" stroke="{T.line}" stroke-width="2"/>'
    out += count(T, s, data["total"], "public contributions, last 12 months", 40, 646, 92, 26.5, 4)
    out += count(T, s, data["active"], "active public repos", 40, 834, 62, 26.5, 7) + count(T, s, data["stars"], "stars on them", 340, 834, 62, 26.5, 9)
    out += label("Languages", 40, 1038, 23, T.hot) + languages(T, 40, 1058, 560, 18, data, 26.5, 46, 2)
    out += label("Latest public commits", 40, 1268, 23, T.hot) + commits(T, data, 40, 1314, 560, 27, 1, 0)
    out += synced(T, s, data, 40, h - 42, 24.5)
    return panel(T, w, h, words(data), out, DRUM + defs, s)


PANELS = {f"engraver{'-mobile' if draw is mobile else ''}{T.end}.svg": lambda data, draw=draw, T=T: draw(T, data) for draw in (desktop, mobile) for T in (DARK, LIGHT)}

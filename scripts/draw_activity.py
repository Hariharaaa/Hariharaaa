"""A year of public contributions as a small galaxy.

Every day is a star in the usual calendar grid: weeks run left to right, Sunday is at the top. Quiet days are dust. Busy days are
brighter, and the busiest one is orange. A craft flies through the active days in the order they happened and lights them.
"""
import datetime as dt
import math

from draw_space import ART, CYAN, FILM, GRAPHITE, LINE, ORANGE, SPACE, TITAN, WHITE, data_uri, label, panel, shade, stars
from svgkit import Story, fit, measure, mix, n, text

LOOP, FLY = 26, 78  # seconds, and the percentage of them spent flying
TONES = ("#4E7FB8", "#45B4F0", CYAN, "#D8F6FF")  # few contributions to many


def day(s, year=False):
    d = dt.date.fromisoformat(s[:10])
    return f"{d.day} {d:%b}" + (f" {d.year}" if year else "")


def stamp(data):
    return f"Synced {day(data['refreshed'], True)}, {data['refreshed'][11:16]} UTC"


def words(data):
    return (f"{data['total']} public contributions in the last 12 months, drawn as a galaxy in which every day is a star. {data['active']} active public repositories. "
            f"Mostly {', '.join(name for name, _ in data['languages'] if name != 'Other')}. {stamp(data)}.")


def level(count, best):
    return min(3, int(4 * math.sqrt(count / best) - .001)) if count else -1


def route(spots):
    """A path that bends gently through every point, and how far along it each point is, 0 to 1."""
    if len(spots) < 2:
        return "", [0] * len(spots)
    d, at, far = f"M{n(spots[0][0])} {n(spots[0][1])}", [0], 0
    for i, (a, b) in enumerate(zip(spots, spots[1:])):
        before, after = spots[max(i - 1, 0)], spots[min(i + 2, len(spots) - 1)]
        k = .16
        c = (a[0] + (b[0] - before[0]) * k, a[1] + (b[1] - before[1]) * k)
        e = (b[0] - (after[0] - a[0]) * k, b[1] - (after[1] - a[1]) * k)
        d += "C" + " ".join(f"{n(x)} {n(y)}" for x, y in (c, e, b))
        points = [tuple((1 - t) ** 3 * p + 3 * (1 - t) ** 2 * t * q + 3 * (1 - t) * t * t * r + t ** 3 * s for p, q, r, s in zip(a, c, e, b)) for t in (j / 12 for j in range(13))]
        far += sum(math.dist(p, q) for p, q in zip(points, points[1:]))
        at.append(far)
    return d, [v / (far or 1) for v in at]


def craft(size):
    """The visitor from the other pictures, seen from above. Nose along +x."""
    return (f'<g transform="scale({size})"><path d="M-15 -2.6L-34 0-15 2.6z" fill="{CYAN}" opacity=".85"/><path d="M-6 -21h9v14h-9zM-6 7h9v14h-9z" fill="#17357A" stroke="{TITAN}" stroke-width="1"/><path d="M-6 -14h9M-6 14h9M-1.5 -21v14M-1.5 7v14" stroke="{TITAN}" stroke-width=".7"/>'
            f'<path d="M-14 -6h18c8 0 13 3.4 15 6-2 2.6-7 6-15 6h-18z" fill="{WHITE}"/><path d="M-14 0h33c-2 2.6-7 6-15 6h-18z" fill="{TITAN}"/><path d="M2 -6v12" stroke="{ORANGE}" stroke-width="2.4"/><path d="M8 -3.6c3 .6 5 1.8 6.4 3-2 .4-4.4.6-6.4.6z" fill="{GRAPHITE}"/></g>')


def galaxy(data, s, grids, pitch, size):
    """grids: [(x, y, first week, weeks)]. A phone gets two half-years, one above the other."""
    first = dt.date.fromisoformat(data["days"][0][0])
    best = max((c for _, c in data["days"]), default=0) or 1
    live, dust, out, seen = [], "", "", set()
    lead = (first.weekday() + 1) % 7  # Sunday first, as on GitHub
    for date, count in data["days"]:
        d = dt.date.fromisoformat(date)
        week, row = divmod((d - first).days + lead, 7)
        x0, y0, start = next((x, y, a) for x, y, a, many in grids if a <= week < a + many)
        x, y = x0 + (week - start) * pitch, y0 + row * pitch
        if count:
            live.append((x, y, count, date))
        else:
            dust += f"M{n(x)} {n(y)}h0"
        if d.day <= 7 and row == 0 and x < x0 + (next(m for a, b, c, m in grids if (a, b, c) == (x0, y0, start)) - 2) * pitch:
            out += text(f"{d:%b}", x - pitch * .3, y0 - pitch * 1.05, size, TITAN)
    for x0, y0, *_ in grids:
        out += "".join(text(w, x0 - pitch * .8, y0 + r * pitch + size * .33, size * .86, TITAN, anchor="end") for r, w in ((1, "Mon"), (3, "Wed"), (5, "Fri")))
    out += f'<path d="{dust}" stroke="{TITAN}" stroke-width="{pitch * .17:.1f}" stroke-linecap="round" opacity=".38"/>'
    d, along = route([(x, y) for x, y, *_ in live])
    if d:
        out += f'<path d="{d}" fill="none" stroke="{CYAN}" stroke-width="1.1" opacity=".16"/>'
    lit, top = {}, max(live, key=lambda v: (v[2], v[3]), default=None)
    for (x, y, count, date), k in zip(live, along):
        peak = count == top[2] and date == top[3]
        tone = 3 if peak else level(count, best)
        r, c = pitch * (.17 + .075 * tone), ORANGE if peak else TONES[tone]
        glow = f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r * 3.1)}" fill="url(#{"hot" if peak else "cool"})" opacity="{.45 + .18 * tone:.2f}"/>'
        rays = f'<path d="M{n(x - r * 3)} {n(y)}H{n(x + r * 3)}M{n(x)} {n(y - r * 3)}V{n(y + r * 3)}" stroke="{c}" stroke-width="1" opacity=".7"/>' if tone == 3 else ""
        lit.setdefault(round(k * 48), []).append(glow + rays + f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{c}"/>')
    for k, group in sorted(lit.items()):
        t = 3 + k / 48 * (FLY - 3)
        c = s.at({(0, 1): "opacity:.22", round(max(t - .3, 1.1), 1): "opacity:.22", round(t + .8, 1): "opacity:1", 97: "opacity:1", 100: "opacity:.22"}, ease="linear") if group else ""
        out += f"<g{c}>{''.join(group)}</g>"
    if d:  # the craft: SMIL, because every browser moves things along a path that way. Hidden for reduced motion.
        begin, stops = f"-{LOOP * s.rest / 100:g}s", f"0;.03;{FLY / 100};1"
        timing = f'dur="{LOOP}s" begin="{begin}" repeatCount="indefinite" calcMode="linear"'
        tail = "".join(f'<path d="{d}" pathLength="1000" fill="none" stroke="{CYAN}" stroke-width="{w}" stroke-linecap="round" opacity="{o}" stroke-dasharray="{long} 3000" stroke-dashoffset="{long + 5}"><animate attributeName="stroke-dashoffset" values="{long};{long};{long - 1000};{long - 1000}" keyTimes="{stops}" {timing}/></path>' for long, w, o in ((70, 1.6, .35), (26, 2.4, .8)))
        out += (f'<g class="film">{tail}<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.03;.04;.97;1" {timing}/>'
                f'<animateMotion path="{d}" rotate="auto" keyPoints="0;0;1;1" keyTimes="{stops}" {timing}/>{craft(pitch / 23)}</g></g>')
    if top:
        x, y, count, date = top
        words_, wide = f"{count} on {day(date)}", 0
        wide = measure(words_, size, "strong")
        flip = x + wide + pitch > max(g[0] + g[3] * pitch for g in grids)
        out += text(words_, x + (-1 if flip else 1) * pitch * .95, y - pitch * .62, size, WHITE, "strong", "end" if flip else "start", extra=f' stroke="{SPACE}" stroke-width="{size * .4:.1f}" stroke-linejoin="round" paint-order="stroke"')
    return out


GLOW = "".join(f'<radialGradient id="{i}"><stop stop-color="{c}" stop-opacity=".75"/><stop offset=".35" stop-color="{c}" stop-opacity=".22"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>' for i, c in (("cool", CYAN), ("hot", ORANGE), ("haze", "#367AFF")))


def orbits(cx, cy, r, count=4):
    return f'<g fill="none" stroke="{TITAN}" stroke-width="1" opacity=".13" transform="rotate(-9 {cx} {cy})">' + "".join(f'<ellipse cx="{cx}" cy="{cy}" rx="{n(r * (.55 + .2 * i))}" ry="{n(r * (.16 + .075 * i))}"/>' for i in range(count)) + "</g>"


def drifter(s, x, y, size):
    """The astronaut looks in once in a while."""
    if not (ART / "drifter.webp").exists():
        return ""
    c = s.at({(0, 34): "opacity:0;transform:translate(60px,26px) rotate(9deg)", 42: "opacity:1", 62: "opacity:1", (70, 100): "opacity:0;transform:translate(-50px,-18px) rotate(-7deg)"}, ease="linear")
    return f'<g transform="translate({x} {y})"><g opacity="0"{c}><image width="{size}" height="{size}" href="{data_uri(ART / "drifter.webp")}"/></g></g>'


def language_bar(x, y, w, h, data, size, cols):
    """Four strengths of one blue. The names and numbers underneath carry the meaning."""
    out, at, names = "", x, data["languages"]
    for i, (name, share) in enumerate(names):
        c = (CYAN, "#2F9BD0", "#2A6A9A", "#3A4658")[min(i, 3)]
        wide = (w - 3 * (len(names) - 1)) * share / 100
        if wide > 0:
            out += f'<rect x="{n(at)}" y="{n(y)}" width="{n(wide)}" height="{h}" rx="2" fill="{c}"/>'
            at += wide + 3
        kx, ky = x + (i % cols) * w / cols, y + h + size * 1.8 + (i // cols) * size * 1.7
        out += (f'<circle cx="{n(kx + size * .3)}" cy="{n(ky - size * .34)}" r="{n(size * .28)}" fill="{c}"/>' + text(name, kx + size * .95, ky, size, WHITE) + text(f"{share}%", kx + size * 1.35 + measure(name, size), ky, size, TITAN))
    return out


def figures(data):
    return [(str(data["total"]), "contributions, last 12 months"), (str(data["active"]), "active public repositories")]


def commits(data, x, y, width, size, count, gap):
    out = ""
    for i, c in enumerate(data["commits"][:count]):
        yy = y + i * gap
        out += (f'<circle cx="{n(x + 5)}" cy="{n(yy - size * .33)}" r="4" fill="{SPACE}" stroke="{CYAN}" stroke-width="2"/>' + (f'<path d="M{n(x + 5)} {n(yy - size * .33 + 6)}V{n(yy + gap - size * .33 - 6)}" stroke="{LINE}" stroke-width="2"/>' if i < min(count, len(data["commits"])) - 1 else "")
                + text(fit(c["repo"], width * .4, size, "strong"), x + 26, yy, size, WHITE, "strong") + text(day(c["date"]), x + width, yy, size * .9, TITAN, anchor="end")
                + text(fit(c["message"], width - 30, size * .94), x + 26, yy + size * 1.35, size * .94, TITAN))
    return out


def desktop(data):
    w, h, s = 1200, 660, Story(LOOP, 90)
    weeks = 53
    pitch = 20.4
    out = f'<ellipse cx="640" cy="190" rx="640" ry="210" fill="url(#haze)" opacity=".22"/>' + orbits(620, 200, 640) + stars(w, 330, 90, 11, s=s)
    out += galaxy(data, s, [(94, 112, 0, weeks + 1)], pitch, 17) + drifter(s, 930, 210, 150)
    out += f'<path d="M48 318H{w - 48}" stroke="{LINE}" stroke-width="1.5"/>'
    for (big, small), x in zip(figures(data), (48, 48)):
        y = 402 if small.startswith("contributions") else 512
        out += text(big, x - 3, y, 72, WHITE, "display") + text(small, x, y + 32, 19, TITAN)
    out += label("Languages in public code", 420, 362, 15) + language_bar(420, 384, 300, 12, data, 18.5, 1)
    out += label("Recent public commits", 790, 362, 15) + commits(data, 790, 396, 362, 18, 4, 56)
    out += text(stamp(data), 48, h - 30, 17, TITAN) + text("Every star is a real day. Nothing here is filled in.", w - 48, h - 30, 17, TITAN, anchor="end")
    return panel(w, h, words(data), out, GLOW, s)


def mobile(data):
    w, h, s = 640, 1216, Story(LOOP, 90)
    pitch = 20.2
    out = f'<ellipse cx="340" cy="260" rx="380" ry="270" fill="url(#haze)" opacity=".24"/>' + orbits(330, 270, 400) + stars(w, 500, 70, 11, s=s)
    out += galaxy(data, s, [(80, 96, 0, 27), (80, 306, 27, 27)], pitch, 21) + drifter(s, 470, 380, 140)
    out += f'<path d="M36 474H{w - 36}" stroke="{LINE}" stroke-width="2"/>'
    (total, what), (active, what2) = figures(data)
    out += text(total, 33, 566, 82, WHITE, "display") + text(what, 36, 604, 26, TITAN)
    out += text(active, 33, 694, 64, WHITE, "display") + text(what2, 36, 732, 26, TITAN)
    out += label("Languages in public code", 36, 798, 21) + language_bar(36, 820, w - 72, 15, data, 25, 2)
    out += label("Recent public commits", 36, 984, 21) + commits(data, 36, 1032, w - 72, 25, 2, 74)
    out += text(stamp(data), 36, h - 26, 23, TITAN)
    return panel(w, h, words(data), out, GLOW, s)


PANELS = {"galaxy.svg": desktop, "galaxy-mobile.svg": mobile}

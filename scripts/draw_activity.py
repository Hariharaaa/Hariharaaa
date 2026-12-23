"""The activity panel: half a year of contributions as terrain, plus what's new.

Every dot is one day and its area is that day's count. The contour lines are the same counts, smoothed.
"""
import datetime as dt
import math

from draw_brand import THEMES
from svgkit import Story, contours, fit, measure, mix, motion, n, smooth, svg, text

HUES = {"TypeScript": "#8B5CF6", "JavaScript": "#0891B2", "Python": "#DB2777"}


def day(s, year=False):
    d = dt.date.fromisoformat(s[:10])
    return f"{d.day} {d:%b}" + (f" {d.year}" if year else "")


def terrain(t, s, data, x0, y0, dx, dy, size, box):
    """size: text size. Returns the map with its month labels under it."""
    first = dt.date.fromisoformat(data["days"][0][0])
    spots = []
    for date, count in data["days"]:
        week, row = divmod((dt.date.fromisoformat(date) - first).days, 7)
        spots.append((x0 + week * dx, y0 + row * dy, count, date, week))
    live = [p for p in spots if p[2]]
    out = f'<path d="{"".join(f"M{n(x)} {n(y)}h0" for x, y, c, *_ in spots if not c)}" stroke="{t["line"]}" stroke-width="{size * .2:.1f}" stroke-linecap="round" fill="none"/>'
    if not live:
        return out
    sx, sy = dx * 1.25, dy * 1.35
    field = lambda x, y: sum(math.sqrt(c) * math.exp(-((x - a) / sx) ** 2 - ((y - b) / sy) ** 2) for a, b, c, *_ in live)
    peak = max(field(a, b) for a, b, *_ in live)
    levels = [peak * (.05 * 1.27 ** i) for i in range(13)]
    lines = contours(field, box, dx / 5.5, levels)
    span = x0 + 25 * dx
    out += '<g fill="none" stroke="url(#age)">'
    for i, lv in enumerate(levels):
        d = "".join(smooth(p) for p in lines[lv] if len(p) > 4)
        glow = s.at({(0, 100): "stroke-opacity:1", 50: "stroke-opacity:.55"}, dur=9, delay=-i * .7)
        out += f'<path d="{d}" stroke-width="{size * .075:.2f}" opacity="{.3 + .05 * i:.2f}"{glow}/>'
    out += "</g>"
    # the light that reads the map from oldest to newest, waking each week as it passes
    y1, y2 = y0 - dy * .8, y0 + dy * 6.8
    pan = s.at({0: f"transform:translateX({x0 - dx:.0f}px);opacity:0", 4: f"transform:translateX({x0:.0f}px);opacity:1",
                88: f"transform:translateX({span:.0f}px);opacity:1", (92, 100): f"transform:translateX({span + dx:.0f}px);opacity:0"}, ease="linear")
    out += f'<g opacity="0"{pan}><path d="M0 {n(y1)}V{n(y2)}" stroke="{t["sky"]}" stroke-width="{size * .09:.1f}" opacity=".6"/><path d="M0 {n(y1)}h{-dx * 1.6:.0f}V{n(y2)}h{dx * 1.6:.0f}z" fill="url(#tail)"/></g>'
    big = max(c for *_, c, _, _ in live)
    for x, y, c, date, week in live:
        at = 4 + 84 * week / 25
        wake = s.at({(0, max(at - .5, .1)): "transform:none", at + 1.5: "transform:scale(1.7)", (at + 9, 100): "transform:none"}, ease="ease-out")
        r = size * (.17 + .5 * math.sqrt(c / big))
        out += f'<g transform="translate({n(x)} {n(y)})"><circle r="{n(r)}" fill="{mix(t["violet"], t["sky"], week / 25)}"{wake}/></g>'
    hx, hy, hc, hdate, _ = max(live, key=lambda p: p[2])
    words = f"{hc} on {day(hdate)}"
    lx = hx + dx * 1.5
    out += (f'<circle cx="{n(hx)}" cy="{n(hy)}" r="{n(size * .95)}" fill="none" stroke="{t["ink"]}" stroke-width="{size * .09:.1f}"/>'
            f'<path d="M{n(hx + size * .95)} {n(hy)}H{n(lx - size * .3)}" stroke="{t["ink"]}" stroke-width="{size * .09:.1f}"/>'
            + text(words, lx, hy + size * .35, size, t["ink"], "strong",
                   extra=f' stroke="{t["bg"]}" stroke-width="{size * .36:.1f}" stroke-linejoin="round" paint-order="stroke"'))
    seen, last = {first.strftime("%b")} if first.day > 7 else set(), -99
    for x, y, c, date, week in spots[::7]:
        name = f"{dt.date.fromisoformat(date):%b}"
        if name not in seen and x < span - dx:
            out += text(name, x, y0 + 7.5 * dy + size * .5, size * .9, t["dim"], "mono", "middle")
        seen.add(name)
    return out


def language_bar(t, x, y, w, h, data, size, cols):
    spare = [c for c in HUES.values()]
    colors = {}
    for name, _ in data["languages"]:
        if name in HUES:
            colors[name] = HUES[name]
            spare.remove(HUES[name])
    out, at, gap = "", x, h * .2
    for i, (name, share) in enumerate(data["languages"]):
        c = t["dim"] if name == "Other" else colors.get(name) or spare.pop(0)
        wide = (w - gap * (len(data["languages"]) - 1)) * share / 100
        if wide > 0:
            out += f'<rect x="{n(at)}" y="{n(y)}" width="{n(wide)}" height="{h}" rx="{n(min(h / 3, wide / 2))}" fill="{c}"/>'
            at += wide + gap
        kx, ky = x + (i % cols) * w * .54, y + h + size * 1.75 + (i // cols) * size * 1.6
        out += (f'<circle cx="{n(kx + size * .3)}" cy="{n(ky - size * .34)}" r="{n(size * .3)}" fill="{c}"/>'
                + text(name, kx + size * .95, ky, size, t["ink"])
                + text(f"{share}%", kx + size * 1.4 + measure(name, size), ky, size, t["dim"]))
    return out


def facts(data):
    out = [(str(data["total"]), "contributions in a year"), (str(data["repos"]), "public repositories"),
           (str(data["stars"]), "star" if data["stars"] == 1 else "stars")]
    if data["release"]:
        out.append((fit(data["release"]["tag"], 90, 17), f"latest release, {data['release']['repo']}"))
    return out


def stamp(data):
    return f"Last refreshed {day(data['refreshed'], True)}, {data['refreshed'][11:16]} UTC"


def words(data):
    c = data["commit"]
    return (f"{data['total']} contributions in the past year. " + (f"Latest commit: {c['message']}, in {c['repo']}, {day(c['date'], True)}. " if c else "")
            + f"{stamp(data)}.")


def defs(t, x1, x2, dx):
    return (f'<defs><linearGradient id="age" gradientUnits="userSpaceOnUse" x1="{x1}" x2="{x2}" y1="0" y2="0"><stop stop-color="{t["violet"]}"/><stop offset="1" stop-color="{t["sky"]}"/></linearGradient>'
            f'<linearGradient id="tail" gradientUnits="userSpaceOnUse" x1="{-dx * 1.6:.0f}" x2="0" y1="0" y2="0"><stop stop-color="{t["sky"]}" stop-opacity="0"/><stop offset="1" stop-color="{t["sky"]}" stop-opacity=".22"/></linearGradient></defs>')


def others(data):
    return [r for r in data["recent"] if not data["commit"] or r["repo"] != data["commit"]["repo"]][:3]


def desktop(theme, data):
    t, w, h, s = THEMES[theme], 1200, 426, Story(15, 96)
    body = terrain(t, s, data, 40, 38, 44.8, 27, 18, (0, 0, w, 236))
    top, c = 306, data["commit"]
    body += f'<path d="M0 {top - 34}H{w}" stroke="{t["line"]}" stroke-width="1.5"/>'
    head = lambda s_, x: text(s_, x, top, 17, t["dim"], "mono")
    if c:
        body += (head("Latest commit", 0) + text(fit(c["repo"], 300, 25, "strong"), 0, top + 37, 25, t["ink"], "strong")
                 + text(fit(c["message"], 300, 17.5), 0, top + 66, 17.5, t["dim"]) + text(day(c["date"], True), 0, top + 92, 17.5, t["dim"]))
    body += head("Also active", 350)
    for i, r in enumerate(others(data)):
        y = top + 34 + i * 29
        body += text(fit(r["repo"], 130, 18), 350, y, 18, t["ink"]) + text(day(r["date"]), 556, y, 17.5, t["dim"], anchor="end")
    body += head("Languages", 616) + language_bar(t, 616, top + 20, 312, 13, data, 17.5, 2)
    body += head("In public", 966)
    for i, (big, small) in enumerate(facts(data)[:3]):
        y = top + 34 + i * 29
        body += text(big, 966, y, 18, t["ink"], "strong") + text(small, 1008, y, 17.5, t["dim"])
    body += text(stamp(data), w, h - 2, 15.5, t["dim"], "mono", "end")
    return svg(w, h, words(data), motion(s) + defs(t, 40, 1160, 44.8) + body)


def mobile(theme, data):
    t, w, h, s = THEMES[theme], 640, 826, Story(15, 96)
    body = terrain(t, s, data, 20, 34, 24, 28, 26, (0, 0, w, 236))
    c, y = data["commit"], 316
    body += f'<path d="M0 {y - 46}H{w}" stroke="{t["line"]}" stroke-width="2"/>'
    if c:
        body += (text("Latest commit", 0, y, 25, t["dim"], "mono") + text(day(c["date"]), w, y, 25, t["dim"], anchor="end")
                 + text(fit(c["repo"], w, 36, "strong"), 0, y + 48, 36, t["ink"], "strong") + text(fit(c["message"], w, 26), 0, y + 86, 26, t["dim"]))
    y += 146
    body += text("Also active", 0, y, 25, t["dim"], "mono")
    for i, r in enumerate(others(data)[:2]):
        body += text(fit(r["repo"], 420, 27), 0, y + 42 + i * 40, 27, t["ink"]) + text(day(r["date"]), w, y + 42 + i * 40, 26, t["dim"], anchor="end")
    y += 142
    body += text("Languages", 0, y, 25, t["dim"], "mono") + language_bar(t, 0, y + 20, w, 18, data, 26, 2)
    y += 176
    x = 0
    for big, small in ((str(data["repos"]), "public repositories"), (str(data["stars"]), "stars"), (str(data["total"]), "contributions")):
        body += text(big, x, y, 26, t["ink"], "strong")
        x += measure(big, 26, "strong") + 9
        body += text(small, x, y, 24, t["dim"])
        x += measure(small, 24) + 24
    body += text(stamp(data), 0, h - 4, 23, t["dim"], "mono")
    return svg(w, h, words(data), motion(s) + defs(t, 20, 620, 24) + body)


PANELS = {f"activity{size}-{theme}.svg": (lambda data, f=f, theme=theme: f(theme, data))
          for size, f in (("", desktop), ("-mobile", mobile)) for theme in THEMES}

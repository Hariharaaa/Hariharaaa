"""Half a year of public contributions as a landscape, with the totals under it.

Weeks run left to right and weekdays run back to front. Every dot is a real day, and the ground rises with that day's count.
"""
import datetime as dt
import math

from draw_brand import THEMES, fade, plate
from draw_mark import split, trace
from svgkit import Story, measure, mix, n, text

FINE = 6  # ridge lines drawn for each weekday
TONES = 8


def day(s, year=False):
    d = dt.date.fromisoformat(s[:10])
    return f"{d.day} {d:%b}" + (f" {d.year}" if year else "")


def stamp(data):
    return f"Synced {day(data['refreshed'], True)}, {data['refreshed'][11:16]} UTC"


def words(data):
    return (f"{data['total']} public contributions in the past year, across {data['repos']} public repositories. "
            f"Mostly {', '.join(name for name, _ in data['languages'] if name != 'Other')}. {stamp(data)}.")


def landscape(t, s, data, w, back, front, tall, size, pinch):
    """Drawn back to front, lit from the left. Each ridge is filled with the plate colour, so near ground hides far ground."""
    first = dt.date.fromisoformat(data["days"][0][0])
    grid = {}
    for date, count in data["days"]:
        week, row = divmod((dt.date.fromisoformat(date) - first).days, 7)
        grid[week, row] = (count, date)
    weeks = max(k for k, _ in grid) + 1
    live = [(k, r, math.sqrt(c)) for (k, r), (c, _) in grid.items() if c]
    field = lambda k, r: sum(c * math.exp(-((k - a) / .62) ** 2 - ((r - b) / .72) ** 2) for a, b, c in live if abs(k - a) < 2.2 and abs(r - b) < 2.6)
    peak = max((field(k, r) for k, r, _ in live), default=1) or 1

    def spot(k, r):
        depth = (r + .5) / 7
        y = back + (front - back) * depth ** 1.25
        return w / 2 + (k - (weeks - 1) / 2) * (w * 1.02 / weeks) * (pinch + (1 - pinch) * depth), y - tall * (.55 + .45 * depth) * (field(k, r) / peak) ** .85

    out, best = "", max(grid.items(), key=lambda kv: kv[1][0])
    for i in range(7 * FINE):
        r, near = i / FINE, i / (7 * FINE)
        pts = [spot(-3 + j * .25, r) for j in range(int((weeks + 5) / .25) + 1)]
        # how bright each stretch is: slopes that face the light, then height, then distance
        lit = []
        for a, b, c in zip([pts[0], *pts], pts, [*pts[1:], pts[-1]]):
            slope = (a[1] - c[1]) / max(c[0] - a[0], .1)
            lift = (back + (front - back) * ((r + .5) / 7) ** 1.25 - b[1]) / tall
            lit.append((b, (0, 0, 1, max(0, min(1, (.20 + .55 * slope + .55 * lift) * (.45 + .55 * near) + .05)))))
        tones = {}
        split(lit, tones, lambda v: round(v[3] * (TONES - 1)))
        line = trace(pts)
        sway = s.at({(0, 100): "transform:none", 50: "transform:translateY(-3px)"}, dur=11, delay=round(-(i // 4) * .9, 2))
        ridge = f'<path d="{line}V{n(front + 60)}H{n(pts[0][0])}z" fill="{t["plate"]}"/><g fill="none" stroke-width="{size * (.045 + .035 * near):.2f}">'
        ridge += "".join(f'<path d="{"".join(trace(q) for q in runs)}" stroke="{mix(mix(t["plate"], t["ink"], .16), t["ink"], k / (TONES - 1) * 1.15)}"/>' for k, runs in sorted(tones.items())) + "</g>"
        if i % FINE == 0:
            ridge += "".join(f'<circle cx="{n(x)}" cy="{n(y)}" r="{size * .13:.1f}" fill="{t["ink"]}"/>' for k in range(weeks) if grid.get((k, i // FINE), (0,))[0] for x, y in [spot(k, r)])
        out += f"<g{sway}>{ridge}</g>"
    if live:
        (k, r), (count, date) = best
        x, y = spot(k, r)
        label, up = f"{count} on {day(date)}", size * 1.3  # above the far hills
        left = x + size + measure(label, size, "strong") > w - size
        out += (s.ring(x, y, size * .3, t["accent"], 10, 34, 3.4, 2) + f'<path d="M{n(x)} {n(y)}V{n(up)}" stroke="{t["accent"]}" stroke-width="{size * .1:.1f}"/><circle cx="{n(x)}" cy="{n(y)}" r="{size * .28:.1f}" fill="{t["accent"]}"/>'
                + text(label, x + (-1 if left else 1) * size * .6, up + size * .72, size, t["ink"], "strong", "end" if left else "start", extra=f' stroke="{t["plate"]}" stroke-width="{size * .4:.1f}" stroke-linejoin="round" paint-order="stroke"'))
    seen = {first.strftime("%b")} if first.day > 7 else set()
    for k in range(weeks - 1):
        month = f"{first + dt.timedelta(weeks=k):%b}"
        if month not in seen:
            x = w / 2 + (k - (weeks - 1) / 2) * (w * 1.02 / weeks)
            if size * 2 < x < w - size * 2:
                out += text(month, x, front + size * 1.9, size, t["mid"], anchor="middle")
        seen.add(month)
    return out


def language_bar(t, x, y, w, h, data, size, cols):
    """One ink, four strengths. The names and numbers underneath carry the meaning."""
    out, at = "", x
    names = data["languages"]
    for i, (name, share) in enumerate(names):
        shade = f'fill="{t["ink"]}" opacity="{(1, .62, .36, .18)[min(i, 3)]}"'
        wide = (w - 3 * (len(names) - 1)) * share / 100
        if wide > 0:
            out += f'<rect x="{n(at)}" y="{n(y)}" width="{n(wide)}" height="{h}" {shade}/>'
            at += wide + 3
        kx, ky = x + (i % cols) * w / cols, y + h + size * 1.8 + (i // cols) * size * 1.6
        out += (f'<rect x="{n(kx)}" y="{n(ky - size * .72)}" width="{n(size * .7)}" height="{n(size * .7)}" {shade}/>'
                + text(name, kx + size * 1.1, ky, size, t["ink"]) + text(f"{share}%", kx + size * 1.5 + measure(name, size), ky, size, t["mid"]))
    return out


def figures(data):
    return [(str(data["total"]), "contributions in a year"), (str(data["repos"]), "public repositories"), (str(data["stars"]), "star" if data["stars"] == 1 else "stars")]


def desktop(theme, data):
    t, w, h, s = THEMES[theme], 1200, 560, Story(15, 0)
    out = landscape(t, s, data, w, 96, 326, 118, 19, .74)
    out += f'<path fill="{t["plate"]}" d="M0 378H{w}V{h}H0z"/><path d="M44 392H{w - 44}" stroke="{t["line"]}" stroke-width="1.4"/>'
    for (big, small), x in zip(figures(data), (44, 292, 508)):
        out += text(big, x - 3, 462, 58, t["ink"], "light", track=-1) + text(small, x, 494, 18.5, t["mid"])
    out += language_bar(t, 640, 424, w - 684, 12, data, 18.5, 2) + text(stamp(data), 44, h - 26, 17, t["mid"])
    return plate(t, w, h, words(data), out, "", s)


def mobile(theme, data):
    t, w, h, s = THEMES[theme], 640, 860, Story(15, 0)
    out = landscape(t, s, data, w, 108, 320, 112, 27, .74)
    out += f'<path fill="{t["plate"]}" d="M0 392H{w}V{h}H0z"/><path d="M36 412H{w - 36}" stroke="{t["line"]}" stroke-width="2"/>'
    (total, what), *rest = figures(data)
    out += text(total, 32, 506, 88, t["ink"], "light", track=-2) + text(what, 36, 546, 27, t["mid"])
    for (big, small), x in zip(rest, (36, 370)):
        out += text(big, x, 610, 36, t["ink"], "strong") + text(small, x + measure(big, 36, "strong") + 12, 610, 25, t["mid"])
    out += language_bar(t, 36, 652, w - 72, 16, data, 26, 2) + text(stamp(data), 36, h - 38, 24, t["mid"])
    return plate(t, w, h, words(data), out, "", s)


PANELS = {f"activity{size}-{theme}.svg": (lambda data, f=f, theme=theme: f(theme, data))
          for size, f in (("", desktop), ("-mobile", mobile)) for theme in THEMES}

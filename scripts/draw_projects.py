"""The project artworks. Each one acts out what the product does, and the accent marks the point where a rule makes the call.

The wide ones also come in a narrow cut for phones. Everything is drawn from numbers in the project's own case study.
"""
import hashlib
import math

from draw_brand import THEMES, fade, light, plate
from draw_mark import split, step, trace, unit
from svgkit import Story, contours, mix, n, noise, smooth, text


def rnd(k, s):
    return (math.sin(k * 127.1 + s * 311.7) * 43758.5453) % 1


def dots(points, r, color, opacity=1.0):
    """Many round dots in one path."""
    return f'<path d="{"".join(f"M{n(x)} {n(y)}h0" for x, y in points)}" stroke="{color}" stroke-width="{n(2 * r)}" stroke-linecap="round" opacity="{opacity:g}"/>' if points else ""


def title(t, word, x, y, size=84):
    return text(word, x, y, size, t["ink"], "light", track=-size / 40)


def halo(t, width=9):
    """Clears the drawing behind a label, so it stays readable."""
    return f' stroke="{t["plate"]}" stroke-width="{width}" paint-order="stroke" stroke-linejoin="round"'


# ---- Vantage: a hundred lines, a thousand rupees each -------------------------------------------

def vantage(theme, narrow=False):
    """The same made-up portfolio as the puzzle in the README: 6 + 3 + 3 of the 100 lines end in one bank."""
    t, s = THEMES[theme], Story(16, 0)
    w, h = (640, 900) if narrow else (1200, 520)
    funds = [("Fund A", 50, 6), ("Fund B", 30, 3), ("Fund C", 20, 3)]
    xl, xr = (40, 462) if narrow else (560, 930)
    top, tall, gap = (262, 520, 52) if narrow else (56, 408, 26)
    unit = (tall - 2 * gap) / 100
    companies = [7, 5, 9, 6, 0, 8, 6, 10, 5, 9, 7, 6, 10]  # where the other 88 lines go; the fifth is the shared one
    assert sum(companies) + sum(f[2] for f in funds) == 100
    slot_gap = 11 if narrow else 9
    unit2 = (tall - slot_gap * (len(companies) - 1)) / 100
    slots, y = [], top  # every company's landing places, top to bottom
    for size in companies:
        size = size or 12
        slots.append([y + (k + .5) * unit2 for k in range(size)])
        y += size * unit2 + slot_gap
    other = [(c, k) for k in range(10) for c in range(len(companies)) if companies[c] and k < companies[c]]
    shared, out, hot, bars, y, at = list(slots[4]), "", [[], [], []], "", top, 0
    for f, (label, lines, common) in enumerate(funds):
        chosen = {round((k + 1) * lines / (common + 1)) for k in range(common)}
        for k in range(lines):
            a = y + (k + .5) * unit
            if k in chosen:
                b = shared.pop(0)
            else:
                c, place = other[at]
                b, at = slots[c][place], at + 1
            mid = (xr - xl) * .5
            d = f"M{xl} {n(a)}C{n(xl + mid)} {n(a)} {n(xr - mid)} {n(b)} {xr} {n(b)}"
            if k in chosen:
                hot[f].append(d)
            else:
                out += d
        bars += f'<path d="M{xl - 4} {n(y)}V{n(y + lines * unit)}" stroke="{t["ink"]}" stroke-width="3"/>'
        money = f"₹{lines},000"
        if narrow:
            bars += text(label, xl - 4, y - 14, 26, t["ink"], "strong", extra=halo(t)) + text(money, xl + 90, y - 14, 26, t["mid"], extra=halo(t))
        else:
            bars += text(label, xl - 26, y + lines * unit / 2 - 2, 23, t["ink"], anchor="end") + text(money, xl - 26, y + lines * unit / 2 + 24, 20, t["mid"], anchor="end")
        y += lines * unit + gap
    for i, places in enumerate(slots):
        c, wide = (t["accent"], 6) if i == 4 else (t["mid"], 2.5)
        bars += f'<path d="M{xr + 5} {n(places[0] - unit2 / 2)}V{n(places[-1] + unit2 / 2)}" stroke="{c}" stroke-width="{wide}"/>'
    middle = (slots[4][0] + slots[4][-1]) / 2
    art = f'<circle cx="{xr}" cy="{n(middle)}" r="330" fill="url(#lt)"/><path d="{out}" fill="none" stroke="url(#sheen)" stroke-width="1.05"/>'
    # the count builds up as each fund's share arrives: 6, then 9, then 12
    px, py, size = (xr + 18, middle + 14, 66) if narrow else (xr + 34, middle + 26, 96)
    steps, total, when = "", 0, [(6, 24), (30, 46), (52, 68)]
    for f, lines in enumerate(hot):
        a, b = when[f]
        d = "".join(lines)
        art += f'<g fill="none" stroke="{t["accent"]}"><path d="{d}" stroke-width="9" opacity=".10"{s.show(b - 6, b)}/><path d="{d}" stroke-width="2"{s.show(a, b, .22)}/></g>' + s.run(lines[1], t["accent"], a, b, t["ink"], 3, 9)
        total += funds[f][2]
        until = when[f + 1][1] if f < 2 else 100
        seen = {0: "opacity:0", (b - .01): "opacity:0", (b, until - .01): "opacity:1", (until, 100): "opacity:0"} if f < 2 else {0: "opacity:1", 4: "opacity:1", (4.01, b - .01): "opacity:0", (b, 100): "opacity:1"}
        steps += f'<g opacity="{int(f == 2)}"{s.at(seen, ease="linear")}>{text(f"{total}%", px, py, size, t["accent"], "light", track=-2)}</g>'
    art += bars + steps
    if narrow:
        art += (text("in one", px + 2, middle + 50, 26, t["ink"]) + text("bank", px + 2, middle + 82, 26, t["ink"]) + title(t, "Vantage", 34, 118, 104) + text("SEBI Jury Award, Global Fintech Fest 2026", 38, 168, 27, t["accent"])
                + text("One line is ₹1,000 of a made-up portfolio", 36, h - 44, 26, t["mid"]))
    else:
        art += (text("in one bank,", px + 4, middle + 62, 22, t["ink"]) + text("held three ways", px + 4, middle + 90, 22, t["ink"]) + title(t, "Vantage", 46, 124, 96)
                + text("SEBI Jury Award", 50, 168, 22, t["accent"], "strong") + text("Global Fintech Fest 2026", 50, 197, 20, t["mid"])
                + text("100 lines, ₹1,000 each.", 50, 442, 20, t["mid"]) + text("Made-up portfolio.", 50, 470, 20, t["mid"]))
    a, b = (.16, .62) if t["dark"] else (.30, .72)
    defs = (light(t, xr, middle, 330, .07) + f'<linearGradient id="sheen" gradientUnits="userSpaceOnUse" x1="{xl}" x2="{xr}" y1="0" y2="0"><stop stop-color="{t["mid"]}" stop-opacity="{b}"/><stop offset=".5" stop-color="{t["mid"]}" stop-opacity="{a}"/><stop offset="1" stop-color="{t["mid"]}" stop-opacity="{b}"/></linearGradient>')
    return plate(t, w, h, "Vantage, SEBI Jury Award at Global Fintech Fest 2026. A hundred lines run from three funds to thirteen companies. Six, then three, then three more end in the same bank: 12 percent of the money, held three ways.", art, defs, s)


# ---- Yonder: a world worked out while you watch ----------------------------------------------------

SUN = unit(-.62, .52, .58)


def globe(t, cx, cy, r, seed, lines, tones=9, rough=1.0):
    """A planet engraved in parallel lines. Light, terrain and shadow only change how strong each line is."""
    roll, lean = math.radians(-18), math.radians(20)
    strokes, grid, nodes = {}, "", []

    def place(lat, lon):
        x, y, z = math.cos(lat) * math.sin(lon), math.sin(lat), math.cos(lat) * math.cos(lon)
        y, z = y * math.cos(lean) - z * math.sin(lean), y * math.sin(lean) + z * math.cos(lean)
        return x * math.cos(roll) - y * math.sin(roll), x * math.sin(roll) + y * math.cos(roll), z

    def tone(v):
        x, y, z, land = v
        lit = max(0, x * SUN[0] + y * SUN[1] + z * SUN[2]) ** .85
        v = lit * (.5 + .62 * land) + .05
        return round(max(0, min(1, v if t["dark"] else 1 - v * .92)) * (tones - 1)) or None

    for i in range(lines):
        lat = math.asin(-1 + 2 * (i + .5) / lines)
        track = []
        for k in range(73):
            lon = -math.pi + math.tau * k / 72
            x, y, z = place(lat, lon)
            wave = noise(lon * 1.9 + seed, lat * 4.6, seed) + .5 * noise(lon * 4.3, lat * 10, seed + 5)
            bump = 1 + .006 * rough * wave
            track.append(((cx + r * x * bump, cy - r * y * bump), (x, y, z, step(-.25, .35, wave))))
        split(track, strokes, tone)
    def shown(points):
        run, out = [], ""
        for x, y, z in points:
            if z > 0:
                run.append((cx + r * x, cy - r * y))
            elif len(run) > 1:
                out, run = out + trace(run), []
            else:
                run = []
        return out + (trace(run) if len(run) > 1 else "")
    turns = [math.radians(-180 + 5 * k) for k in range(73)]
    for a in range(-75, 90, 15):
        grid += shown([place(math.radians(a), q) for q in turns])
    for b in range(-180, 180, 15):
        grid += shown([place(q / 2, math.radians(b)) for q in turns])
        nodes += [(cx + r * x, cy - r * y) for a in range(-75, 90, 15) for x, y, z in [place(math.radians(a), math.radians(b))] if z > .05]
    surface = "".join(f'<path d="{"".join(trace(q) for q in runs)}" stroke="{mix(t["plate"], t["ink"], k / (tones - 1))}"/>' for k, runs in sorted(strokes.items()))
    return f'<g fill="none" stroke-width="{n(r * 2 / lines * .5)}">{surface}</g>', f'<path d="{grid}" fill="none" stroke="{t["mid"]}" stroke-width="1" opacity=".5"/>' + dots(nodes, 1.7, t["ink"], .8)


def yonder(theme, narrow=False):
    t, s = THEMES[theme], Story(22, 0)
    w, h = (640, 940) if narrow else (1200, 560)
    cx, cy, r = (330, 482, 226) if narrow else (846, 290, 214)
    clear = lambda x, y: not (y > 750 or y < 140 and x < 460) if narrow else not (x < 500 and (y > 360 or y < 150))  # no stars behind the words
    art = ""
    for layer, (count, size, shift, strength) in enumerate(((260, .8, 10, .55), (110, 1.2, 24, .8), (34, 1.9, 46, 1))):
        slide = s.at({(0, 100): "transform:none", 50: f"transform:translateX({-shift}px)"}, dur=70, delay=0)
        art += f"<g{slide}>" + dots([((w + 60) * rnd(i, 11 + layer), h * rnd(i, 21 + layer)) for i in range(count) if clear((w + 60) * rnd(i, 11 + layer), h * rnd(i, 21 + layer))], size, t["ink"] if layer else t["mid"], strength * (1 if t["dark"] else .7)) + "</g>"
    # the galaxy it belongs to, far away
    gx, gy, R = (516, 206, 150) if narrow else (512, 262, 200)
    stars = ([], [])
    for i in range(620):
        a = rnd(i, 1) ** .7
        arm = i % 2 * math.pi + a * 5.2 + (rnd(i, 2) + rnd(i, 6) - 1) * (1.4 if i % 4 else 3.1)
        stars[rnd(i, 3) > .8].append((R * a * math.cos(arm), R * a * math.sin(arm)))
    turn = s.at({0: "transform:rotate(0)", 100: "transform:rotate(360deg)"}, dur=200, ease="linear", delay=0)
    art += (f'<ellipse cx="{gx}" cy="{gy}" rx="{n(R * .6)}" ry="{n(R * .3)}" transform="rotate(-24 {gx} {gy})" fill="url(#core)"/><g transform="translate({gx} {gy}) rotate(-24) scale(1 .38)"><g{turn}>'
            + dots(stars[0], .9, t["mid"], .8) + dots(stars[1], 1.6, t["ink"], .9) + "</g></g>")
    # the orbit: the far half goes behind the planet, the near half in front
    ox, oy, tilt = r * 1.42, r * .34, -18
    spin = math.radians(tilt)
    on = lambda q: (cx + ox * math.cos(q) * math.cos(spin) - oy * math.sin(q) * math.sin(spin), cy + ox * math.cos(q) * math.sin(spin) + oy * math.sin(q) * math.cos(spin))
    arc = lambda a, b: "M" + "L".join(f"{n(x)} {n(y)}" for x, y in (on(a + (b - a) * k / 36) for k in range(37)))
    track = lambda d, o: f'<path d="{d}" fill="none" stroke="{t["ink"]}" stroke-width="1.3" stroke-dasharray="1.500 6" stroke-linecap="round" opacity="{o}"/>'
    mx, my = on(math.radians(-38))
    moon, _ = globe(t, mx, my, r * .135, 7, 15)
    surface, grid = globe(t, cx, cy, r, 3, 66)
    art += track(arc(math.pi, math.tau), .45) + f'<circle cx="{n(mx)}" cy="{n(my)}" r="{n(r * .135)}" fill="{t["plate"]}"/>{moon}'
    art += f'<circle cx="{cx}" cy="{cy}" r="{n(r * 1.12)}" fill="url(#air)"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="{t["plate"]}"/>{grid}'
    # the finished surface follows a scan line across the bare grid
    edge, far = cx + r * .06, r * .62
    go = s.at({(0, 100): "transform:none", 50: f"transform:translateX({n(far)}px)"}, dur=22, delay=0)
    back = s.at({(0, 100): "transform:none", 50: f"transform:translateX({n(-far)}px)"}, dur=22, delay=0)
    art += f'<g{go}><g clip-path="url(#done)"><g{back}><circle cx="{cx}" cy="{cy}" r="{r}" fill="{t["plate"]}"/>{surface}<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#night)"/></g></g></g>'
    art += f'<g clip-path="url(#ball)"><g{go}><path d="M{n(edge)} {cy - r}V{cy + r}" stroke="{t["accent"]}" stroke-width="2.4"/><path d="M{n(edge)} {cy - r}h-46v{2 * r}h46z" fill="url(#scan)"/></g></g>'
    art += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["ink"]}" stroke-width="1.2" opacity=".55"/>' + track(arc(0, math.pi), .9)
    frames = {}
    for k in range(25):
        q = math.pi * (1 - k / 24)
        (x, y), (x2, y2) = on(q + .02), on(q - .02)
        frames[4 + 80 * k / 24] = f"transform:translate({n(on(q)[0])}px,{n(on(q)[1])}px) rotate({n(math.degrees(math.atan2(y2 - y, x2 - x)))}deg)"
    rest = frames[4 + 80 * 14 / 24]
    keys = {(0, 4) if k == 4 else (84, 100) if k > 83.9 else round(k, 2): v for k, v in frames.items()}
    fade_ = s.at({0: "opacity:0", (6, 80): "opacity:1", (84, 100): "opacity:0"})
    art += (f'<g{fade_}><g style="{rest}"{s.at(keys, ease="linear")}><path d="M-8 0H-74" stroke="url(#wake)" stroke-width="2.500"/><path d="M17 0L-9-8L-4 0L-9 8z" fill="{t["ink"]}" stroke="{t["plate"]}" stroke-width="3" paint-order="stroke"/></g></g>')
    if narrow:
        art += (title(t, "Yonder", 34, 118, 104) + text("640,000,000,000 stars", 38, 800, 44, t["ink"], "light", track=-.5) + text("None of them stored. Each is worked out", 40, 850, 27, t["mid"]) + text("from its coordinates, here and on chain.", 40, 886, 27, t["mid"]))
    else:
        art += (title(t, "Yonder", 46, 124, 96) + text("640,000,000,000", 48, 422, 58, t["ink"], "light", track=-1) + text("stars. None of them stored.", 51, 458, 22, t["ink"])
                + text("Each is worked out from its coordinates,", 51, 496, 20, t["mid"]) + text("in the browser and on the blockchain.", 51, 522, 20, t["mid"]))
    bright = t["ink"] if t["dark"] else "#FFFFFF"
    defs = (f'<radialGradient id="core"><stop stop-color="{bright}" stop-opacity="{.42 if t["dark"] else 1}"/><stop offset=".4" stop-color="{bright}" stop-opacity="{.10 if t["dark"] else .7}"/><stop offset="1" stop-color="{bright}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="air" gradientUnits="userSpaceOnUse" cx="{n(cx - r * .045)}" cy="{n(cy - r * .04)}" r="{n(r * 1.06)}"><stop offset=".90" stop-color="{t["ink"]}" stop-opacity="{.5 if t["dark"] else .24}"/><stop offset=".95" stop-color="{t["ink"]}" stop-opacity="{.14 if t["dark"] else .08}"/><stop offset="1" stop-color="{t["ink"]}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="night" cx=".27" cy=".24" r=".92"><stop offset=".45" stop-color="{t["plate"]}" stop-opacity="0"/><stop offset="1" stop-color="{"#000000" if t["dark"] else "#6E727A"}" stop-opacity="{.7 if t["dark"] else .35}"/></radialGradient>'
            f'<clipPath id="ball"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath><clipPath id="done"><path d="M{n(edge - 2 * r)} {cy - r - 4}H{n(edge)}V{cy + r + 4}H{n(edge - 2 * r)}z"/></clipPath>'
            + fade("scan", edge - 46, edge, t["accent"], 0, .28) + f'<linearGradient id="wake" gradientUnits="userSpaceOnUse" x1="-74" x2="-8" y1="0" y2="0"><stop stop-color="{t["ink"]}" stop-opacity="0"/><stop offset="1" stop-color="{t["ink"]}"/></linearGradient>')
    return plate(t, w, h, "Yonder: a planet's surface is worked out line by line as a scan crosses its bare grid, while a lander passes in orbit. 640 billion stars, none of them stored.", art, defs, s)


# ---- LEVee: paid while the storm is still at sea ------------------------------------------------------

def levee(theme, narrow=False):
    t, s = THEMES[theme], Story(18, 0)
    w, h = (640, 960) if narrow else (1200, 500)
    shore, per, axis, top = (176, 4.6, 590, 200) if narrow else (418, 6.45, 424, 52)
    x_ = lambda left: shore + left * per  # hours before landfall, on one scale
    y_ = lambda left: top + (axis - top) * (.62 - .46 * (left / 96) ** 1.25 - .05 * math.sin(left / 15))
    coast = [(shore + 20 * noise(y / 92, 2, 31) + 9 * noise(y / 34, 5, 8), y) for y in range(top - 60 if narrow else -10, axis + 12, 10)]
    ground = "".join(f'<path d="{smooth([(x - 11 * k - 7 * k * noise(y / 110, k, 4), y) for x, y in coast], 6)}" opacity="{.8 - .13 * k:.2f}"/>' for k in range(1, 6))
    # the only stretch of time in which money may move early
    art = f'<path d="M{n(x_(72))} {top - 14}H{shore + 14}V{axis}H{n(x_(72))}z" fill="url(#window)"/><path d="M{n(x_(72))} {top - 14}V{axis}" stroke="{t["mid"]}" stroke-width="1.4" stroke-dasharray="3 6"/>'
    art += f'<g fill="none" stroke="{t["faint"]}" stroke-width="1.1">{ground}</g><path d="{smooth(coast, 6)}" fill="none" stroke="{t["ink"]}" stroke-width="1.8"/>'
    # where it might go from 53 hours out: every line is one possible path
    paths = ""
    for k in range(-11, 12):
        pts = []
        for i in range(15):
            left = 53 * (1 - i / 14)
            wide = (i / 14) ** 1.35 * (axis - top) * .030
            pts.append((x_(left), y_(left) + k * wide + 9 * (i / 14) * noise(i * .4, k * .7, 6)))
        paths += f'<path d="{smooth(pts, 3)}" opacity="{.75 - .055 * abs(k):.2f}"/>'
    art += f'<g fill="none" stroke="{t["mid"]}" stroke-width="1.1"{s.show(30, 42, .12)}>{paths}</g>'
    past = smooth([(x_(96 - 43 * i / 12), y_(96 - 43 * i / 12)) for i in range(13)], 3)
    art += f'<path d="{past}" fill="none" stroke="{t["ink"]}" stroke-width="1.6" stroke-dasharray="2 7" stroke-linecap="round"/>'
    # the axis, and the moment the rules pass
    art += f'<path d="M{shore + 12} {axis}H{n(x_(96))}" stroke="{t["mid"]}" stroke-width="1.3"/>'
    size = 25 if narrow else 20
    for left in ((72, 24) if narrow else (96, 84, 72, 24, 12)):
        art += f'<path d="M{n(x_(left))} {axis}v9" stroke="{t["mid"]}" stroke-width="1.3"/>' + text(f"{left} h", x_(left), axis + 13 + size, size, t["mid"], anchor="middle")
    px, py = x_(53), y_(53)
    art += text("53 h", px, axis + 13 + size, size, t["accent"], "strong", "middle") + f'<path d="M{n(px)} {n(py)}V{axis}" stroke="{t["accent"]}" stroke-width="2.4"{s.show(44, 48)}/>'
    arms = ""
    for k in range(34):
        a0, reach_ = k * math.tau / 34, 50 + 30 * rnd(k, 4)
        pts = [(q * math.cos(a0 + 3.1 * (1 - q / 84)), q * math.sin(a0 + 3.1 * (1 - q / 84))) for q in (14 + reach_ * i / 9 for i in range(10))]
        arms += f'<path d="{smooth(pts, 3)}" opacity="{.4 + .6 * rnd(k, 7):.2f}"/>'
    spin = s.at({0: "transform:rotate(0)", 100: "transform:rotate(-360deg)"}, dur=20, ease="linear", delay=0)
    spots = {96: 5, 84: 14, 72: 24, 62: 34, 53: 44}
    here = f"transform:translate({n(px)}px,{n(py)}px)"
    frames = {0: here, 3: here} | {(at, 100) if left == 53 else at: f"transform:translate({n(x_(left))}px,{n(y_(left))}px)" for left, at in spots.items()}
    back = s.at({(0, 2): "opacity:1", (3, 5): "opacity:0", (8, 100): "opacity:1"})
    art += f'<g{back}><g style="{here}"{s.at(frames, ease="linear")}><circle r="66" fill="url(#eye)"/><g{spin} fill="none" stroke="{t["ink"]}" stroke-width="1.4" stroke-linecap="round">{arms}</g><circle r="10" fill="{t["plate"]}" stroke="{t["ink"]}" stroke-width="1.8"/></g></g>'
    # the money runs back along the axis and splits between the responders
    sites = [(shore - 92, top + (axis - top) * q) for q in (.30, .50, .70, .90)] if narrow else [(shore - 84 + 14 * math.sin(k * 2.1), top + (axis - top) * q) for k, q in enumerate((.24, .46, .68, .88))]
    for i, (x, y) in enumerate(sites):
        bend = shore + 6 - 11 * i
        d = f"M{n(px)} {axis}H{n(bend + 26)}Q{n(bend)} {axis} {n(bend)} {n(axis - 22)}V{n(y + 18)}Q{n(bend)} {n(y)} {n(bend - 18)} {n(y)}H{n(x + 14)}" if axis - 22 > y + 18 else f"M{n(px)} {axis}H{n(bend + 26)}Q{n(bend)} {axis} {n(bend - 10)} {n((axis + y) / 2)}T{n(x + 14)} {n(y)}"
        art += f'<path d="{d}" fill="none" stroke="{t["accent"]}" stroke-width="2"{s.show(50 + 3 * i, 58 + 3 * i)}/>' + s.run(d, t["accent"], 48 + 3 * i, 64 + 3 * i, t["ink"], 3, 9)
        art += (f'<circle cx="{n(x)}" cy="{n(y)}" r="13" fill="{t["plate"]}" stroke="{t["mid"]}" stroke-width="1.8"/><g transform="translate({n(x)} {n(y)})"><g{s.pop(62 + 3 * i, 66 + 3 * i)}><circle r="13" fill="{t["accent"]}"/>'
                f'<path d="M-5 0l3.500 4 7-8" fill="none" stroke="{t["plate"]}" stroke-width="2.600" stroke-linecap="round" stroke-linejoin="round"/></g></g>')
    art += f'<g transform="translate({n(px)} {axis})"><circle r="8" fill="{t["accent"]}"/></g>' + s.ring(px, axis, 8, t["accent"], 46, 58, 4, 2)
    rules = ("Orange or red alert", "Landfall within 72 hours", "Confidence of 70 or more")
    if narrow:
        art += title(t, "LEVee", 34, 118, 104) + text("Paid 53 hours before landfall", 38, 716, 33, t["ink"], "strong")
        art += "".join(f'<circle cx="46" cy="{756 + 38 * i}" r="5" fill="{t["accent"]}"/>' + text(rule, 66, 765 + 38 * i, 27, t["ink"]) for i, rule in enumerate(rules))
        art += text("Hurricane Helene, replayed. Simulated", 38, 892, 25, t["mid"]) + text("payouts on PayPal's sandbox.", 38, 924, 25, t["mid"])
    else:
        art += title(t, "LEVee", 46, 124, 96) + "".join(text(row, 50, 164 + 27 * i, 20, t["mid"]) for i, row in enumerate(("Hurricane Helene,", "replayed.")))
        art += "".join(text(row, 50, 444 + 26 * i, 20, t["mid"]) for i, row in enumerate(("Simulated payouts,", "PayPal sandbox")))
        art += "".join(f'<g{s.show(26 + 6 * i, 30 + 6 * i, .3)}><circle cx="{n(x_(72) + 24)}" cy="{n(axis - 98 + 32 * i)}" r="4" fill="{t["accent"]}"/>' + text(rule, x_(72) + 40, axis - 91 + 32 * i, 20, t["ink"]) + "</g>" for i, rule in enumerate(rules))
        art += text("Paid 53 hours before landfall", x_(53) - 18, axis - 22, 22, t["ink"], "strong", "end", extra=halo(t))
    defs = (fade("window", shore, x_(72), t["ink"], 0, .07) + f'<radialGradient id="eye"><stop offset=".5" stop-color="{t["plate"]}"/><stop offset="1" stop-color="{t["plate"]}" stop-opacity="0"/></radialGradient>')
    return plate(t, w, h, "LEVee, Hurricane Helene replayed: three rules pass while the storm is 53 hours from landfall, and simulated payouts on PayPal's sandbox reach four responders on the coast.", art, defs, s)


# ---- Kavrix: the contour where a crowd turns dangerous -------------------------------------------------

def crowd(t, s, x0=0, y0=0, w=760, h=560, people=620):
    """Drawn around a hot spot at 380,280. The drone's frame searches, then settles on the crush."""
    hubs = [(380, 280, 104, 1.0), (200, 362, 88, .52), (535, 158, 80, .36)]
    dense = lambda x, y: sum(k * math.exp(-((x - a) / r) ** 2 - ((y - b) / (r * .82)) ** 2) for a, b, r, k in hubs) + .07 * noise(x / 60, y / 60, 12)
    spots, i = [], 0
    while len(spots) < people:
        i += 1
        x, y = 12 + (w - 24) * rnd(i, 1), 12 + (h - 24) * rnd(i, 2)
        if rnd(i, 3) < .05 + dense(x, y):
            spots.append((x, y, dense(x, y)))
    drift = s.at({(0, 100): "transform:none", 50: "transform:translate(4px,-3px)"}, dur=9, delay=0)
    art = f"<g{drift}>" + dots([p[:2] for p in spots if p[2] < .3], 2.4, t["faint"]) + dots([p[:2] for p in spots if .3 <= p[2] < .66], 2.7, t["mid"]) + dots([p[:2] for p in spots if p[2] >= .66], 3, t["ink"]) + "</g>"
    levels = [.16, .28, .40, .53, .66, .80, .93]
    lines = contours(dense, (0, 0, w, h), 8, levels)
    for k, lv in enumerate(levels):
        d = "".join(smooth(p) for p in lines[lv] if len(p) > 8)
        if lv == .66:
            pulse = s.at({(0, 100): "stroke-width:3.6px", 50: "stroke-width:5.6px"}, dur=3.5, delay=0)
            art += f'<path d="{d}" fill="{t["accent"]}" fill-opacity=".12" stroke="{t["accent"]}" stroke-width="3.6"{pulse}/>'
        else:
            art += f'<path d="{d}" fill="none" stroke="{t["mid"]}" stroke-width="1.4" opacity="{.35 + .08 * k:.2f}"/>'
    corner = "".join(f'<path d="M{sx * 150} {sy * 82}V{sy * 118}H{sx * 112}"/>' for sx in (-1, 1) for sy in (-1, 1))
    hold = "transform:translate(380px,280px)"
    search = s.at({0: hold, 8: "transform:translate(186px,374px)", 26: "transform:translate(250px,178px)", 44: "transform:translate(510px,178px)", (62, 100): hold})
    return art + f'<g style="{hold}"{search}><g fill="none" stroke="{t["ink"]}" stroke-width="3">{corner}</g><path d="M-12 0H12M0-12V12" stroke="{t["ink"]}" stroke-width="2"/></g>'


# ---- Finotch: the notch, open -------------------------------------------------------------------------

def notch(t, s, w=760, h=560):
    """The panel grows out of the notch and folds back into it. It is black in both themes, because it is hardware."""
    glass, soft, pale, hot = "#1B1E23", "#A1A1AA", "#F5F5F7", THEMES["dark"]["accent"]
    cx, wide, tall, top = 380, 600, 330, 62
    hills = "".join(f'<path d="{smooth([(x, 432 + 15 * k + 30 * noise(x / 150, k * .22, 17)) for x in range(36, w - 20, 16)], 8)}" opacity="{.8 - .07 * k:.2f}"/>' for k in range(9))
    out = f'<path d="M34 {h + 20}V{top + 20}Q34 {top} 54 {top}H{w - 54}Q{w - 34} {top} {w - 34} {top + 20}V{h + 20}" fill="{t["lift"]}" stroke="{t["faint"]}" stroke-width="2"/><g fill="none" stroke="{t["faint"]}" stroke-width="1.3">{hills}</g>'
    grow = s.at({(0, 74): "transform:none", (80, 96): f"transform:scale({200 / wide:.3f},{40 / tall:.3f})", 100: "transform:none"}, ease="cubic-bezier(.5,0,.1,1)")
    a = wide / 2
    out += f'<g transform="translate({cx} {top})"><g{grow}><path d="M{-a} 0H{a}V{tall - 38}Q{a} {tall} {a - 38} {tall}H{38 - a}Q{-a} {tall} {-a} {tall - 38}z" fill="#000"/></g>'
    inside = s.at({(0, 71): "opacity:1", (75, 97): "opacity:0", 100: "opacity:1"})
    closed = s.at({(0, 80): "opacity:0", (83, 94): "opacity:1", (96, 100): "opacity:0"})
    out += f'<g opacity="0"{closed}>' + text("16:20", 86, 28, 21, hot, "strong", "end") + f'<circle cx="-80" cy="20" r="7" fill="{soft}"/></g><g{inside}>'
    ring = 2 * math.pi * 74
    tick = s.at({0: "stroke-dashoffset:0", 72: f"stroke-dashoffset:{ring * .3:.0f}px", (76, 96): f"stroke-dashoffset:{ring * .3:.0f}px", 100: "stroke-dashoffset:0"}, ease="linear")
    bars = "".join(f'<rect x="{-254 + i * 14}" y="{n(-v)}" width="7" height="{n(2 * v)}" rx="3.500" fill="{pale}"/>' for i in range(17) for v in [7 + 30 * abs(math.sin(i * 1.3 + 1))])
    beat = s.at({(0, 100): "transform:none", 50: "transform:scaleY(.5)"}, dur=1.6, delay=0)
    out += (text("Synced lyrics", -254, 82, 32, pale, "strong") + f'<g transform="translate(0 158)"><g{beat}>{bars}</g></g>' + text("Next, 13:30", -254, 246, 26, soft) + text("Design review", -254, 284, 30, pale)
            + f'<path d="M34 56V{tall - 56}" stroke="{glass}" stroke-width="2.500"/><circle cx="160" cy="150" r="74" fill="none" stroke="{glass}" stroke-width="12"/><circle cx="160" cy="150" r="74" fill="none" stroke="{hot}" stroke-width="12" stroke-linecap="round" stroke-dasharray="{ring * .8:.0f} 500" transform="rotate(-90 160 150)"{tick}/>'
            + text("16:20", 160, 161, 36, pale, "strong", "middle") + text("Focus", 160, 284, 30, pale, anchor="middle"))
    out += "</g></g>"
    point = s.at({(0, 60): "transform:none", 72: "transform:translate(110px,110px)", (76, 92): "transform:translate(110px,110px)", (99, 100): "transform:none"})
    return out + f'<g transform="translate(566 360)"><g{point}><path d="M0 0V42L11 32L18 49L26 45.500L19 29H33z" fill="{t["ink"]}" stroke="{t["plate"]}" stroke-width="3" stroke-linejoin="round"/></g></g>'


# ---- Dusk: what stays above the horizon ------------------------------------------------------------------

def horizon(t, s, w=760, h=560):
    """Signals stay above the line. Below it: the answer, and the real fingerprint of the made-up record on the companion site."""
    scores = {"Hands": 82, "Reaction": 74, "Memory": 68, "Speech": 80}
    record = hashlib.sha256('{"Hands":82,"Reaction":74,"Memory":68,"Speech":80}'.encode()).digest()
    assert sum(scores.values()) / 4 >= 60
    cx, level, R, lines = 380, 330, 262, ""
    for i in range(33):
        y = level - 9 - i * 7.7
        half = math.sqrt(max(R * R - (level - y) ** 2, 0))
        if half < 24:
            continue
        kind, pts = i // 11, []
        for k in range(int(half * 2 / 5) + 1):
            x = cx - half + k * 5
            u, edge = (x - cx) / R, min(1, (half - abs(x - cx)) / 40)
            lift = (6.5 * math.sin(k * .82 + i) * (.55 + .45 * math.sin(k * .11 + i * 1.9)) if kind == 0  # voice
                    else 3.4 * math.sin(k * 1.35 + i * .7) if kind == 1  # tremor
                    else -19 * math.exp(-((u - .1 + .02 * i) / .028) ** 2) + 7 * math.exp(-((u - .16 + .02 * i) / .02) ** 2))  # reaction
            pts.append((x, y + lift * edge))
        lines += f'<path d="{smooth(pts, 3)}" opacity="{.45 + .5 * rnd(i, 3):.2f}"/>'
    breathe = s.at({(0, 100): "transform:none", 50: "transform:scaleY(1.03)"}, dur=9, delay=0)
    art = f'<g transform="translate(0 {level})"><g{breathe}><g transform="translate(0 {-level})" fill="none" stroke="{t["ink"]}" stroke-width="1.7">{lines}</g></g></g>'
    art += f'<path d="M0 {level}H{w}" stroke="{t["accent"]}" stroke-width="5"/>' + s.run(f"M0 {level}H{w}", t["accent"], 20, 46, t["ink"], 5, 8)
    bits = "".join(f'<rect x="{452 + (i % 16) * 16}" y="{level + 34 + (i // 16) * 12}" width="11" height="8" rx="1.500"/>' for i in range(256) if record[i // 8] >> (7 - i % 8) & 1)
    art += f'<g fill="{t["ink"]}"{s.show(48, 58)}>{bits}</g>'
    return art + f"<g{s.show(56, 64)}>" + text("Fit for duty", 58, level + 112, 66, t["ink"], "light", track=-1) + "</g>" + text("Goes public", 61, level + 160, 32, t["mid"])


# ---- the three shorter pieces, as one panel and one by one --------------------------------------------

COMPACT = {"kavrix": ("Kavrix", ("Warns officers as a", "crowd turns dangerous"), "Simulated drone view", crowd), "finotch": ("Finotch", ("The MacBook notch,", "put to work"), "On your Mac", notch),
           "dusk": ("Dusk", ("Privacy-preserving", "readiness screening"), "Made-up record", horizon)}
COMPACT_WORDS = ("Three more. Kavrix: contour lines over a simulated crowd mark where the crush risk turns high. Finotch: the MacBook notch opens into synced lyrics, the next meeting and a focus timer. "
                 "Dusk: health signals stay above a line, and only the answer, fit for duty, and a fingerprint go public.")


def compact(theme, narrow=False):
    t, s = THEMES[theme], Story(16, 82)
    w, h = (640, 1680) if narrow else (1200, 480)
    out = ""
    for i, (label, claim, note, scene) in enumerate(COMPACT.values()):
        x, y = (0, 560 * i) if narrow else (400 * i, 0)
        pad, size, small, tall = (34, 76, 29, 412) if narrow else (32, 58, 20, 296)
        wide = 640 if narrow else 400
        out += f'<svg x="{x}" y="{y + (560 - tall if narrow else h - tall)}" width="{wide}" height="{tall}" viewBox="0 0 760 560" preserveAspectRatio="xMidY{dict(Finotch="Min", Dusk="Max").get(label, "Mid")} slice">{scene(t, s)}</svg>'
        out += title(t, label, x + pad, y + (90 if narrow else 78), size)
        if narrow:
            out += text(" ".join(claim), x + pad + 3, y + 138, small, t["mid"])
        else:
            out += text(claim[0], x + pad + 2, y + 122, small, t["mid"]) + text(claim[1], x + pad + 2, y + 149, small, t["mid"])
        if i:
            out += f'<path d="{f"M0 {y}H{w}" if narrow else f"M{x} 0V{h}"}" stroke="{t["line"]}" stroke-width="1.5"/>'
    return plate(t, w, h, COMPACT_WORDS, out, "", s)


def single(name):
    """One of the three on its own plate, for its page on the companion site."""
    label, claim, note, scene = COMPACT[name]

    def draw(theme):
        t, s = THEMES[theme], Story(16, 82)
        body = scene(t, s) + text(note, 730, 34, 20, t["mid"], anchor="end", extra=halo(t))
        return plate(t, 760, 560, f"{label}: {' '.join(claim)}.", body, "", s)
    return draw


# ---- Dropwise: 200 requests, and where they went ----------------------------------------------------------

def dropwise(theme):
    """40 streams, 5 requests each: 9 return from cache, 14 go small, 17 go large (45 / 72 / 83 of 200)."""
    t, w, h, s = THEMES[theme], 1200, 420, Story(12, 0)
    gate, small, large = 520, (960, 130, 54), (948, 300, 84)
    art, lit = "", []
    for i in range(40):
        y0, y = 60 + i * 7.7, 210 + (i - 19.5) * 2.6
        head = f"M60 {n(y0 + 9 * math.sin(i / 4))}C240 {n(y0 - 8)} 340 {n(y)} {gate} {n(y)}"
        if i < 9:  # answered from cache: turns back at the gate
            r = 26 + (8 - i) * 5
            d = f"{head}C{n(gate + r * 1.3)} {n(y)} {n(gate + r * 1.3)} {n(y - 2 * r)} {gate} {n(y - 2 * r)}S{gate - 70} {n(y - 2 * r - 3)} {gate - 110} {n(y - 2 * r - 2)}"
        else:
            (cx, cy, r), k = (small, (i - 9) / 13 - .5) if i < 23 else (large, (i - 23) / 16 - .5)
            ey = cy + k * r * 1.7
            d = f"{head}C{gate + 170} {n(y)} {gate + 200} {n(ey)} {n(cx - math.sqrt(max(r * r - (ey - cy) ** 2, 0)))} {n(ey)}"
        art += f'<path d="{d}" stroke="{t["accent"] if i < 9 else t["mid"]}" stroke-width="1.4" opacity="{1 if i < 9 else .6}"/>'
        if i in (3, 6, 14, 20, 28, 35):
            lit.append((d, t["accent"] if i < 9 else t["ink"]))
    art = f'<g fill="none">{art}</g>' + "".join(s.run(d, c, 4 + 12 * k, 30 + 12 * k, c, 2, 7) for k, (d, c) in enumerate(lit))
    art += "".join(f'<path d="M{gate + 5 * k} 128V292" stroke="{t["ink"]}" stroke-width="1.5"/>' for k in (-1, 0, 1))
    for (cx, cy, r), count, word in ((small, "72", "small model"), (large, "83", "large model")):
        art += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{t["lift"]}" stroke="{t["ink"]}" stroke-width="1.6"/>' + text(count, cx, cy + r * .26, r * .8, t["ink"], "light", "middle") + text(word, cx + r + 18, cy + 7, 21, t["mid"])
    art += text("45", 396, 70, 46, t["accent"], "light", "end") + text("from cache", 396, 98, 21, t["mid"], anchor="end") + text("200 requests", 60, 396, 21, t["mid"])
    return plate(t, w, h, "Dropwise: of 200 requests, 45 are answered from cache, 72 go to a small model and 83 to a large one.", art, "", s)


WIDE = {"vantage": vantage, "yonder": yonder, "levee": levee, "compact": compact}  # across the page, with a narrow cut for phones
MORE = {name: single(name) for name in COMPACT} | {"dropwise": dropwise}


def artworks():
    out = {}
    for theme in THEMES:
        out |= {f"{name}-{theme}.svg": draw(theme) for name, draw in (WIDE | MORE).items()}
        out |= {f"{name}-mobile-{theme}.svg": draw(theme, True) for name, draw in WIDE.items()}
    return out

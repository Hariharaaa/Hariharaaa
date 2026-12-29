"""The project artworks. Each one acts out what the product does, and the accent marks the point where a rule makes the call.

The wide ones also come in a narrow cut for phones. Everything is drawn from numbers in the project's own case study.
"""
import hashlib
import math

from draw_brand import THEMES, fade, light, plate
from svgkit import Story, contours, n, noise, smooth, text


def rnd(k, s):
    return (math.sin(k * 127.1 + s * 311.7) * 43758.5453) % 1


def dots(points, r, color, opacity=1.0):
    """Many round dots in one path."""
    return f'<path d="{"".join(f"M{n(x)} {n(y)}h0" for x, y in points)}" stroke="{color}" stroke-width="{n(2 * r)}" stroke-linecap="round" opacity="{opacity:g}"/>' if points else ""


# ---- Vantage: a hundred lines, a thousand rupees each -------------------------------------------

def vantage(theme, narrow=False):
    """The same made-up portfolio as the puzzle in the README: 6 + 3 + 3 of the 100 lines end in one bank."""
    t, s = THEMES[theme], Story(14, 0)
    w, h = (640, 760) if narrow else (1200, 560)
    funds = [("Fund A", 50, 6), ("Fund B", 30, 3), ("Fund C", 20, 3)]
    xl, xr = (40, 474) if narrow else (250, 830)
    top, tall, gap = (150, 500, 52) if narrow else (74, 372, 30)
    unit = (tall - 2 * gap) / 100
    companies = [7, 5, 9, 6, 0, 8, 6, 10, 5, 9, 7, 6, 10]  # where the other 88 lines go; the fifth is the shared one
    assert sum(companies) + 12 == 100
    slot_gap = 11 if narrow else 9
    unit2 = (tall - slot_gap * (len(companies) - 1)) / 100
    # every company's landing places, top to bottom
    slots, y = [], top
    for size in companies:
        size = size or 12
        slots.append([y + (k + .5) * unit2 for k in range(size)])
        y += size * unit2 + slot_gap
    other = [(c, k) for k in range(10) for c in range(len(companies)) if companies[c] and k < companies[c]]
    shared, out, hot, bars, y, at = list(slots[4]), "", [], "", top, 0
    for f, (label, lines, common) in enumerate(funds):
        mids = [y + (k + .5) * unit for k in range(lines)]
        chosen = {round((k + 1) * lines / (common + 1)) for k in range(common)}
        for k, a in enumerate(mids):
            if k in chosen:
                b = shared.pop(0)
            else:
                c, place = other[at]
                b, at = slots[c][place], at + 1
            mid = (xr - xl) * .5
            d = f"M{xl} {n(a)}C{n(xl + mid)} {n(a)} {n(xr - mid)} {n(b)} {xr} {n(b)}"
            if k in chosen:
                hot.append((f, d))
            else:
                out += f'<path d="{d}"/>'
        bars += f'<path d="M{xl - 4} {n(y)}V{n(y + lines * unit)}" stroke="{t["ink"]}" stroke-width="3"/>'
        money = f"₹{lines},000"
        if narrow:
            bars += text(label, xl - 4, y - 14, 24, t["ink"], "strong") + text(money, xl + 84, y - 14, 24, t["mid"])
        else:
            bars += text(label, xl - 28, y + lines * unit / 2 - 2, 25, t["ink"], anchor="end") + text(money, xl - 28, y + lines * unit / 2 + 24, 20, t["mid"], anchor="end")
        y += lines * unit + gap
    for i, places in enumerate(slots):
        c, wide = (t["accent"], 5) if i == 4 else (t["mid"], 2.5)
        bars += f'<path d="M{xr + 5} {n(places[0] - unit2 / 2)}V{n(places[-1] + unit2 / 2)}" stroke="{c}" stroke-width="{wide}"/>'
    middle = (slots[4][0] + slots[4][-1]) / 2
    art = f'<g fill="none" stroke="{t["mid"]}" stroke-width="1" opacity="{.42 if t["dark"] else .55}">{out}</g><g fill="none" stroke="{t["accent"]}" stroke-width="1.9">{"".join(f"<path d={chr(34)}{d}{chr(34)}/>" for _, d in hot)}</g>{bars}'
    for i, (f, d) in enumerate(hot):
        if i in (1, 4, 7, 10):
            art += s.run(d, t["accent"], 4 + f * 20 + (i % 3) * 4, 32 + f * 20 + (i % 3) * 4, t["ink"], 2.6, 8)
    if narrow:
        art += (text("12%", xr + 22, middle + 14, 62, t["accent"], "light") + text("in one", xr + 24, middle + 48, 24, t["ink"]) + text("bank", xr + 24, middle + 77, 24, t["ink"])
                + text("One line is ₹1,000", xl - 4, 70, 27, t["ink"]) + text("Made-up portfolio of ₹1,00,000", xl - 4, h - 44, 24, t["mid"]))
    else:
        art += (text("12%", xr + 32, middle + 22, 84, t["accent"], "light", track=-2) + text("in one bank, held three ways", xr + 36, middle + 60, 22, t["ink"])
                + text("One line is ₹1,000 of a made-up ₹1,00,000 portfolio", xl - 6, h - 44, 20, t["mid"]))
    return plate(t, w, h, "Vantage: a hundred lines run from three funds to thirteen companies. Twelve of them, from all three funds, end in the same bank.", art, "", s)


# ---- Yonder: a galaxy worked out, not stored -------------------------------------------------------

def planet(t, x, y, r, seed, tilt=-18):
    bands = "".join(f'<ellipse cy="{n(r * k)}" rx="{n(r * math.sqrt(1 - k * k))}" ry="{n(r * .16 * math.sqrt(1 - k * k))}" opacity="{.3 + .5 * rnd(seed, i):.2f}"/>' for i, k in enumerate((-.8, -.6, -.42, -.2, .05, .3, .5, .72, .88)))
    return (f'<g transform="translate({n(x)} {n(y)}) rotate({tilt})"><circle r="{n(r)}" fill="{t["plate"]}"/><g fill="none" stroke="{t["mid"]}" stroke-width="1.1">{bands}</g>'
            f'<circle r="{n(r)}" fill="url(#shade{seed})"/><circle r="{n(r)}" fill="none" stroke="{t["ink"]}" stroke-width="1.5"/></g>')


def yonder(theme, narrow=False):
    t, s = THEMES[theme], Story(20, 6)
    w, h = (640, 760) if narrow else (1200, 520)
    cx, cy, R = (330, 340, 330) if narrow else (560, 236, 470)
    tiers = ([], [], [])
    for i in range(1300):
        a = rnd(i, 1) ** .7
        loose = rnd(i, 2) + rnd(i, 6) - 1  # most stars keep to an arm, a few wander
        arm = i % 2 * math.pi + a * 5.2 + loose * (1.5 if i % 4 else 3.1)
        tiers[0 if rnd(i, 3) < .62 else 1 if rnd(i, 3) < .92 else 2].append((R * a * math.cos(arm), R * a * math.sin(arm)))
    turn = s.at({0: "transform:rotate(0)", 100: "transform:rotate(360deg)"}, dur=240, ease="linear", delay=0)
    galaxy = (f'<g transform="translate({cx} {cy}) rotate(-14) scale(1 .42)"><g{turn}>' + dots(tiers[0], 1.1, t["mid"], .75) + dots(tiers[1], 1.8, t["ink"], .75) + dots(tiers[2], 2.8, t["ink"])
              + "</g></g>" + f'<ellipse cx="{cx}" cy="{cy}" rx="{n(R * .42)}" ry="{n(R * .24)}" transform="rotate(-14 {cx} {cy})" fill="url(#core)"/>')
    worlds = [(96, 560, 58, 1), (548, 470, 34, 2), (520, 118, 24, 3)] if narrow else [(150, 398, 74, 1), (700, 446, 34, 2), (1032, 128, 58, 3)]
    (ax, ay, ar, _), (bx, by, br, _), (tx, ty, tr, _) = worlds
    # the flight: from the first world, past the second, down onto the third
    p0, p1, p2, p3 = (ax + ar * .8, ay - ar * .7), (ax + (tx - ax) * .3, ay - 190), (bx - 60, by - 170), (tx - tr * .62, ty + tr * .92)
    if narrow:
        p1, p2 = (250, 640), (470, 340)
    bez = lambda q: tuple(sum(c * p[i] for c, p in zip(((1 - q) ** 3, 3 * q * (1 - q) ** 2, 3 * q * q * (1 - q), q ** 3), (p0, p1, p2, p3))) for i in (0, 1))
    path = f"M{n(p0[0])} {n(p0[1])}C{n(p1[0])} {n(p1[1])} {n(p2[0])} {n(p2[1])} {n(p3[0])} {n(p3[1])}"
    frames = {}
    for k in range(25):
        q = k / 24
        e = q * q * (3 - 2 * q)
        (x, y), (x2, y2) = bez(e), bez(min(e + .01, 1)) if e < .99 else bez(1)
        x0_, y0_ = bez(max(e - .01, 0))
        turn_ = math.degrees(math.atan2(y2 - y0_, x2 - x0_))
        frames[n(8 + 74 * q)] = f"transform:translate({n(x)}px,{n(y)}px) rotate({n(turn_)}deg)"
    last = frames[n(82)]
    steps = {(0, 8) if k == n(8) else (82, 100) if k == n(82) else float(k): v for k, v in frames.items()}
    fly = s.at(steps, ease="linear")
    ship = f'<g style="{last}"{fly}><path d="M15 0L-9-8L-4 0L-9 8z" fill="{t["ink"]}"/></g>'
    # the star under the cross: its place is all there is to it
    sx, sy = (182, 214) if narrow else (404, 128)
    blink = s.at({(0, 100): "transform:none", 50: "transform:scale(1.12)"}, dur=5, delay=0)
    cross = (f'<g transform="translate({sx} {sy})"><g{blink} fill="none" stroke="{t["accent"]}" stroke-width="2"><circle r="20"/><path d="M-32 0H-12M12 0H32M0-32V-12M0 12V32"/></g><circle r="4" fill="{t["accent"]}"/></g>')
    if narrow:
        words = text("640,000,000,000 stars", 40, 664, 40, t["ink"], "light", track=-.5) + text("None of them stored", 40, 706, 27, t["mid"])
        tag = text("Browser = blockchain", sx + 46, sy - 22, 24, t["accent"], "strong", extra=f' stroke="{t["plate"]}" stroke-width="9" paint-order="stroke" stroke-linejoin="round"')
    else:
        words = text("640,000,000,000 stars", 1156, 440, 42, t["ink"], "light", "end", -.5) + text("None of them stored", 1156, 474, 22, t["mid"], anchor="end")
        tag = text("Browser = blockchain", sx + 46, sy - 18, 21, t["accent"], "strong", extra=f' stroke="{t["plate"]}" stroke-width="9" paint-order="stroke" stroke-linejoin="round"')
    defs = (f'<radialGradient id="core"><stop stop-color="{t["ink"] if t["dark"] else "#FFFFFF"}" stop-opacity="{.5 if t["dark"] else 1}"/><stop offset=".35" stop-color="{t["ink"] if t["dark"] else "#FFFFFF"}" stop-opacity="{.14 if t["dark"] else .8}"/><stop offset="1" stop-color="{t["ink"] if t["dark"] else "#FFFFFF"}" stop-opacity="0"/></radialGradient>'
            + "".join(f'<radialGradient id="shade{k}" cx=".32" cy=".28" r=".9"><stop stop-color="{t["plate"]}" stop-opacity="0"/><stop offset="1" stop-color="{"#000000" if t["dark"] else "#8A9098"}" stop-opacity="{.85 if t["dark"] else .6}"/></radialGradient>' for k in (1, 2, 3)))
    art = (galaxy + f'<path d="{path}" fill="none" stroke="{t["ink"]}" stroke-width="1.4" stroke-dasharray="2 7" stroke-linecap="round" opacity=".7"/>' + "".join(planet(t, *p) for p in worlds) + ship + cross + tag + words)
    return plate(t, w, h, "Yonder: a slowly turning galaxy. A lander flies from one planet to another, and one star is checked in the browser and on the blockchain.", art, defs, s)


# ---- LEVee: paid while the storm is still at sea ------------------------------------------------------

def levee(theme):
    t, w, h, s = THEMES[theme], 760, 640, Story(16, 78)
    coast = [(208 + 34 * noise(y / 92, 2, 31) + 12 * noise(y / 34, 5, 8), y) for y in range(-10, h + 20, 12)]
    d = smooth(coast, 6)
    land = "".join(f'<path d="{smooth([(x - 13 * k - 8 * k * noise(y / 110, k, 4), y) for x, y in coast], 6)}" opacity="{.75 - .1 * k:.2f}"/>' for k in range(1, 7))
    art = f'<g fill="none" stroke="{t["faint"]}" stroke-width="1.1">{land}</g><path d="{d}" fill="none" stroke="{t["ink"]}" stroke-width="2"/>'
    track = lambda q: (706 - 470 * q, 132 + 250 * q ** 1.5 - 60 * math.sin(q * 2.6))  # q: 0 is 96 hours out, 1 is landfall
    hours = lambda left: (96 - left) / 96
    # the cone of where it might go, narrowing as it nears
    upper, lower = [], []
    for i in range(13):
        q = hours(53) + (1 - hours(53)) * i / 12
        x, y = track(q)
        spread = 6 + 84 * (i / 12) ** .9
        upper.append((x + spread * .42, y - spread))
        lower.append((x - spread * .42, y + spread))
    art += f'<path d="M{"L".join(f"{n(x)} {n(y)}" for x, y in upper + lower[::-1])}z" fill="{t["mid"]}" opacity=".13"/>'
    art += f'<path d="M{"L".join(f"{n(x)} {n(y)}" for x, y in (track(i / 24) for i in range(25)))}" fill="none" stroke="{t["mid"]}" stroke-width="1.6" stroke-dasharray="2 8" stroke-linecap="round"/>'
    for left in (84, 24):
        x, y = track(hours(left))
        art += f'<circle cx="{n(x)}" cy="{n(y)}" r="5" fill="{t["plate"]}" stroke="{t["ink"]}" stroke-width="1.8"/>' + text(f"{left} h", x + 4, y + 40, 24, t["mid"], "text", "middle", extra=f' stroke="{t["plate"]}" stroke-width="8" paint-order="stroke" stroke-linejoin="round"')
    # the storm: bent lines round an empty eye
    arms = ""
    for k in range(26):
        a0 = k * math.tau / 26
        pts = [(r_ * math.cos(a0 + 3.1 * (1 - r_ / 96) ** 1.0), r_ * math.sin(a0 + 3.1 * (1 - r_ / 96))) for r_ in [17 + (62 + 26 * rnd(k, 4)) * i / 9 for i in range(10)]]
        arms += f'<path d="{smooth(pts, 3)}" opacity="{.45 + .5 * rnd(k, 7):.2f}"/>'
    spin = s.at({0: "transform:rotate(0)", 100: "transform:rotate(-360deg)"}, dur=18, ease="linear", delay=0)
    spots = {96: 2, 84: 12, 72: 24, 62: 40, 53: 60}
    frames = {}
    for left, at in spots.items():
        x, y = track(hours(left))
        frames[(0, at) if left == 96 else (at, 100) if left == 53 else at] = f"transform:translate({n(x)}px,{n(y)}px)"
    x, y = track(hours(53))
    art += f'<g style="transform:translate({n(x)}px,{n(y)}px)"{s.at(frames, ease="linear")}><circle r="20" fill="{t["plate"]}"/><g{spin} fill="none" stroke="{t["ink"]}" stroke-width="1.5" stroke-linecap="round">{arms}</g><circle r="13" fill="{t["plate"]}" stroke="{t["ink"]}" stroke-width="2"/></g>'
    # the call, then the money
    gate, sites = (250, 456), [(66, 150), (110, 272), (64, 384), (128, 506)]
    art += "".join(f'<path d="M{gate[0]} {gate[1]}C{gate[0] - 60} {gate[1]} {x + 90} {y} {x + 14} {y}" fill="none" stroke="{t["accent"]}" stroke-width="2.2"{s.show(46 + 2 * i, 52 + 2 * i, .0)}/>' for i, (x, y) in enumerate(sites))
    art += "".join(s.run(f"M{gate[0]} {gate[1]}C{gate[0] - 60} {gate[1]} {x + 90} {y} {x + 14} {y}", t["accent"], 46 + 2 * i, 60 + 2 * i, t["ink"], 3, 14) for i, (x, y) in enumerate(sites))
    for i, (x, y) in enumerate(sites):
        art += (f'<circle cx="{x}" cy="{y}" r="13" fill="{t["plate"]}" stroke="{t["mid"]}" stroke-width="2"/><g transform="translate({x} {y})"><g{s.pop(56 + 2 * i, 61 + 2 * i)}><circle r="13" fill="{t["accent"]}"/>'
                f'<path d="M-5 0l3.500 4 7-8" fill="none" stroke="{t["plate"]}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></g></g>')
    art += f'<path d="M{gate[0]} {gate[1] - 56}V{gate[1] + 56}" stroke="{t["ink"]}" stroke-width="2"/><circle cx="{gate[0]}" cy="{gate[1]}" r="9" fill="{t["accent"]}"/>' + s.ring(*gate, 10, t["accent"], 44, 56, 4, 2)
    for i, rule in enumerate(("Orange or red alert", "Landfall within 72 hours", "Confidence of 70 or more")):
        art += f'<g{s.show(26 + 6 * i, 30 + 6 * i, .3)}>' + f'<circle cx="286" cy="{n(gate[1] - 40 + 40 * i)}" r="4" fill="{t["accent"]}"/>' + text(rule, 304, gate[1] - 32 + 40 * i, 25, t["ink"]) + "</g>"
    art += f'<path fill="{t["plate"]}" d="M0 560H{w}V{h}H0z"/><path d="M0 560H{w}" stroke="{t["line"]}" stroke-width="1.5"/>' + text("Paid 53 hours before landfall", 40, 608, 28, t["ink"], "strong")
    art += text("Replay, sandbox money", w - 36, 608, 23, t["mid"], anchor="end")
    return plate(t, w, h, "LEVee, replayed with sandbox money: three rules pass while a hurricane is still at sea, and four responders on the coast are paid 53 hours before landfall.", art, "", s)


# ---- Kavrix: the contour where a crowd turns dangerous -------------------------------------------------

def kavrix(theme):
    t, w, h, s = THEMES[theme], 760, 640, Story(14, 80)
    hubs = [(430, 292, 104, 1.0), (250, 374, 88, .52), (585, 170, 80, .36)]
    dense = lambda x, y: sum(k * math.exp(-((x - a) / r) ** 2 - ((y - b) / (r * .82)) ** 2) for a, b, r, k in hubs) + .07 * noise(x / 60, y / 60, 12)
    people, i = [], 0
    while len(people) < 620:
        i += 1
        x, y = 24 + 712 * rnd(i, 1), 24 + 510 * rnd(i, 2)
        if rnd(i, 3) < .05 + dense(x, y):
            people.append((x, y, dense(x, y)))
    drift = s.at({(0, 100): "transform:none", 50: "transform:translate(4px,-3px)"}, dur=9, delay=0)
    art = f"<g{drift}>" + dots([p[:2] for p in people if p[2] < .3], 2.4, t["faint"]) + dots([p[:2] for p in people if .3 <= p[2] < .66], 2.7, t["mid"]) + dots([p[:2] for p in people if p[2] >= .66], 3, t["ink"]) + "</g>"
    levels = [.16, .28, .40, .53, .66, .80, .93]
    lines = contours(dense, (0, 0, w, 560), 8, levels)
    for k, lv in enumerate(levels):
        d = "".join(smooth(p) for p in lines[lv] if len(p) > 8)
        if lv == .66:
            pulse = s.at({(0, 100): "stroke-width:3.6px", 50: "stroke-width:5.4px"}, dur=3.5, delay=0)
            art += f'<path d="{d}" fill="{t["accent"]}" fill-opacity=".1" stroke="{t["accent"]}" stroke-width="3.6"{pulse}/>'
        else:
            art += f'<path d="{d}" fill="none" stroke="{t["mid"]}" stroke-width="1.3" opacity="{.35 + .08 * k:.2f}"/>'
    # the drone's frame: it searches, then settles on the crush
    corner = "".join(f'<path d="M{sx * 150} {sy * 82}V{sy * 118}H{sx * 112}"/>' for sx in (-1, 1) for sy in (-1, 1))
    hold = "transform:translate(430px,292px)"
    search = s.at({0: hold, 8: "transform:translate(236px,386px)", 26: "transform:translate(300px,190px)", 44: "transform:translate(560px,190px)", (62, 100): hold})
    drone = '<path d="M-26-9L26 9M-26 9L26-9"/><circle cx="-31" cy="-11" r="10"/><circle cx="31" cy="-11" r="10"/><circle cx="-31" cy="11" r="10"/><circle cx="31" cy="11" r="10"/>'
    art += f'<g style="{hold}"{search}><g fill="none" stroke="{t["ink"]}" stroke-width="2.6">{corner}</g><g transform="translate(0 -152)" fill="none" stroke="{t["ink"]}" stroke-width="2">{drone}</g></g>'
    art += f'<path fill="{t["plate"]}" d="M0 556H{w}V{h}H0z"/><path d="M0 556H{w}" stroke="{t["line"]}" stroke-width="1.5"/>'
    art += (f'<path d="M40 598h34" stroke="{t["accent"]}" stroke-width="4"/>' + text("Crush risk high", 90, 607, 28, t["ink"], "strong") + text("Simulated drone view", w - 36, 606, 23, t["mid"], anchor="end"))
    return plate(t, w, h, "Kavrix, simulated: seen from a drone, a crowd packs together. Contour lines show density, and one marks where the crush risk turns high.", art, "", s)


# ---- Finotch: the notch, open -------------------------------------------------------------------------

def finotch(theme, narrow=False):
    t, s = THEMES[theme], Story(16, 40)
    w, h = (640, 700) if narrow else (1200, 520)
    cx, open_w, open_h, top = (320, 552, 470, 78) if narrow else (600, 880, 296, 62)
    shell, glass, soft, pale = "#000000", "#17191D", "#9CA2AA", "#ECEEF0"  # the notch is black in both themes, because it is hardware
    accent = THEMES["dark"]["accent"]
    out = ""
    # the display it hangs from, with a quiet desktop behind it
    edge = 26 if narrow else 96
    out += f'<path d="M{edge} {h + 20}V{top + 16}Q{edge} {top} {edge + 16} {top}H{w - edge - 16}Q{w - edge} {top} {w - edge} {top + 16}V{h + 20}" fill="{t["lift"]}" stroke="{t["faint"]}" stroke-width="2"/>'
    hills = "".join(f'<path d="{smooth([(x, h - 126 + 17 * k + 34 * noise(x / 150, k * .22, 17)) for x in range(edge + 2, w - edge + 6, 16)], 8)}" opacity="{.7 - .07 * k:.2f}"/>' for k in range(8))
    out += f'<g fill="none" stroke="{t["faint"]}" stroke-width="1.1">{hills}</g>'
    # the panel, clipped by a shape that grows out of the notch
    sx, sy = 190 / open_w, 34 / open_h
    grow = s.at({(0, 74): "transform:none", (80, 96): f"transform:scale({sx:.3f},{sy:.3f})", 100: "transform:none"}, ease="cubic-bezier(.5,0,.1,1)")
    body = f"M{-open_w / 2} 0H{open_w / 2}V{open_h - 34}Q{open_w / 2} {open_h} {open_w / 2 - 34} {open_h}H{-open_w / 2 + 34}Q{-open_w / 2} {open_h} {-open_w / 2} {open_h - 34}z"
    out += f'<g transform="translate({cx} {top})"><g{grow}><path d="{body}" fill="{shell}"/></g>'
    inside = s.at({(0, 71): "opacity:1", (75, 97): "opacity:0", 100: "opacity:1"})
    closed = s.at({(0, 80): "opacity:0", (83, 94): "opacity:1", (96, 100): "opacity:0"})
    out += f'<g opacity="0"{closed}>' + text("24:59", 84, 23, 17, accent, "strong", "end") + f'<circle cx="-78" cy="17" r="6" fill="{soft}"/></g><g{inside}>'
    ring = 2 * math.pi * 58
    tick = s.at({0: "stroke-dashoffset:0", 72: f"stroke-dashoffset:{ring * .34:.0f}px", (76, 96): f"stroke-dashoffset:{ring * .34:.0f}px", 100: "stroke-dashoffset:0"}, ease="linear")

    def music(x, y, k=1):
        bars = "".join(f'<rect x="{n(x + 128 * k + i * 11)}" y="{n(y + 78 - a)}" width="5" height="{n(2 * a)}" rx="2.500" fill="{pale}"/>' for i in range(13) for a in [5 + 17 * abs(math.sin(i * 1.3 + 1))])
        beat = s.at({(0, 100): "transform:none", 50: "transform:scaleY(.55)"}, dur=1.6, delay=0)
        grooves = "".join(f'<circle cx="{n(x + 52)}" cy="{n(y + 52)}" r="{r}"/>' for r in (12, 20, 28, 36))
        return (f'<rect x="{x}" y="{y}" width="104" height="104" rx="16" fill="{glass}"/><g fill="none" stroke="{soft}" stroke-width="1.4">{grooves}</g>'
                + text("Synced lyrics", x + 128, y + 24, 22, pale, "strong") + f'<g transform="translate(0 {y + 78})"><g{beat}><g transform="translate(0 {-(y + 78)})">{bars}</g></g></g>')

    def timer(x, y):
        return (f'<circle cx="{x}" cy="{y}" r="58" fill="none" stroke="{glass}" stroke-width="9"/><circle cx="{x}" cy="{y}" r="58" fill="none" stroke="{accent}" stroke-width="9" stroke-linecap="round" stroke-dasharray="{ring * .82:.0f} 400" transform="rotate(-90 {x} {y})"{tick}/>'
                + text("Focus", x, y + 8, 23, pale, "strong", "middle"))

    def today(x, y, wide):
        rows = ""
        for i, (time, what) in enumerate((("10:00", "Standup"), ("13:30", "Design review"), ("16:00", "Demo"))):
            yy = y + 24 + i * 42
            rows += text(time, x, yy, 21, soft) + text(what, x + 74, yy, 21, pale) + (f'<rect x="{x + wide - 62}" y="{yy - 23}" width="62" height="32" rx="16" fill="{pale}"/>' + text("Join", x + wide - 31, yy, 18, "#000000", "strong", "middle") if i == (1 if narrow else 0) else "")
        return rows

    if narrow:
        out += music(-238, 62) + f'<path d="M-238 196H238" stroke="{glass}" stroke-width="2"/>' + today(-238, 224, 476) + f'<path d="M-238 354H238" stroke="{glass}" stroke-width="2"/>'
        out += text("Focus timer", -238, 416, 24, pale, "strong") + f'<path d="M-90 408H150" stroke="{glass}" stroke-width="9" stroke-linecap="round"/><path d="M-90 408H60" stroke="{accent}" stroke-width="9" stroke-linecap="round"/>' + text("16:20", 238, 416, 24, accent, "strong", "end")
    else:
        out += music(-396, 84) + f'<path d="M-90 70V250M108 70V250" stroke="{glass}" stroke-width="2"/>' + timer(10, 148) + text("16:20 left", 10, 246, 20, accent, "strong", "middle") + today(140, 90, 262)
    out += "</g></g>"
    # the pointer that opens it
    point = s.at({(0, 60): "transform:none", 72: "transform:translate(150px,190px)", (76, 92): "transform:translate(150px,190px)", 99: "transform:none", 100: "transform:none"})
    px, py = (cx + 150, top + open_h - 8) if narrow else (cx + 300, top + open_h - 26)
    out += f'<g transform="translate({px} {py})"><g{point}><path d="M0 0V30L8 23L13 35L18.500 32.500L13.500 21H24z" fill="{t["ink"]}" stroke="{t["plate"]}" stroke-width="2.500" stroke-linejoin="round"/></g></g>'
    return plate(t, w, h, "Finotch: the MacBook notch opens into music with synced lyrics, a focus timer and today's calendar, then closes with the countdown still showing.", out, "", s)


# ---- Dusk: what stays above the horizon ------------------------------------------------------------------

def dusk(theme):
    t, w, h, s = THEMES[theme], 760, 640, Story(14, 86)
    cx, horizon, R = 380, 348, 238
    scores = {"Hands": 82, "Reaction": 74, "Memory": 68, "Speech": 80}  # the made-up worker on the companion site
    record = hashlib.sha256('{"Hands":82,"Reaction":74,"Memory":68,"Speech":80}'.encode()).digest()
    # the private half: a rising disc made of the three signals
    lines = ""
    for i in range(31):
        y = horizon - 9 - i * 7.4
        half = math.sqrt(max(R * R - (horizon - y) ** 2, 0))
        if half < 24:
            continue
        kind, pts = i // 11, []
        for k in range(int(half * 2 / 5) + 1):
            x = cx - half + k * 5
            u = (x - cx) / R
            edge = min(1, (half - abs(x - cx)) / 40)
            lift = (6.5 * math.sin(k * .82 + i) * (.55 + .45 * math.sin(k * .11 + i * 1.9)) if kind == 0  # voice
                    else 3.4 * math.sin(k * 1.35 + i * .7) if kind == 1  # tremor
                    else -19 * math.exp(-((u - .1 + .02 * i) / .028) ** 2) + 7 * math.exp(-((u - .16 + .02 * i) / .02) ** 2))  # reaction
            pts.append((x, y + lift * edge))
        lines += f'<path d="{smooth(pts, 3)}" opacity="{.5 + .4 * rnd(i, 3):.2f}"/>'
    breathe = s.at({(0, 100): "transform:none", 50: "transform:scaleY(1.03)"}, dur=9, delay=0)
    art = f'<path fill="url(#lt)" d="M0 0H{w}V{horizon}H0z"/><g transform="translate(0 {horizon})"><g{breathe}><g transform="translate(0 {-horizon})" fill="none" stroke="{t["ink"]}" stroke-width="1.35">{lines}</g></g></g>'
    art += text("Stays private", 40, 66, 28, t["ink"], "strong") + text("Voice, hands, reaction, memory", 40, 100, 23, t["mid"])
    # the horizon is the rule
    average = round(sum(scores.values()) / 4)
    art += f'<path d="M0 {horizon}H{w}" stroke="{t["accent"]}" stroke-width="4"/>' + s.run(f"M0 {horizon}H{w}", t["accent"], 20, 46, t["ink"], 4, 8)
    art += text("An average of 60 or more", 40, horizon + 42, 25, t["accent"], "strong")
    # the public half: the answer and the fingerprint of the full record
    cell, gx, gy = 15.5, 470, horizon + 34
    bits = "".join(f'<rect x="{n(gx + (i % 16) * cell)}" y="{n(gy + (i // 16) * cell)}" width="11.500" height="11.500" rx="1.500"/>' for i in range(256) if record[i // 8] >> (7 - i % 8) & 1)
    art += f'<g fill="{t["ink"]}"{s.show(48, 58)}>{bits}</g>'
    art += f"<g{s.show(56, 64)}>" + text("Fit for duty", 38, horizon + 134, 62, t["ink"], "light", track=-1) + "</g>"
    art += text("Goes public", 40, 572, 28, t["ink"], "strong") + text("The answer and a fingerprint", 40, 606, 23, t["mid"])
    assert average >= 60
    return plate(t, w, h, "Dusk: voice, tremor and reaction signals stay above a horizon line. Below it, only the answer, fit for duty, and a fingerprint of the record go public.", art, light(t, cx, horizon, 330, .12), s)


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


WIDE = {"vantage": vantage, "yonder": yonder, "finotch": finotch}  # across the page, with a narrow cut for phones
SIDE = {"levee": levee, "kavrix": kavrix, "dusk": dusk}  # beside their text
MORE = {"dropwise": dropwise}  # inside the longer list


def artworks():
    out = {}
    for theme in THEMES:
        out |= {f"{name}-{theme}.svg": draw(theme) for name, draw in (WIDE | SIDE | MORE).items()}
        out |= {f"{name}-mobile-{theme}.svg": draw(theme, True) for name, draw in WIDE.items()}
    return out

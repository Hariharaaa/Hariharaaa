"""Draws every image in assets/. Run: python3 scripts/build_assets.py"""
import json
import math
from pathlib import Path

from svgkit import MOTION, contours, measure, n, node, noise, signal, smooth, svg, text

OUT = Path(__file__).parent.parent / "assets"

THEMES = {
    "dark": dict(bg="#0D1117", ink="#F0F6FC", dim="#8B949E", line="#30363D", violet="#8B5CF6",
                 soft="#A78BFA", sky="#38BDF8", head="#FFFFFF", far="#4A5568", glow=.20),
    "light": dict(bg="#FFFFFF", ink="#1F2328", dim="#59636E", line="#D1D9E0", violet="#7C3AED",
                  soft="#8B5CF6", sky="#0284C7", head="#4C1D95", far="#C3CCD6", glow=.10),
}


def mix(a, b, t):
    a, b = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (a, b))
    return "#" + "".join(f"{round(x + (y - x) * max(0, min(1, t))):02X}" for x, y in zip(a, b))


# ---- the mark: an H, read as terrain ---------------------------------------------

STEM, SPAN, TALL, BAR = 25, 74, 108, 21  # half sizes


def h_distance(x, y):
    def box(cx, cy, hw, hh, r=9):
        qx, qy = abs(x - cx) - hw + r, abs(y - cy) - hh + r
        return math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - r
    parts = (box(-SPAN, 0, STEM, TALL), box(SPAN, 0, STEM, TALL), box(0, 0, SPAN, BAR))
    d = parts[0]
    for p in parts[1:]:  # smooth union, so the joints flow
        m = max(16 - abs(d - p), 0) / 16
        d = min(d, p) - m * m * 4
    return d


def h_terrain(cx, cy, scale=1.0, drift=1.0):
    def f(x, y):
        u, v = (x - cx) / scale, (y - cy) / scale
        d = h_distance(u, v)
        far = max(0, min(1, (d - 2) / 90)) ** 1.15
        return d + drift * far * (64 * noise(u / 128 + 9, v / 104 + 4, 3) + 26 * noise(u / 55 + 2, v / 55, 8))
    return f


H_LEVELS = [-13, 0, 10, 23, 38, 54, 71, 89, 108, 128, 149, 171, 194, 218, 243, 269, 296, 324, 353, 383, 414]


def h_art(t, cx, cy, box, scale=1.0, width=1.25):
    lines = contours(h_terrain(cx, cy, scale), box, 5 * min(scale, 1.2), H_LEVELS)
    out = []
    for i, lv in enumerate(H_LEVELS):
        d = "".join(smooth(p) for p in lines[lv] if len(p) > 8)
        if not d:
            continue
        if lv < 0:
            out.append(f'<path d="{d}" stroke="{t["soft"]}" stroke-width="{width}" opacity=".45"/>')
        elif lv == 0:
            out.append(f'<path d="{d}" fill="url(#hf)" stroke="url(#hs)" stroke-width="{width * 2}"/>')
        else:
            k = (i - 2) / (len(H_LEVELS) - 3)
            out.append(f'<path d="{d}" stroke="{mix(t["violet"], t["far"], k * 2.1)}" '
                       f'stroke-width="{n(width) if i % 5 else n(width * 1.5)}" opacity="{.9 - .35 * k:.2f}"/>')
    out.sort(key=lambda s: "url(#hf)" not in s)
    return f'<g fill="none" stroke-linejoin="round">{"".join(out)}</g>'


def h_defs(t):
    return (f'<linearGradient id="hf" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{t["violet"]}" stop-opacity=".30"/>'
            f'<stop offset="1" stop-color="{t["sky"]}" stop-opacity=".10"/></linearGradient>'
            f'<linearGradient id="hs" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{t["soft"]}"/>'
            f'<stop offset="1" stop-color="{t["sky"]}"/></linearGradient>'
            f'<radialGradient id="gl"><stop stop-color="{t["violet"]}" stop-opacity="{t["glow"]}"/>'
            f'<stop offset="1" stop-color="{t["violet"]}" stop-opacity="0"/></radialGradient>'
            f'<pattern id="gr" width="40" height="40" patternUnits="userSpaceOnUse">'
            f'<path d="M40 0H0V40" fill="none" stroke="{t["line"]}" stroke-width="1" opacity=".55"/></pattern>')


def h_network(t, cx, cy, s, route, spurs):
    """The signal path through the H, plus the outlying nodes it talks to."""
    lx, rx, top, bot = cx - SPAN * s, cx + SPAN * s, cy - 74 * s, cy + 74 * s
    out = "".join(f'<path d="{d}" fill="none" stroke="{t["soft"]}" stroke-width="1.4" stroke-dasharray="2 6" '
                  f'stroke-linecap="round"/>' + node(x, y, 4 * s, t["soft"], t["bg"], False) for d, x, y in spurs)
    out += f'<path d="{route}" fill="none" stroke="{t["ink"]}" stroke-width="{n(1.8 * s)}" opacity=".5"/>'
    out += signal(route, t["sky"], t["head"], 2.6 * s, 8)
    for x, y, c in ((lx, bot, "soft"), (lx, cy, "soft"), (rx, cy, "sky"), (rx, top, "sky")):
        out += node(x, y, 6 * s, t[c], t["bg"])
    return out


def hero(theme):
    t, w, h, cx, cy = THEMES[theme], 1200, 380, 872, 190
    lx, rx = cx - SPAN, cx + SPAN
    route = (f"M440 330C600 330 {lx} 400 {lx} 312V{cy + 16}Q{lx} {cy} {lx + 16} {cy}"
             f"H{rx - 16}Q{rx} {cy} {rx} {cy - 16}V86C{rx} 12 {rx + 70} 58 {rx + 134} 62S1140 34 1200 40")
    spurs = [(f"M{cx} {cy}C{cx} 260 {cx + 56} 270 {cx + 44} 338", cx + 44, 338),
             (f"M{rx} 190C{rx + 70} 190 {rx + 70} 262 {rx + 140} 268", rx + 140, 268),
             (f"M{lx} 190C{lx - 60} 190 {lx - 70} 96 {lx - 130} 88", lx - 130, 88)]
    defs = (h_defs(t) + '<linearGradient id="fx"><stop offset=".39" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset=".58" stop-color="#fff"/><stop offset=".9" stop-color="#fff"/>'
            '<stop offset="1" stop-color="#fff" stop-opacity=".15"/></linearGradient>'
            '<linearGradient id="fy" x2="0" y2="1"><stop stop-color="#000"/><stop offset=".14" stop-color="#000" stop-opacity="0"/>'
            '<stop offset=".86" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000"/></linearGradient>'
            f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">'
            f'<path fill="url(#fx)" d="M0 0H{w}V{h}H0z"/><path fill="url(#fy)" d="M0 0H{w}V{h}H0z"/></mask>')
    art = (f'<g mask="url(#m)"><path fill="url(#gr)" d="M400 0H{w}V{h}H400z"/>'
           f'<ellipse cx="{cx}" cy="{cy}" rx="330" ry="230" fill="url(#gl)"/>'
           + h_art(t, cx, cy, (440, -10, 1210, 390)) + h_network(t, cx, cy, 1, route, spurs) + '</g>')
    copy = (text("Harihara", 0, 166, 96, t["ink"], "display") + text("Srinivas T", 0, 264, 96, t["ink"], "display")
            + text("Full Stack Engineer · AI Systems · Founder", 3, 318, 24, t["dim"]))
    return svg(w, h, "Harihara Srinivas T. Full Stack Engineer, AI Systems, Founder.", f"{MOTION}<defs>{defs}</defs>{art}{copy}")


def hero_mobile(theme):
    t, w, h, cx, cy, s = THEMES[theme], 640, 648, 320, 196, 1.12
    lx, rx = cx - SPAN * s, cx + SPAN * s
    route = (f"M0 330C120 330 {n(lx)} 420 {n(lx)} 330V212Q{n(lx)} {cy} {n(lx + 16)} {cy}"
             f"H{n(rx - 16)}Q{n(rx)} {cy} {n(rx)} 180V84C{n(rx)} 6 {n(rx + 60)} 44 {n(rx + 110)} 50S600 34 640 40")
    defs = (h_defs(t) + '<radialGradient id="rm" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" '
            f'gradientTransform="translate({cx} {cy}) scale(350 218)"><stop offset=".55" stop-color="#fff"/>'
            '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">'
            f'<path fill="url(#rm)" d="M0 0H{w}V{h}H0z"/></mask>')
    art = (f'<g mask="url(#m)"><path fill="url(#gr)" d="M0 0H{w}V420H0z"/>'
           f'<ellipse cx="{cx}" cy="{cy}" rx="300" ry="220" fill="url(#gl)"/>'
           + h_art(t, cx, cy, (-10, -20, 650, 430), s, 1.7) + h_network(t, cx, cy, s, route, []) + '</g>')
    copy = (text("Harihara", 0, 474, 88, t["ink"], "display") + text("Srinivas T", 0, 560, 88, t["ink"], "display")
            + text("Full Stack Engineer · AI Systems · Founder", 2, 616, 29, t["dim"]))
    return svg(w, h, "Harihara Srinivas T. Full Stack Engineer, AI Systems, Founder.", f"{MOTION}<defs>{defs}</defs>{art}{copy}")


# ---- project covers -----------------------------------------------------------------

CW, CH = 1200, 480
INK, DIM, EDGE = "#F0F6FC", "#9DA7B3", "#30363D"


def cover(name, lines, accent, alt, defs, art, base="#0B0F16"):
    y = CH - 52 - 40 * (len(lines) - 1)
    copy = text(name, 52, y - 58, 100, INK, "display")
    copy += "".join(text(line, 56, y + 40 * i, 30, DIM) for i, line in enumerate(lines))
    frame = (f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{base}"/>'
             f'<stop offset="1" stop-color="{mix(base, accent, .13)}"/></linearGradient>'
             f'<radialGradient id="gw"><stop stop-color="{accent}" stop-opacity=".22"/>'
             f'<stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>'
             '<linearGradient id="fd"><stop offset=".3" stop-color="#fff" stop-opacity="0"/>'
             '<stop offset=".5" stop-color="#fff"/></linearGradient>'
             f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{CW}" height="{CH}">'
             f'<path fill="url(#fd)" d="M0 0H{CW}V{CH}H0z"/></mask>'
             f'<clipPath id="c"><rect width="{CW}" height="{CH}" rx="22"/></clipPath>')
    return svg(CW, CH, alt, f'{MOTION}<defs>{frame}{defs}</defs><g clip-path="url(#c)">'
               f'<path fill="url(#bg)" d="M0 0H{CW}V{CH}H0z"/>{art}{copy}</g>'
               f'<rect x=".75" y=".75" width="{CW - 1.5}" height="{CH - 1.5}" rx="21.5" fill="none" stroke="{EDGE}" stroke-width="1.5"/>')


def label(s, x, y, fill=DIM, anchor="start", size=19, halo=""):
    edge = f' stroke="{halo}" stroke-width="7" stroke-linejoin="round" paint-order="stroke"' if halo else ""
    return text(s, x, y, size, fill, "mono", anchor, extra=edge)


def levee():
    blue, violet, bg = "#60A5FA", "#A78BFA", "#0B0F16"
    sx, sy = 936, 258  # storm centre

    def pressure(x, y):
        dx, dy = x - sx, (y - sy) * 1.12
        r, a = math.hypot(dx, dy), math.atan2(dy, dx)
        return (r * (1 + .07 * math.cos(2 * a + r / 120) + .03 * math.cos(3 * a - r / 90))
                + min(r / 240, 1) * 44 * noise(x / 135, y / 135, 21))

    levels = [34, 50, 68, 88, 110, 134, 160, 188, 218, 250, 284, 320, 358, 400]
    iso = contours(pressure, (470, -10, 1210, 490), 6, levels)
    art = f'<ellipse cx="{sx}" cy="{sy}" rx="330" ry="270" fill="url(#gw)"/><g mask="url(#m)" fill="none">'
    for i, lv in enumerate(levels):
        d = "".join(smooth(p) for p in iso[lv])
        art += (f'<path d="{d}" stroke="{mix(violet, "#33415C", i / 9)}" stroke-width="{1.9 if i % 4 == 0 else 1.2}" '
                f'opacity="{.8 - .035 * i:.2f}"/>')
    for arm in range(4):  # rain bands
        for strand in range(6):
            pts = []
            reach = 3.55 - .75 * _r(arm * 6 + strand, 7)
            for k in range(70):
                a = k / 69 * reach
                r = (24 + strand * 4.2) * math.exp(.50 * a)
                th = a + arm * math.pi / 2 + .5 - strand * .05  # counter-clockwise inflow, Northern Hemisphere
                pts.append((sx + r * math.cos(th), sy + r * math.sin(th) / 1.12))
            art += (f'<path d="{smooth(pts, 5)}" stroke="url(#arm)" stroke-width="{n(3.4 - strand * .45)}" '
                    f'stroke-linecap="round" opacity="{.85 - .12 * strand:.2f}"/>')
    art += "</g>"
    # coastline, forecast cone and track
    coast = [(x + 15 * noise(y / 46, 3, 5) + 7 * noise(y / 17, 7, 6), y)
             for y in range(-10, 495, 6) for x in (606 + 34 * math.sin(y / 150),)]
    shore = smooth(coast, 5)
    art += f'<g fill="none" stroke="{blue}">'
    for i in range(5):
        art += f'<path d="{shore}" transform="translate({-i * 11} 0)" stroke-width="{1.8 if i == 0 else 1.1}" opacity="{.75 - .15 * i:.2f}"/>'
    art += "</g>"
    track = f"M1160 432C1090 392 1010 330 {sx} {sy}S742 150 640 132"
    art += (f'<path d="M{sx} {sy - 5}C850 176 750 96 634 62L650 204C740 214 850 230 {sx} {sy + 5}z" fill="url(#cone)"/>'
            f'<path d="{track}" fill="none" stroke="{INK}" stroke-width="2.4" stroke-dasharray="1 9" stroke-linecap="round"/>')
    art += node(842, 194, 5, INK, bg, False) + node(744, 154, 5, INK, bg, False)
    art += label("48h", 846, 172, INK, "middle", 20, "#1B1B3A") + label("24h", 744, 134, INK, "middle", 20, "#1B1B3A")
    art += (f'<circle cx="{sx}" cy="{sy}" r="15" fill="{bg}" stroke="{INK}" stroke-width="3"/>'
            )
    art += f'<rect x="{sx + 22}" y="{sy - 40}" width="62" height="36" rx="8" fill="#191A38"/>' + label("72h", sx + 30, sy - 13, INK, size=26)
    # payments leave while the storm is still at sea
    hub, out = (548, 262), [(560, 58), (478, 118), (462, 206), (522, 400)]
    rail = f"M{sx} {sy}C860 400 700 372 {hub[0]} {hub[1]}"
    art += f'<path d="{rail}" fill="none" stroke="{blue}" stroke-width="2.2" opacity=".8"/>'
    for i, (x, y) in enumerate(out):
        d = f"M{hub[0]} {hub[1]}C{hub[0] - 6} {(hub[1] + y) / 2} {x + 16} {(hub[1] + y) / 2} {x} {y}"
        art += f'<path d="{d}" fill="none" stroke="{blue}" stroke-width="1.8" opacity=".75"/>' + signal(d, blue, "#fff", 2.4, 7, 3 + i * .25, 24)
        art += node(x, y, 7, blue, bg)
    art += signal(rail, blue, "#fff", 3, 7) + node(*hub, 11, violet, bg)
    defs = (f'<linearGradient id="arm" gradientUnits="userSpaceOnUse" x1="{sx - 160}" y1="{sy - 150}" x2="{sx + 160}" y2="{sy + 150}">'
            f'<stop stop-color="{violet}"/><stop offset=".5" stop-color="#EDE9FE"/><stop offset="1" stop-color="{blue}"/></linearGradient>'
            f'<linearGradient id="cone" x1="1" x2="0"><stop stop-color="{violet}" stop-opacity=".42"/>'
            f'<stop offset="1" stop-color="{violet}" stop-opacity=".14"/></linearGradient>')
    return cover("LEVee", ["Disaster aid that lands", "before the storm does"], "#6366F1",
                 "LEVee cover: a hurricane's forecast track, with payments reaching responders on the coast 72 hours ahead",
                 defs, art)


def dropwise():
    """40 streams, 5 requests each: 9 return from cache, 14 go small, 17 go large (45 / 72 / 83 of 200)."""
    cyan, teal, bg = "#22D3EE", "#2DD4BF", "#0B0F16"
    small, large = (1062, 122, 56), (1048, 336, 90)
    art = f'<ellipse cx="900" cy="250" rx="420" ry="280" fill="url(#gw)"/>'
    for cx, cy, r, count in ((*small, 4), (*large, 6)):
        for i in range(count):
            field = lambda x, y, cx=cx, cy=cy: math.hypot(x - cx, y - cy) + 9 * noise(x / 60, y / 60, 11)
            lv = r + 18 + i * (14 + i * 3)
            for p in contours(field, (cx - 240, cy - 240, 1210, 490), 6, [lv])[lv]:
                art += f'<path d="{smooth(p)}" fill="none" stroke="{teal}" stroke-width="1.2" opacity="{.42 - .06 * i:.2f}"/>'
    art += '<g fill="none" stroke-linecap="round" mask="url(#ds)">'
    lit = []
    for i in range(40):
        y0, gate = 122 + i * 7.6, 236 + (i - 19.5) * 2.7
        wob = 9 * math.sin(i / 5)
        head = f"M492 {n(y0 + wob)}C560 {n(y0 - 8 + wob)} 610 {n(y0 + 8)} 672 {n((y0 + gate) / 2)}S736 {n(gate)} 790 {n(gate)}"
        if i < 9:  # answered from cache: turns back, never reaches a model
            r = 24 + (8 - i) * 4.6
            top = gate - 2 * r - 44
            d = f"{head}C{n(790 + r * 1.35)} {n(gate)} {n(790 + r * 1.35)} {n(top)} 786 {n(top)}S706 {n(top - 4)} 664 {n(top - 2)}"
            col, w, o = "#A5F3FC", 1.7, .9
        elif i < 23:
            k = (i - 9) / 13 - .5
            ex, ey = small[0] - math.sqrt(max(small[2] ** 2 - (k * 92) ** 2, 0)), small[1] + k * 92
            d = f"{head}C880 {n(gate)} 890 {n(ey)} {n(ex)} {n(ey)}"
            col, w, o = teal, 1.7, .85
        else:
            k = (i - 23) / 16 - .5
            ex, ey = large[0] - math.sqrt(max(large[2] ** 2 - (k * 152) ** 2, 0)), large[1] + k * 152
            d = f"{head}C870 {n(gate)} 860 {n(ey)} {n(ex)} {n(ey)}"
            col, w, o = cyan, 1.7, .8
        art += f'<path d="{d}" stroke="{col}" stroke-width="{w}" opacity="{o}"/>'
        if i in (4, 15, 31):
            lit.append(d)
    art += "".join(signal(d, "#CFFAFE", "#fff", 2.6, 6, k * 1.3) for k, d in enumerate(lit)) + "</g>"
    art += f'<path d="M790 172V300" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
    for (cx, cy, r), col, a, b in ((small, teal, "72", "small model"), (large, cyan, "83", "large model")):
        art += (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{mix(bg, col, .13)}" stroke="{col}" stroke-width="2.4"/>'
                + text(a, cx, cy + r * .20, r * .74, INK, "display", "middle"))
        art += label(b, cx, cy + r + 28, DIM, "middle", 18)
    defs = ('<linearGradient id="df" gradientUnits="userSpaceOnUse" x1="492" y1="0" x2="640" y2="0"><stop stop-color="#fff" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#fff"/></linearGradient>'
            f'<mask id="ds" maskUnits="userSpaceOnUse" x="0" y="0" width="{CW}" height="{CH}"><path fill="url(#df)" d="M492 108H{CW}V{CH}H492z"/>'
            f'<path fill="url(#dt)" d="M640 0H{CW}V109H640z"/></mask>'
            '<linearGradient id="dt" gradientUnits="userSpaceOnUse" x1="664" y1="0" x2="760" y2="0"><stop stop-color="#fff" stop-opacity=".15"/>'
            '<stop offset="1" stop-color="#fff"/></linearGradient>')
    art += text("45", 648, 64, 42, INK, "display", "end") + label("from cache", 648, 90, DIM, "end", 18)
    art += label("200 requests", 506, 458, DIM, size=18)
    return cover("Dropwise", ["AI requests, measured", "in water"], "#0891B2",
                 "Dropwise cover: of 200 requests, 45 are answered from cache, 72 go to a small model and 83 to a large one", defs, art)


def dusk():
    lav, indigo, bg = "#C4B5FD", "#6366F1", "#0A0C15"
    cx, cy, R = 872, 236, 186
    art = f'<circle cx="{cx}" cy="{cy}" r="330" fill="url(#gw)"/>'
    for k in range(46):  # a few stars, clear of the lettering
        x, y = 600 + (_r(k, 1) * 590), 16 + _r(k, 2) * 440
        if math.hypot(x - cx, y - cy) > R + 34 and not (abs(y - cy) < 90 and (x < 700 or x > 1080)):
            art += f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(.8 + 1.1 * _r(k, 3))}" fill="{lav}" opacity="{.25 + .5 * _r(k, 4):.2f}"/>'
    art += f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#moon)"/><g clip-path="url(#disc)"><g fill="none" stroke="url(#lit)">'
    craters = [(-70, -78, 44), (38, -112, 30), (88, -30, 52), (-22, 66, 58), (70, 98, 36), (-118, 22, 34), (128, 58, 24), (6, -36, 22)]
    for row in range(-22, 23):
        y0 = row * 8.4
        if abs(y0) >= R or row == 0:
            continue
        half, pts = math.sqrt(R * R - y0 * y0), []
        for k in range(int(half * 2 / 4) + 1):
            x = -half + k * 4
            dz = 3.2 * noise(x / 26, y0 / 26, 31) + 1.4 * noise(x / 9, y0 / 9, 32)
            for ax, ay, ar in craters:  # raised rim, sunken floor
                q = math.hypot(x - ax, y0 - ay) / ar
                dz += -9 * math.exp(-((q - 1) / .22) ** 2) + (6 * (1 - q * q) if q < 1 else 0)
            pts.append((cx + x, cy + y0 + dz * min(1, (half - abs(x)) / 24)))
        art += f'<path d="{smooth(pts, 5)}" stroke-width="{1.9 if row % 2 else 1.3}"/>'
    art += f'</g><path fill="{bg}" d="M{cx - R} {cy - 24}H{cx + R}V{cy + 24}H{cx - R}z" opacity=".62"/></g>'
    art += (f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="url(#lit)" stroke-width="2"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{R + 26}" fill="none" stroke="{indigo}" stroke-width="1.2" stroke-dasharray="2 10" opacity=".8"/>')
    # raw signal goes in, one proof comes out
    wave = []
    for k in range(0, 247):
        x = 500 + k * 2.6
        amp = 30 * min(1, (x - 500) / 60) * max(0, min(1, (930 - x) / 210)) ** 1.3
        wave.append((x, cy + amp * (math.sin(x / 5.2) * (.55 + .45 * noise(x / 21, 2, 9)) + .5 * noise(x / 6, 5, 12))))
    d = smooth(wave, 2.4)
    art += f'<path d="{d}" fill="none" stroke="url(#wv)" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/>'
    art += signal(f"M940 {cy}H1128", lav, "#fff", 3.2, 5, 0, 22) + node(1140, cy, 11, lav, bg)
    art += f'<path d="M1135 {cy}l4 4 7-8" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
    art += label("raw signal", 520, cy - 48, DIM, size=18) + label("proof", 1140, cy + 50, INK, "middle", 18)
    defs = (f'<radialGradient id="moon" cx=".72" cy=".3" r=".9"><stop stop-color="#312E81"/><stop offset=".55" stop-color="#171638"/>'
            f'<stop offset="1" stop-color="{bg}"/></radialGradient>'
            f'<radialGradient id="lit" gradientUnits="userSpaceOnUse" cx="{cx + 92}" cy="{cy - 84}" r="330"><stop stop-color="#F5F3FF"/>'
            f'<stop offset=".34" stop-color="{lav}"/><stop offset=".68" stop-color="{indigo}"/><stop offset="1" stop-color="#1E1B4B"/></radialGradient>'
            f'<linearGradient id="wv" gradientUnits="userSpaceOnUse" x1="500" y1="0" x2="1140" y2="0"><stop stop-color="{indigo}" stop-opacity="0"/>'
            f'<stop offset=".12" stop-color="{lav}"/><stop offset=".6" stop-color="#fff"/><stop offset="1" stop-color="{lav}"/></linearGradient>'
            f'<clipPath id="disc"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath>')
    return cover("Dusk", ["Fit for duty, proven", "without the health data"], indigo,
                 "Dusk cover: a biometric waveform enters a moon and leaves as a single proof", defs, art, bg)


def _r(k, s):
    return (math.sin(k * 127.1 + s * 311.7) * 43758.5453) % 1


def vantage():
    em, mint, bg = "#34D399", "#A7F3D0", "#0A1012"
    cx, cy, R = 836, 240, 178
    P = lambda a, r: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))

    def arc(a, b, r, r2):
        (x1, y1), (x2, y2), (x3, y3), (x4, y4) = P(a, r2), P(b, r2), P(b, r), P(a, r)
        big = int(abs(b - a) > 180)
        return (f"M{n(x1)} {n(y1)}A{r2} {r2} 0 {big} 1 {n(x2)} {n(y2)}L{n(x3)} {n(y3)}A{r} {r} 0 {big} 0 {n(x4)} {n(y4)}z")

    def ribbon(a1, a2, b1, b2, r):
        (x1, y1), (x2, y2), (x3, y3), (x4, y4) = P(a1, r), P(a2, r), P(b1, r), P(b2, r)
        return (f"M{n(x1)} {n(y1)}A{r} {r} 0 0 1 {n(x2)} {n(y2)}Q{cx} {cy} {n(x3)} {n(y3)}"
                f"A{r} {r} 0 0 1 {n(x4)} {n(y4)}Q{cx} {cy} {n(x1)} {n(y1)}z")

    art = f'<circle cx="{cx}" cy="{cy}" r="340" fill="url(#gw)"/>'
    for i in range(120):  # outer scale
        (x1, y1), (x2, y2) = P(i * 3, R + 30), P(i * 3, R + (44 if i % 10 == 0 else 37))
        art += f'<path d="M{n(x1)} {n(y1)}L{n(x2)} {n(y2)}" stroke="{em}" stroke-width="1.3" opacity="{.7 if i % 10 == 0 else .3}"/>'
    sources = [(108, 158, "#6EE7B7"), (162, 206, em), (210, 252, "#10B981")]
    weights = [9, 13, 8, 11, 24, 10, 12, 7, 9, 12, 8]  # holdings; the fifth is held three ways
    slots, a = [], 278
    for w in weights:
        slots.append((a, a + w))
        a += w + 2.6
    hot, ribbons, heat = 4, "", ""
    for si, (s0, s1, col) in enumerate(sources):
        picks = [i for i in range(len(weights)) if i == hot or (i * 2 + si) % 3 != 0]
        total, pos = sum(weights[i] for i in picks), s0
        for i in reversed(picks):
            share = (s1 - s0) * weights[i] / total
            b0, b1 = slots[i]
            third = (b1 - b0) / 3
            t0 = b1 - (si + 1) * third
            d = ribbon(pos, pos + share, t0, t0 + third, R - 4)
            pos += share
            if i == hot:
                heat += f'<path d="{d}" fill="url(#hot)" stroke="{mint}" stroke-width="1.2"/>'
            else:
                ribbons += f'<path d="{d}" fill="{col}" opacity="{.10 + .05 * ((i + si) % 3):.2f}"/>'
    art += ribbons + heat
    for s0, s1, col in sources:
        art += f'<path d="{arc(s0, s1, R, R + 16)}" fill="{col}"/>'
    for i, (b0, b1) in enumerate(slots):
        art += f'<path d="{arc(b0, b1, R, R + (26 if i == hot else 14))}" fill="{INK if i == hot else mix(bg, em, .30 + .22 * (i % 3) / 2)}"/>'
    for si, (s0, s1, col) in enumerate(sources):
        x, y = P((s0 + s1) / 2, R - 4)
        ex, ey = P(sum(slots[hot]) / 2, R - 4)
        art += signal(f"M{n(x)} {n(y)}Q{cx} {cy} {n(ex)} {n(ey)}", mint, "#fff", 2.2, 5, si * .5, 20)
    hx, hy = P(sum(slots[hot]) / 2, R + 34)
    art += f'<path d="M{n(hx)} {n(hy)}H1072" stroke="{INK}" stroke-width="1.5"/>'
    art += label("1 stock", 1082, hy - 4, INK, size=19) + label("3 ways", 1082, hy + 20, DIM, size=19)
    defs = (f'<linearGradient id="hot" x1="0" x2="1"><stop stop-color="{em}" stop-opacity=".75"/>'
            f'<stop offset="1" stop-color="{mint}" stop-opacity=".95"/></linearGradient>')
    return cover("Vantage", ["See what your funds", "really own"], "#059669",
                 "Vantage cover: three investments looked through to their holdings, all reaching the same stock", defs, art, bg)


def yonder():
    gold, pale, bg = "#FBBF24", "#FEF3C7", "#0B0B10"
    cx, cy, tilt = 850, 236, math.radians(-16)

    def at(r, a):  # the disc, seen from above its edge
        x, y = r * math.cos(a), r * math.sin(a) * .42
        return cx + x * math.cos(tilt) - y * math.sin(tilt), cy + x * math.sin(tilt) + y * math.cos(tilt)

    art = f'<ellipse cx="{cx}" cy="{cy}" rx="380" ry="230" fill="url(#gw)"/><g mask="url(#m)" fill="none" stroke-linecap="round">'
    for r in range(60, 361, 50):
        ring = smooth([at(r, k / 60 * math.tau) for k in range(61)], 5)
        art += f'<path d="{ring}" stroke="{gold}" stroke-width="1" opacity=".16"/>'
    # every star comes from its index alone, as in the game: computed, never stored
    tiers = {}
    for k in range(2600):
        arm, u = k % 4, _r(k, 1) ** .72
        r = 14 + 350 * u
        spread = (.62 - .34 * u) * (_r(k, 2) + _r(k, 3) - 1)
        x, y = at(r, arm * math.pi / 2 + 1.05 * math.log(r / 14) + spread * 1.5)
        y += 13 * math.exp(-r / 70) * (_r(k, 4) * 2 - 1)
        tiers.setdefault((int(u * 3.99), int(_r(k, 5) ** 3 * 2.99)), []).append((x, y))
    for (band, big), stars in sorted(tiers.items()):
        d = "".join(f"M{n(x)} {n(y)}h0" for x, y in stars)
        art += f'<path d="{d}" stroke="{mix("#FFFBEB", "#B4690E", band / 4)}" stroke-width="{1.5 + big * 1.1:.1f}" opacity="{.95 - band * .14:.2f}"/>'
    art += f'</g><circle cx="{cx}" cy="{cy}" r="58" fill="url(#core)"/>'
    # one flight, one flag
    sx, sy = at(262, math.radians(-52))
    flight = f"M560 418C760 476 1010 420 1064 300S{n(sx + 44)} {n(sy + 70)} {n(sx)} {n(sy)}"
    art += f'<path d="{flight}" fill="none" stroke="{INK}" stroke-width="2" opacity=".7"/>'
    art += signal(flight, gold, "#fff", 2.8, 7) + node(560, 418, 6, INK, bg, False) + node(sx, sy, 9, gold, bg)
    art += (f'<path d="M{n(sx)} {n(sy - 9)}v-58" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>'
            f'<path d="M{n(sx + 1)} {n(sy - 66)}l34 11-34 12z" fill="{gold}"/>')
    art += label("your flag", sx + 24, sy + 7, INK, size=19, halo=bg)
    defs = (f'<radialGradient id="core"><stop stop-color="#FFFBEB"/><stop offset=".25" stop-color="{pale}" stop-opacity=".75"/>'
            f'<stop offset="1" stop-color="{gold}" stop-opacity="0"/></radialGradient>')
    return cover("Yonder", ["640 billion stars,", "computed, never stored"], "#D97706",
                 "Yonder cover: a spiral galaxy with a flight path to one star, marked with a flag", defs, art, bg)


def kavrix():
    red, amber, bg = "#FB7185", "#FDBA74", "#100B10"
    hx, hy = 806, 300  # where the crowd is tightest

    def density(x, y):
        d = math.exp(-(((x - hx) / 150) ** 2 + ((y - hy) / 92) ** 2))
        d += .42 * math.exp(-(((x - 1030) / 120) ** 2 + ((y - 372) / 70) ** 2))
        return d + .07 * noise(x / 60, y / 60, 41)

    art = f'<ellipse cx="{hx}" cy="{hy}" rx="320" ry="240" fill="url(#gw)"/><g mask="url(#m)">'
    levels = [.14, .26, .4, .55, .7, .85]
    iso = contours(density, (500, 90, 1210, 490), 6, levels)
    for i, lv in enumerate(levels):
        d = "".join(smooth(p) for p in iso[lv])
        art += f'<path d="{d}" fill="{red}" fill-opacity=".055" stroke="{mix("#7C3A4A", red, i / 4)}" stroke-width="{1.2 + i * .12:.1f}"/>'
    people, tiers = [], {}
    for k in range(9000):  # one dot per person, never overlapping
        x, y = 505 + _r(k, 1) * 690, 100 + _r(k, 2) * 372
        if x > 985 and y < 190:  # room for the label
            continue
        v = density(x, y)
        if _r(k, 3) < v * 1.25 and all(abs(x - a) + abs(y - b) > 10.5 for a, b in people):
            people.append((x, y))
            tiers.setdefault(min(3, int(v * 4)), []).append((x, y))
    for band, pts in sorted(tiers.items()):
        d = "".join(f"M{n(x)} {n(y)}h0" for x, y in pts)
        art += f'<path d="{d}" fill="none" stroke="{mix(amber, "#FFF1F2", band / 3)}" stroke-width="{4.2 + band * .4:.1f}" stroke-linecap="round" opacity="{.5 + band * .16:.2f}"/>'
    art += "</g>"
    # the drone and what it sees
    dx, dy = 806, 74
    art += f'<path d="M{dx} {dy + 10}L{hx - 178} 250V396H{hx + 178}V250z" fill="url(#beam)"/>'
    corners = [(hx - 178, 212, 1, 1), (hx + 178, 212, -1, 1), (hx - 178, 396, 1, -1), (hx + 178, 396, -1, -1)]
    art += '<path d="' + "".join(f"M{x} {y + 26 * v}V{y}H{x + 26 * h}" for x, y, h, v in corners)
    art += f'" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
    art += f'<g fill="none" stroke="{INK}" stroke-linecap="round"><path d="M{dx - 44} {dy - 14}L{dx - 14} {dy}M{dx + 44} {dy - 14}L{dx + 14} {dy}" stroke-width="4"/>'
    for side in (-1, 1):
        x = dx + side * 46
        art += f'<path d="M{x} {dy - 14}v-9M{x - 27} {dy - 25}h54" stroke-width="2.6"/>'
    art += (f'</g><rect x="{dx - 19}" y="{dy - 10}" width="38" height="20" rx="8" fill="{INK}"/>'
            f'<circle cx="{dx}" cy="{dy + 13}" r="6" fill="{bg}" stroke="{red}" stroke-width="2.6"/>')
    art += f'<path d="M{hx + 178} 212L{hx + 202} 166" stroke="{INK}" stroke-width="1.5"/>' + label("crush risk", hx + 202, 112, DIM, size=19) + text("HIGH", hx + 201, 150, 38, red, "strong")
    art += signal(f"M{dx} {dy + 20}V{hy}", red, "#fff", 2.6, 5, 0, 20)
    defs = (f'<linearGradient id="beam" x2="0" y2="1"><stop stop-color="{red}" stop-opacity=".34"/>'
            f'<stop offset="1" stop-color="{red}" stop-opacity="0"/></linearGradient>')
    return cover("Kavrix", ["Early warning for", "crowd crushes"], "#E11D48",
                 "Kavrix cover: a drone over a crowd, with density contours tightening around a high crush risk", defs, art, bg)


def finotch():
    lime, bg = "#BEF264", "#0C0F0B"
    x0, x1, top, cx = 520, 1160, 58, 840
    art = f'<ellipse cx="{cx}" cy="200" rx="380" ry="260" fill="url(#gw)"/>'
    # a MacBook's display, cut off by the cover
    art += (f'<path d="M{x0} 500V{top + 26}a26 26 0 0 1 26-26H{x1 - 26}a26 26 0 0 1 26 26V500" fill="url(#wall)" stroke="#4B5563" stroke-width="2.5"/>')
    waves = ""
    for i in range(9):
        pts = [(x, 318 + i * 21 + 26 * noise(x / 150, i * .35, 51) + 10 * noise(x / 60, i * .5, 52)) for x in range(x0 - 10, x1 + 12, 8)]
        waves += f'<path d="{smooth(pts, 6)}" stroke-width="1.4" opacity="{.62 - i * .05:.2f}"/>'
    art += f'<g clip-path="url(#scr)" fill="none" stroke="{lime}">{waves}</g>'
    # the notch, open
    w, h, r = 214, 196, 34
    art += (f'<path d="M{cx - w - 16} {top + 1}q16 0 16 16V{top + h - r}a{r} {r} 0 0 0 {r} {r}H{cx + w - r}a{r} {r} 0 0 0 {r}-{r}V{top + 17}q0-16 16-16z" fill="#000" stroke="#2A3026" stroke-width="1.5"/>'
            f'<circle cx="{cx}" cy="{top + 19}" r="6" fill="#111827" stroke="#374151" stroke-width="2"/>')
    ax, ay = cx - w + 26, top + 48  # album art: rings, like a record
    art += f'<rect x="{ax}" y="{ay}" width="92" height="92" rx="18" fill="url(#art)"/><g fill="none" stroke="#0C0F0B" stroke-width="2" opacity=".55">'
    art += "".join(f'<circle cx="{ax + 46}" cy="{ay + 46}" r="{q}"/>' for q in (10, 18, 26, 34)) + "</g>"
    for i in range(24):  # level meter
        hgt = 10 + 44 * abs(math.sin(i * .62) * math.cos(i * .23 + .4)) + 8 * _r(i, 6)
        x = ax + 122 + i * 10.6
        art += f'<path d="M{n(x)} {n(ay + 34 - hgt / 2)}v{n(hgt)}" stroke="{lime if i < 14 else "#4D5A3C"}" stroke-width="5" stroke-linecap="round"/>'
    bar = f"M{ax + 122} {ay + 84}h244"
    art += (f'<path d="{bar}" stroke="#2F362A" stroke-width="6" stroke-linecap="round"/>'
            f'<path d="M{ax + 122} {ay + 84}h146" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
            f'<circle cx="{ax + 268}" cy="{ay + 84}" r="8" fill="{INK}"/>')
    # its tabs: music, calendar, timer, tasks, shelf
    for i in range(5):
        art += f'<circle cx="{cx + (i - 2) * 26}" cy="{top + h - 24}" r="{6 if i == 0 else 4}" fill="{lime if i == 0 else "#4B5563"}"/>'
    # the pointer that opened it
    art += (f'<path d="M{cx + 118} {top + h + 12}l0 44 11-10 8 18 8-4-8-17 15-1z" fill="{INK}" stroke="#000" stroke-width="2.5" stroke-linejoin="round"/>')
    defs = (f'<linearGradient id="wall" x2="0" y2="1"><stop stop-color="#1A2212"/><stop offset="1" stop-color="#0F1410"/></linearGradient>'
            f'<linearGradient id="art" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#ECFCCB"/><stop offset="1" stop-color="#65A30D"/></linearGradient>'
            f'<clipPath id="scr"><path d="M{x0} 500V{top}H{x1}V500z"/></clipPath>')
    return cover("Finotch", ["Your MacBook's notch,", "put to work"], "#65A30D",
                 "Finotch cover: a MacBook screen with the notch opened into a music player", defs, art, bg)


# ---- footer ---------------------------------------------------------------------------

def footer(theme):
    """The hero's terrain, seen from further away and settling flat."""
    t, w, h = THEMES[theme], 1200, 132
    s, cx, cy = .26, 600, 64

    def land(x, y):
        calm = max(0, 1 - abs(x - cx) / 620)
        return h_distance((x - cx) / s, (y - cy) / s) * s + 13 * min(1, abs(x - cx) / 90) * (noise(x / 95, y / 60, 14) * (.35 + calm))

    levels = [0, 6, 13, 21, 30, 40, 51, 64, 80, 100, 124, 152, 184, 220, 260, 304, 352, 404, 460, 520, 584]
    lines, art = contours(land, (0, -6, 1200, 138), 3, levels), ""
    for i, lv in enumerate(levels):
        d = "".join(smooth(p, 4) for p in lines[lv])
        if i == 0:
            art += f'<path d="{d}" fill="url(#hf)" stroke="url(#hs)" stroke-width="1.8"/>'
        else:
            art += f'<path d="{d}" stroke="{mix(t["violet"], t["far"], i / 9)}" stroke-width="1.1" opacity="{.85 - .025 * i:.2f}"/>'
    defs = (h_defs(t) + '<linearGradient id="fx"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".3" stop-color="#fff"/>'
            '<stop offset=".7" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            '<linearGradient id="fy" x2="0" y2="1"><stop stop-color="#000"/><stop offset=".25" stop-color="#000" stop-opacity="0"/>'
            '<stop offset=".75" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000"/></linearGradient>'
            f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">'
            f'<path fill="url(#fx)" d="M0 0H{w}V{h}H0z"/><path fill="url(#fy)" d="M0 0H{w}V{h}H0z"/></mask>')
    return svg(w, h, "Contour lines settling around the letter H",
               f'{MOTION}<defs>{defs}</defs><g mask="url(#m)"><g fill="none">{art}</g>'
               + signal(f"M0 {cy}H1200", t["sky"], t["head"], 1.6, 9) + "</g>")


# ---- technology stack -------------------------------------------------------------------

ICONS = json.loads((Path(__file__).parent / "icons.json").read_text())  # Simple Icons, CC0
STACK = {
    "languages": ("Languages", [("python", "Python"), ("typescript", "TypeScript"), ("swift", "Swift"),
                                ("javascript", "JavaScript"), ("dart", "Dart"), ("rust", "Rust")]),
    "frontend": ("Frontend & Mobile", [("nextdotjs", "Next.js"), ("react", "React"), ("tailwindcss", "Tailwind"),
                                       ("flutter", "Flutter"), ("figma", "Figma")]),
    "backend": ("Backend & Databases", [("fastapi", "FastAPI"), ("flask", "Flask"), ("nodedotjs", "Node.js"),
                                        ("postgresql", "Postgres"), ("supabase", "Supabase")]),
    "ai": ("AI & Machine Learning", [("claude", "Claude"), ("googlegemini", "Gemini"), ("huggingface", "Hugging Face"),
                                     ("mediapipe", "MediaPipe"), ("streamlit", "Streamlit")]),
    "cloud": ("Cloud & Infrastructure", [("amazonwebservices", "AWS"), ("vercel", "Vercel"), ("docker", "Docker"),
                                         ("firebase", "Firebase"), ("githubactions", "Actions")]),
    "chain": ("Blockchain & Payments", [("stellar", "Stellar"), (None, "Midnight"), ("ethereum", "Ethereum"),
                                        ("ipfs", "IPFS"), ("paypal", "PayPal")]),
}


def stack(theme, title, items):
    t, w, h = THEMES[theme], 416, 136
    fill = "#0F141B" if theme == "dark" else "#F9FAFB"
    body = (f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" fill="{fill}" stroke="{t["line"]}"/>'
            + text(title, 20, 32, 14, t["ink"], "strong"))
    slot = (w - 24) / len(items)
    for i, (icon, name) in enumerate(items):
        x = 12 + slot * (i + .5)
        if icon:
            body += f'<path transform="translate({n(x - 13)} 56) scale(1.083)" fill="{t["ink"]}" d="{ICONS[icon]}"/>'
        else:  # Midnight has no public-domain icon, so its name is set as a monogram
            body += (f'<rect x="{n(x - 12)}" y="57" width="24" height="24" rx="6" fill="none" stroke="{t["ink"]}" stroke-width="1.8"/>'
                     + text("M", x, 74.5, 15, t["ink"], "strong", "middle"))
        body += text(name, x, 108, 12, t["dim"], "text", "middle")
    names = ", ".join(name for _, name in items)
    return svg(w, h, f"{title.replace('&', 'and')}: {names}", body)


def main():
    files = {}
    for theme in THEMES:
        files[f"hero-{theme}.svg"] = hero(theme)
        files[f"hero-mobile-{theme}.svg"] = hero_mobile(theme)
        files[f"footer-{theme}.svg"] = footer(theme)
        for key, (title, items) in STACK.items():
            files[f"stack/{key}-{theme}.svg"] = stack(theme, title, items)
    for draw in (vantage, yonder, levee, kavrix, finotch, dropwise, dusk):
        files[f"projects/{draw.__name__}.svg"] = draw()
    for name, body in files.items():
        (OUT / name).write_text(body)
        print(f"{len(body) / 1024:6.1f} KB  {name}")


if __name__ == "__main__":
    main()

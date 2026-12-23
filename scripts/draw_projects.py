"""The featured covers. Each one acts out what the product does, on a loop."""
import math
import re

from svgkit import MOTION, Story, contours, mix, motion, n, node, noise, signal, smooth, svg, text

W, H, LEFT = 760, 480, 440  # covers are drawn in the right part of a 1200-wide scene
INK, DIM, EDGE = "#F0F6FC", "#9DA7B3", "#30363D"


def rnd(k, s):
    return (math.sin(k * 127.1 + s * 311.7) * 43758.5453) % 1


def tag(s, x, y, fill=DIM, anchor="start", size=23, halo="", extra=""):
    edge = f' stroke="{halo}" stroke-width="8" stroke-linejoin="round" paint-order="stroke"' if halo else ""
    return text(s, x, y, size, fill, "mono", anchor, extra=edge + extra)


def cover(alt, accent, base, defs, art, *stories):
    frame = (f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{base}"/>'
             f'<stop offset="1" stop-color="{mix(base, accent, .15)}"/></linearGradient>'
             f'<radialGradient id="gw"><stop stop-color="{accent}" stop-opacity=".24"/>'
             f'<stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>'
             f'<clipPath id="c"><rect width="{W}" height="{H}" rx="20"/></clipPath>')
    # 18 empty units below, so the heading under it on phones has room
    return svg(W, H + 18, alt, f'{motion(*stories)}<defs>{frame}{defs}</defs><g clip-path="url(#c)">'
               f'<path fill="url(#bg)" d="M0 0H{W}V{H}H0z"/><g transform="translate({-LEFT} 0)">{art}</g></g>'
               f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="19" fill="none" stroke="{EDGE}" stroke-width="2"/>')


# ---- Vantage: three funds, one stock ----------------------------------------------

def vantage():
    em, mint, bg = "#34D399", "#A7F3D0", "#0A1012"
    s = Story(15, 84)
    cx, cy, R = 832, 240, 178
    P = lambda a, r: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))

    def arc(a, b, r, r2):
        (x1, y1), (x2, y2), (x3, y3), (x4, y4) = P(a, r2), P(b, r2), P(b, r), P(a, r)
        return f"M{n(x1)} {n(y1)}A{r2} {r2} 0 0 1 {n(x2)} {n(y2)}L{n(x3)} {n(y3)}A{r} {r} 0 0 0 {n(x4)} {n(y4)}z"

    def ribbon(a1, a2, b1, b2, r):
        (x1, y1), (x2, y2), (x3, y3), (x4, y4) = P(a1, r), P(a2, r), P(b1, r), P(b2, r)
        return (f"M{n(x1)} {n(y1)}A{r} {r} 0 0 1 {n(x2)} {n(y2)}Q{cx} {cy} {n(x3)} {n(y3)}"
                f"A{r} {r} 0 0 1 {n(x4)} {n(y4)}Q{cx} {cy} {n(x1)} {n(y1)}z")

    art = f'<circle cx="{cx}" cy="{cy}" r="340" fill="url(#gw)"/>'
    for i in range(120):
        (x1, y1), (x2, y2) = P(i * 3, R + 30), P(i * 3, R + (44 if i % 10 == 0 else 37))
        art += f'<path d="M{n(x1)} {n(y1)}L{n(x2)} {n(y2)}" stroke="{em}" stroke-width="1.5" opacity="{.7 if i % 10 == 0 else .3}"/>'
    # a slow look around the whole portfolio
    turn = s.at({0: "transform:rotate(0)", 100: "transform:rotate(360deg)"}, dur=24, ease="linear")
    wedge = "".join(f'<path d="M0 0L{n(222 * math.cos(math.radians(-a)))} {n(222 * math.sin(math.radians(-a)))}'
                    f'A222 222 0 0 1 {n(222 * math.cos(math.radians(-a + 9)))} {n(222 * math.sin(math.radians(-a + 9)))}z" '
                    f'fill="{em}" opacity="{.10 - a * .0017:.3f}"/>' for a in range(9, 55, 9))
    art += f'<g transform="translate({cx} {cy})"><g{turn}>{wedge}<path d="M0 0H222" stroke="{mint}" stroke-width="1.5" opacity=".5"/></g></g>'
    sources = [(210, 252, "#10B981", "Fund A"), (162, 206, em, "Fund B"), (108, 158, "#6EE7B7", "Fund C")]
    weights = [9, 13, 8, 11, 24, 10, 12, 7, 9, 12, 8]  # holdings; the fifth is held three ways
    slots, a = [], 278
    for w in weights:
        slots.append((a, a + w))
        a += w + 2.6
    hot, dull, heat, runs = 4, "", "", ""
    b0, b1 = slots[hot]
    third = (b1 - b0) / 3
    for si, (s0, s1, col, name) in enumerate(sources):
        start = 8 + si * 17
        picks = [i for i in range(len(weights)) if i == hot or (i * 2 + si) % 3 != 0]
        total, pos = sum(weights[i] for i in picks), s0
        for i in reversed(picks):
            share = (s1 - s0) * weights[i] / total
            if i == hot:
                t0 = b0 + si * third
                d = ribbon(pos, pos + share, t0, t0 + third, R - 4)
                (x, y), (ex, ey) = P(pos + share / 2, R - 4), P(t0 + third / 2, R - 4)
                heat += f'<path d="{d}" fill="url(#hot)" stroke="{mint}" stroke-width="1.5"{s.show(start + 4, start + 10)}/>'
                runs += s.run(f"M{n(x)} {n(y)}Q{cx} {cy} {n(ex)} {n(ey)}", mint, start, start + 11, width=3.4, tail=26)
                heat += f'<path d="{arc(t0, t0 + third + .3, R, R + 28)}" fill="{INK}"{s.show(start + 9, start + 12, .14)}/>'
            else:
                o0, o1 = slots[i]
                d = ribbon(pos, pos + share, o1 - (si + 1) * (o1 - o0) / 3, o1 - si * (o1 - o0) / 3, R - 4)
                dull += f'<path d="{d}" fill="{col}" opacity="{.10 + .05 * ((i + si) % 3):.2f}"/>'
            pos += share
        x, y = P((s0 + s1) / 2, R + 56)
        lit = s.at({(0, 4): "opacity:.45", start: "opacity:.45", (start + 4, 100): "opacity:1"})
        art += f'<g{lit}><path d="{arc(s0, s1, R, R + 18)}" fill="{col}"/>' + tag(name, x, y + 8, INK, "end") + "</g>"
    art += dull + heat + runs
    for i, (o0, o1) in enumerate(slots):
        if i != hot:
            art += f'<path d="{arc(o0, o1, R, R + 14)}" fill="{mix(bg, em, .30 + .22 * (i % 3) / 2)}"/>'
    hx, hy = P((b0 + b1) / 2, R + 34)
    art += s.ring(*P((b0 + b1) / 2, R + 14), 22, mint, 55, 68, 3)
    art += f'<path d="M{n(hx)} {n(hy)}h20" stroke="{INK}" stroke-width="2"/>' + tag("1 stock", hx + 28, hy - 6, INK, size=24)
    lines = [("1 way", 8 + 9, 25), ("2 ways", 25 + 9, 42), ("3 ways", 42 + 9, 100)]
    for i, (words, a, b) in enumerate(lines):
        if b == 100:
            k = s.at({0: "opacity:1", (4, a): "opacity:0", (a + 2, 100): "opacity:1"})
        else:
            k = s.at({(0, a): "opacity:0", (a + 2, b + 9): "opacity:1", (b + 10, 100): "opacity:0"})
        art += f'<g opacity="{int(b == 100)}"{k}>' + tag(words, hx + 28, hy + 24, mint, size=24) + "</g>"
    defs = (f'<linearGradient id="hot" x1="0" x2="1"><stop stop-color="{em}" stop-opacity=".75"/>'
            f'<stop offset="1" stop-color="{mint}" stop-opacity=".95"/></linearGradient>')
    return cover("Vantage: money flows from three funds, one after another, into the same stock", "#059669", bg, defs, art, s)


# ---- Yonder: cross a galaxy, land, plant a flag --------------------------------------

def length(d):
    """Length of an absolute M/C/S path, near enough to pace something along it."""
    v = [float(x) for x in re.findall(r"-?\d+\.?\d*", d.replace("S", " S "))]
    p0, c1, c2, p1, c4, p2 = (tuple(v[i:i + 2]) for i in range(0, 12, 2))
    total = 0
    for a, b, c, e in ((p0, c1, c2, p1), (p1, (2 * p1[0] - c2[0], 2 * p1[1] - c2[1]), c4, p2)):
        pts = [tuple((1 - t) ** 3 * a[i] + 3 * (1 - t) ** 2 * t * b[i] + 3 * (1 - t) * t * t * c[i] + t ** 3 * e[i] for i in (0, 1))
               for t in (k / 60 for k in range(61))]
        total += sum(math.dist(q, w) for q, w in zip(pts, pts[1:]))
    return total


def yonder():
    gold, pale, bg = "#FBBF24", "#FEF3C7", "#0B0B10"
    s = Story(18, 86)
    cx, cy = 786, 196
    art = f'<ellipse cx="{cx}" cy="{cy}" rx="380" ry="230" fill="url(#gw)"/>'
    for k in range(60):  # far stars, still
        art += f'<circle cx="{n(LEFT + rnd(k, 8) * W)}" cy="{n(rnd(k, 9) * H)}" r="{n(.7 + rnd(k, 10))}" fill="{pale}" opacity="{.15 + .3 * rnd(k, 11):.2f}"/>'

    def spin(seconds):
        return s.at({0: "transform:rotate(0)", 100: "transform:rotate(-360deg)"}, dur=seconds, ease="linear")

    # every star comes from its index alone, as in the game: computed, never stored
    disc, heart = {}, {}
    for k in range(1700):
        arm, u = k % 4, rnd(k, 1) ** .72
        r = 14 + 335 * u
        spread = (.62 - .34 * u) * (rnd(k, 2) + rnd(k, 3) - 1)
        a = arm * math.pi / 2 - 1.05 * math.log(r / 14) + spread * 1.5
        layer = heart if r < 96 else disc
        layer.setdefault((int(u * 3.99), int(rnd(k, 5) ** 3 * 2.99)), []).append((r * math.cos(a), r * math.sin(a)))
    art += f'<g transform="translate({cx} {cy}) rotate(-16) scale(1 .44)" fill="none" stroke-linecap="round">'
    art += "".join(f'<circle r="{r}" stroke="{gold}" stroke-width="1.4" opacity=".14"/>' for r in range(110, 351, 60))
    for layer, seconds in ((disc, 150), (heart, 80)):
        art += f"<g{spin(seconds)}>"
        for (band, big), stars in sorted(layer.items()):
            d = "".join(f"M{n(x)} {n(y)}h0" for x, y in stars)
            art += f'<path d="{d}" stroke="{mix("#FFFBEB", "#B4690E", band / 4)}" stroke-width="{2.4 + big * 1.5:.1f}" opacity="{.95 - band * .13:.2f}"/>'
        art += "</g>"
    art += f'</g><circle cx="{cx}" cy="{cy}" r="62" fill="url(#core)"/>'
    for k, (x, y) in enumerate([(560, 96), (642, 262), (706, 116), (866, 92), (958, 176), (1044, 92), (1120, 178), (520, 214), (906, 296), (1164, 60)]):
        blink = s.at({(0, 100): "opacity:.25;transform:scale(.7)", 50: "opacity:1;transform:scale(1.15)"}, dur=3.4 + rnd(k, 12) * 3.4, delay=-rnd(k, 13) * 6)
        art += f'<g transform="translate({x} {y})"><path d="M0-9Q1-1 9 0Q1 1 0 9Q-1 1-9 0Q-1-1 0-9z" fill="{pale}"{blink}/></g>'
    # the world at the end of the trip
    px, top = 1040, 392
    art += (f'<circle cx="{px}" cy="{top + 300}" r="318" fill="{gold}" opacity=".08"/>'
            f'<circle cx="{px}" cy="{top + 300}" r="300" fill="url(#world)" stroke="{gold}" stroke-width="2.4"/>')
    for i, (x, y, r) in enumerate([(938, 446, 17), (1010, 456, 10), (1120, 438, 13), (1160, 470, 9)]):
        art += f'<ellipse cx="{x}" cy="{y}" rx="{r * 1.7:.0f}" ry="{r * .5:.0f}" fill="#000" opacity=".28"/>'
    # flight: a curve under the galaxy, then straight down
    fly = "M440 318C560 440 800 450 910 330S1000 150 1040 214"
    art += f'<path d="{fly}V{top - 26}" fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="1 9" stroke-linecap="round" opacity=".5"/>'
    share = length(fly) / (length(fly) + top - 26 - 214)
    trail = s.at({(0, 8): "stroke-dashoffset:22px;opacity:.9", 38: "stroke-dashoffset:-78px;opacity:.9", (46, 100): "stroke-dashoffset:-102px;opacity:0"})
    art += f'<path d="{fly}" pathLength="100" fill="none" stroke="{gold}" stroke-width="3" stroke-linecap="round" stroke-dasharray="22 300" opacity="0"{trail}/>'
    move = s.at({0: "offset-distance:100%;opacity:1", 3: "offset-distance:100%;opacity:0", 7: "offset-distance:0%;opacity:0",
                 8: "offset-distance:0%;opacity:1", (38, 42): f"offset-distance:{share * 100:.1f}%;opacity:1",
                 (58, 100): "offset-distance:100%;opacity:1"})
    lander = (f'<path d="M-15 14L-21 26M15 14L21 26M-26 26h10M16 26h10" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>'
              f'<path d="M-15 14L-11-6Q0-18 11-6L15 14z" fill="{INK}"/><circle cy="1" r="4.6" fill="{bg}" stroke="{gold}" stroke-width="2.4"/>')
    flame = s.at({(0, 41): "opacity:0", (43, 56): "opacity:1", (58, 100): "opacity:0"})
    art += (f'<g{move} style="offset-path:path(\'{fly}V{top - 26}\');offset-rotate:0deg;offset-distance:100%">'
            f'<path d="M-7 16L0 46L7 16z" fill="{gold}" opacity="0"{flame}/>{lander}</g>')
    # touchdown
    art += s.ring(px, top, 16, gold, 58, 74, 5, 2.4) + s.ring(px + 60, top - 3, 14, pale, 71, 84, 4, 2)
    up = s.at({0: "transform:none", 4: "transform:scaleY(0)", 64: "transform:scaleY(0)", (70, 100): "transform:none"})
    wave = s.at({0: "transform:none;opacity:1", 4: "transform:scaleX(0);opacity:0", 69: "transform:scaleX(0);opacity:0", 73: "transform:scaleX(1.12);opacity:1", (76, 100): "transform:none;opacity:1"})
    art += (f'<g transform="translate({px + 60} {top + 5})"><path d="M0 0V-74" stroke="{INK}" stroke-width="3.4" stroke-linecap="round"{up}/>'
            f'<g transform="translate(1.5 -73)"><path d="M0 0L42 13L0 28z" fill="{gold}"{wave}/></g></g>')
    defs = (f'<radialGradient id="core"><stop stop-color="#FFFBEB"/><stop offset=".25" stop-color="{pale}" stop-opacity=".75"/>'
            f'<stop offset="1" stop-color="{gold}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="world" cx=".5" cy=".0" r=".6"><stop stop-color="#7C4A12"/><stop offset=".45" stop-color="#2B1A0C"/><stop offset="1" stop-color="{bg}"/></radialGradient>')
    return cover("Yonder: a lander crosses a turning galaxy, touches down on a planet and plants a flag", "#D97706", bg, defs, art, s)


# ---- LEVee: the money lands before the storm ---------------------------------------------

def levee():
    blue, violet, green, bg = "#60A5FA", "#A78BFA", "#6EE7B7", "#0B0F16"
    s = Story(16, 86)
    sx, sy = 936, 258

    def pressure(x, y):
        dx, dy = x - sx, (y - sy) * 1.12
        r, a = math.hypot(dx, dy), math.atan2(dy, dx)
        return (r * (1 + .07 * math.cos(2 * a + r / 120) + .03 * math.cos(3 * a - r / 90))
                + min(r / 240, 1) * 44 * noise(x / 135, y / 135, 21))

    levels = [110, 134, 160, 188, 218, 250, 284, 320, 358, 400]
    iso = contours(pressure, (660, -10, 1210, 490), 7, levels)
    art = f'<ellipse cx="{sx}" cy="{sy}" rx="330" ry="270" fill="url(#gw)"/><g mask="url(#sea)" fill="none">'
    for i, lv in enumerate(levels):
        art += f'<path d="{"".join(smooth(p) for p in iso[lv])}" stroke="{mix(violet, "#33415C", .3 + i / 9)}" stroke-width="1.6" opacity="{.6 - .03 * i:.2f}"/>'
    art += "</g>"
    turn = s.at({0: "transform:rotate(0)", 100: "transform:rotate(-360deg)"}, dur=26, ease="linear")  # Northern Hemisphere
    art += f'<g transform="translate({sx} {sy}) scale(1 .893)"><g fill="none" stroke-linecap="round"{turn}>'
    for arm in range(4):
        for strand in range(6):
            pts, reach = [], 3.55 - .75 * rnd(arm * 6 + strand, 7)
            for k in range(52):
                a = k / 51 * reach
                r, th = (24 + strand * 4.2) * math.exp(.50 * a), a + arm * math.pi / 2 + .5 - strand * .05
                pts.append((r * math.cos(th), r * math.sin(th)))
            shade = mix("#EDE9FE", violet if arm % 2 else blue, strand / 6)
            art += f'<path d="{smooth(pts, 7)}" stroke="{shade}" stroke-width="{n(3.8 - strand * .45)}" opacity="{.8 - .11 * strand:.2f}"/>'
    art += "</g></g>"
    coast = [(x + 15 * noise(y / 46, 3, 5) + 7 * noise(y / 17, 7, 6), y)
             for y in range(-10, 495, 7) for x in (640 + 34 * math.sin(y / 150),)]
    shore = smooth(coast, 6)
    art += f'<path d="{shore}L430 490V-10z" fill="#0D1526"/><g fill="none" stroke="{blue}">'
    lap = [s.at({(0, 100): f"opacity:{.72 - .16 * i:.2f}", 50: f"opacity:{.3 - .05 * i:.2f}"}, dur=7, delay=-i * 1.1) for i in range(4)]
    art += "".join(f'<path d="{shore}" transform="translate({-i * 11} 0)" stroke-width="{2.4 if i == 0 else 1.4}" opacity="{.72 - .16 * i:.2f}"{lap[i]}/>' for i in range(4)) + "</g>"
    track = f"M{sx} {sy}C880 200 780 150 674 132"
    drift = s.at({0: "stroke-dashoffset:0", 100: "stroke-dashoffset:-60px"}, dur=6, ease="linear")
    art += (f'<path d="M{sx} {sy - 5}C850 176 780 100 668 62L684 206C760 214 850 230 {sx} {sy + 5}z" fill="url(#cone)"/>'
            f'<path d="{track}" fill="none" stroke="{INK}" stroke-width="3" stroke-dasharray="1 11" stroke-linecap="round"{drift}/>')
    # the clock runs toward landfall: 72h, 48h, 24h
    for words, x, y, lx, ly, a in (("72h", sx, sy, sx + 28, sy - 16, 6), ("48h", 846, 190, 850, 166, 52), ("24h", 756, 151, 752, 126, 66)):
        lit = s.at({0: "opacity:1", 4: "opacity:.35", a: "opacity:.35", (a + 3, 100): "opacity:1"})
        art += f"<g{lit}>" + (node(x, y, 6, INK, bg, False) if x != sx else "") + tag(words, lx, ly, INK, "start" if x == sx else "middle", 27, "#17183A") + "</g>"
    art += f'<circle cx="{sx}" cy="{sy}" r="15" fill="{bg}" stroke="{INK}" stroke-width="3.4"/>' + s.ring(sx, sy, 17, INK, 5, 15, 2.6)
    # the money leaves at 72h and is home before the 48h mark
    hub, out = (566, 262), [(588, 66), (500, 122), (484, 212), (520, 404)]
    rail = f"M{sx} {sy}C860 400 720 372 {hub[0]} {hub[1]}"
    art += f'<path d="{rail}" fill="none" stroke="{blue}" stroke-width="2.6" opacity=".55"/>'
    runs = s.run(rail, blue, 12, 27, width=4.4, tail=20)
    for i, (x, y) in enumerate(out):
        d = f"M{hub[0]} {hub[1]}C{hub[0] - 6} {(hub[1] + y) / 2:g} {x + 16} {(hub[1] + y) / 2:g} {x} {y}"
        a = 28 + i * 4
        art += f'<path d="{d}" fill="none" stroke="{blue}" stroke-width="2.2" opacity=".55"/>'
        runs += s.run(d, blue, a, a + 7, width=3.6, tail=34) + s.ring(x, y, 15, green, a + 7, a + 16, 2.6)
        art += node(x, y, 11, blue, bg)
        art += (f'<g transform="translate({x} {y})"><g{s.pop(a + 6, a + 10)}><circle r="15" fill="{green}"/>'
                f'<path d="M-6 0l4.5 5L7-5" fill="none" stroke="#06281D" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/></g></g>')
    art += runs + node(*hub, 13, violet, bg)
    art += f"<g{s.show(46, 50)}>" + tag("paid", 545, 446, green, size=25) + "</g>"
    defs = (f'<linearGradient id="cone" x1="1" x2="0"><stop stop-color="{violet}" stop-opacity=".42"/><stop offset="1" stop-color="{violet}" stop-opacity=".16"/></linearGradient>'
            f'<linearGradient id="sf" gradientUnits="userSpaceOnUse" x1="640" x2="760" y1="0" y2="0"><stop stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>'
            f'<mask id="sea" maskUnits="userSpaceOnUse" x="440" y="0" width="760" height="480"><path fill="url(#sf)" d="M440 0H1200V480H440z"/></mask>')
    return cover("LEVee: a hurricane 72 hours out. Payments reach four responders on the coast before the 48 and 24 hour marks", "#6366F1", bg, defs, art, s)


# ---- Kavrix: a crowd tightens, the warning comes early ---------------------------------------

def kavrix():
    red, amber, bg = "#FB7185", "#FDBA74", "#100B10"
    s = Story(15, 82)
    hx, hy = 796, 310

    def density(x, y):
        return (math.exp(-(((x - hx) / 158) ** 2 + ((y - hy) / 92) ** 2))
                + .40 * math.exp(-(((x - 1036) / 110) ** 2 + ((y - 376) / 66) ** 2)) + .07 * noise(x / 60, y / 60, 41))

    def grow(big, a, b, w=0):  # w: line width, held steady while the group is scaled
        plain, wide = (f";stroke-width:{w:.2f}px", f";stroke-width:{w / big:.2f}px") if w else ("", "")
        return s.at({0: "transform:none" + plain, 6: f"transform:scale({big}){wide}", a: f"transform:scale({big}){wide}", (b, 100): "transform:none" + plain})

    art = f'<ellipse cx="{hx}" cy="{hy}" rx="320" ry="240" fill="url(#gw)"/>'
    levels = [.14, .26, .4, .55, .7, .85]
    iso = contours(density, (430, 110, 1210, 490), 7, levels)
    for i, lv in enumerate(levels):
        d = "".join(smooth(p) for p in iso[lv])
        inner = s.show(22 + i * 8, 32 + i * 8, .0 if i > 2 else .55)
        art += (f'<g transform="translate({hx} {hy})"><g{grow(1.16 - i * .1, 14 + i * 4, 40 + i * 6)}><g transform="translate({-hx} {-hy})">'
                f'<path d="{d}" fill="{red}" fill-opacity=".06" stroke="{mix("#7C3A4A", red, i / 4)}" stroke-width="{1.6 + i * .15:.1f}"{inner}/></g></g></g>')
    people, groups = [], {}
    for k in range(7000):  # one dot per person, never overlapping
        x, y = 446 + rnd(k, 1) * 748, 120 + rnd(k, 2) * 352
        if x > 988 and y < 214:  # room for the reading
            continue
        v = density(x, y)
        if rnd(k, 3) < v * 1.25 and all(abs(x - a) + abs(y - b) > 12.5 for a, b in people):
            people.append((x, y))
            groups.setdefault((min(3, int(v * 4)), k % 3), []).append((x - hx, y - hy))
    for (band, set_), pts in sorted(groups.items()):  # nearer the middle, they pack in harder
        d = "".join(f"M{n(x)} {n(y)}h0" for x, y in pts)
        far = [1.05, 1.14, 1.24, 1.36][band] + set_ * .03
        sway = s.at({(0, 100): "transform:none", 50: f"transform:translate({[4, -4, 2][set_]}px,{[2, 3, -4][set_]}px)"}, dur=3.6 + set_ * 1.3 + band * .4, delay=-set_)
        art += (f'<g transform="translate({hx} {hy})"><g stroke-width="{5.4 + band * .5:.1f}"{grow(far, 10 + set_ * 3, 58 + set_ * 5, 5.4 + band * .5)}><path{sway} d="{d}" fill="none" '
                f'stroke="{mix(amber, "#FFF1F2", band / 3)}" stroke-linecap="round" opacity="{.5 + band * .16:.2f}"/></g></g>')
    # the drone and what it sees
    dx, dy, half = 796, 78, 186
    sweep = s.at({(0, 100): "transform:translateX(-26px)", 50: "transform:translateX(26px)"}, dur=9)
    hover = s.at({(0, 100): "transform:none", 50: "transform:translateY(5px)"}, dur=4.2)
    blur = s.at({(0, 100): "transform:scaleX(1)", 50: "transform:scaleX(.45)"}, dur=.5)
    scan = s.at({(0, 100): "transform:none", 50: "transform:translateY(178px)"}, dur=6)
    art += (f'<g{sweep}><path d="M{dx} {dy + 12}L{hx - half} 250V402H{hx + half}V250z" fill="url(#beam)"/>'
            f'<path d="M{hx - half + 8} 222h{half * 2 - 16}" stroke="{red}" stroke-width="2.4" opacity=".7"{scan}/>')
    corners = [(hx - half, 214, 1, 1), (hx + half, 214, -1, 1), (hx - half, 408, 1, -1), (hx + half, 408, -1, -1)]
    alarm = s.at({(0, 66): f"stroke:{INK}", 69: f"stroke:{red}", 72: f"stroke:{INK}", 75: f"stroke:{red}", (79, 100): f"stroke:{INK}"})
    art += f'<path{alarm} d="' + "".join(f"M{x} {y + 30 * v}V{y}H{x + 30 * h}" for x, y, h, v in corners)
    art += f'" fill="none" stroke="{INK}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>'
    art += f'<g{hover}><g fill="none" stroke="{INK}" stroke-linecap="round"><path d="M{dx - 48} {dy - 15}L{dx - 15} {dy}M{dx + 48} {dy - 15}L{dx + 15} {dy}" stroke-width="5"/>'
    for side in (-1, 1):
        art += (f'<path d="M{dx + side * 50} {dy - 15}v-10" stroke-width="3"/><g transform="translate({dx + side * 50} {dy - 28})">'
                f'<path d="M-31 0h62" stroke-width="3.4"{blur}/></g>')
    art += (f'</g><rect x="{dx - 21}" y="{dy - 11}" width="42" height="23" rx="9" fill="{INK}"/>'
            f'<circle cx="{dx}" cy="{dy + 15}" r="7" fill="{bg}" stroke="{red}" stroke-width="3"/></g></g>')
    # the reading climbs before the crowd is at its tightest
    rx, ry = 1004, 100
    art += tag("crush risk", rx, ry, DIM, size=24)
    mid = s.at({(0, 3): "opacity:0", (6, 46): "opacity:1", (49, 100): "opacity:0"})
    top = s.at({0: "opacity:1", (4, 49): "opacity:0", (52, 100): "opacity:1"})
    art += f'<g opacity="0"{mid}>' + text("MODERATE", rx, ry + 36, 29, amber, "strong") + "</g>"
    art += f"<g{top}>" + text("HIGH", rx, ry + 38, 40, red, "strong") + "</g>"
    for i in range(5):
        c = mix(amber, red, i / 4)
        art += (f'<path d="M{rx + 3 + i * 32} {ry + 62}h22" stroke="#4A2A35" stroke-width="7" stroke-linecap="round"/>'
                f'<path d="M{rx + 3 + i * 32} {ry + 62}h22" stroke="{c}" stroke-width="7" stroke-linecap="round"{s.show(4 + i * 11, 7 + i * 11) if i > 1 else ""}/>')
    art += s.ring(hx, hy, 50, red, 52, 68, 3.6, 3)
    art += tag("simulated view", 462, 456, "#8C6F78", size=20, halo=bg)
    defs = (f'<linearGradient id="beam" x2="0" y2="1"><stop stop-color="{red}" stop-opacity=".34"/>'
            f'<stop offset="1" stop-color="{red}" stop-opacity="0"/></linearGradient>')
    return cover("Kavrix, simulated view: a drone watches a crowd pack together while the crush risk climbs from moderate to high", "#E11D48", bg, defs, art, s)


# ---- Finotch: the notch opens, plays, counts down, checks the day --------------------------------

def finotch():
    lime, bg, spring = "#BEF264", "#0C0F0B", "cubic-bezier(.3,.8,.2,1)"
    s = Story(18, 26)
    x0, x1, top, cx = 486, 1154, 62, 820
    art = f'<ellipse cx="{cx}" cy="200" rx="380" ry="260" fill="url(#gw)"/>'
    art += f'<path d="M{x0} 500V{top + 28}a28 28 0 0 1 28-28H{x1 - 28}a28 28 0 0 1 28 28V500" fill="url(#wall)" stroke="#4B5563" stroke-width="3"/>'
    waves = ""
    for i in range(8):
        pts = [(x, 326 + i * 23 + 26 * noise(x / 150, i * .35, 51) + 10 * noise(x / 60, i * .5, 52)) for x in range(x0 - 40, x1 + 50, 10)]
        swell = s.at({(0, 100): "transform:none", 50: f"transform:translate({(-1) ** i * 14}px,{3 + i % 3}px)"}, dur=9 + i * 1.3)
        waves += f'<path d="{smooth(pts, 8)}" stroke-width="1.8" opacity="{.6 - i * .055:.2f}"{swell}/>'
    art += f'<g clip-path="url(#scr)"><g fill="none" stroke="{lime}">{waves}</g>'
    # the notch: two rigid corners and a stretchy middle, so the curves never distort
    w, h, r, inn, up = 236, 214, 36, 144, 162
    box = lambda closed: s.at({(0, 5): closed, (10, 88): "transform:none", (93, 100): closed}, ease=spring)
    edge = f"translate({inn}px,{-up}px)", f"translate({-inn}px,{-up}px)"
    art += (f'<g{box("transform:" + edge[0])}><path d="M{cx - w} {top - 180}V{top + h - r}a{r} {r} 0 0 0 {r} {r}h14V{top - 180}z" fill="#000"/></g>'
            f'<g{box("transform:" + edge[1])}><path d="M{cx + w} {top - 180}V{top + h - r}a{r} {r} 0 0 1 {-r} {r}h-14V{top - 180}z" fill="#000"/></g>'
            f'<g{box(f"transform:translateY({-up}px)")}><g transform="translate({cx} 0)"><path{box("transform:scaleX(.26)")} d="M{-w + r} {top - 180}H{w - r}V{top + h}H{-w + r}z" fill="#000"/></g></g>')
    art += f'<circle cx="{cx}" cy="{top + 18}" r="6.5" fill="#111827" stroke="#374151" stroke-width="2.4"/></g>'

    def scene(a, b, body, first=False):
        """One widget: slides up as it fades in, and makes room for the next."""
        off = "opacity:0;transform:translateY(12px) scale(.97)"
        k = s.at({(0, a): off, (a + 4, b): "opacity:1;transform:none", (b + 3, 100): "opacity:0;transform:translateY(-8px) scale(.98)"}, ease=spring)
        return f'<g transform="translate({cx} {top + 112})"><g opacity="{int(first)}"{k}>{body}</g></g>'

    # music
    L = -w + 30
    art_in = s.at({(0, 9): "transform:scale(.5);opacity:0", (15, 100): "transform:none;opacity:1"}, ease=spring)
    music = f'<g transform="translate({L + 54} -4)"><g{art_in}><rect x="-54" y="-54" width="108" height="108" rx="22" fill="url(#art)"/><g fill="none" stroke="{bg}" stroke-width="2.6" opacity=".55">'
    music += "".join(f'<circle r="{q}"/>' for q in (11, 20, 29, 38)) + "</g></g></g>"
    for i in range(20):
        tall = 16 + 46 * abs(math.sin(i * .62) * math.cos(i * .23 + .4)) + 10 * rnd(i, 6)
        beat = s.at({(0, 100): "transform:scaleY(1)", 25: f"transform:scaleY({.35 + .3 * rnd(i, 21):.2f})", 50: f"transform:scaleY({.8 + .5 * rnd(i, 22):.2f})", 75: f"transform:scaleY({.4 + .4 * rnd(i, 23):.2f})"}, dur=1.1 + (i % 4) * .17)
        music += f'<g transform="translate({n(L + 142 + i * 14)} -22)"><path d="M0 {n(-tall / 2)}v{n(tall)}" stroke="{lime if i < 12 else "#55633F"}" stroke-width="6.4" stroke-linecap="round"{beat}/></g>'
    play = s.at({(0, 10): "transform:translateX(-46px)", (40, 100): "transform:translateX(24px)"}, ease="linear")
    x = L + 139
    music += (f'<path d="M{x} 40h272" stroke="#2F362A" stroke-width="7" stroke-linecap="round"/><g clip-path="url(#bar)"><path{play} d="M{x - 60} 40h206" stroke="{INK}" stroke-width="7" stroke-linecap="round"/></g>'
              f'<circle{play} cx="{x + 146}" cy="40" r="9.5" fill="{INK}"/>')
    art += scene(9, 36, music, True)
    # focus timer
    ring = 2 * math.pi * 50
    drain = s.at({(0, 40): "stroke-dashoffset:0", (62, 100): f"stroke-dashoffset:{ring * .34:.0f}px"}, ease="linear")
    timer = (f'<circle cx="{L + 66}" r="50" fill="none" stroke="#2F362A" stroke-width="11"/>'
             f'<circle cx="{L + 66}" r="50" fill="none" stroke="{lime}" stroke-width="11" stroke-linecap="round" stroke-dasharray="{ring:.1f}" transform="rotate(-90 {L + 66} 0)"{drain}/>')
    timer += text("Focus", L + 152, -22, 25, DIM)
    for i, t in enumerate(("25:00", "24:59", "24:58", "24:57")):
        a, b = 38 + i * 6, 44 + i * 6
        k = s.at({(0, a): "opacity:0", (a + .01, b): "opacity:1", (b + .01, 100): "opacity:0"} if i < 3 else {(0, a): "opacity:0", (a + .01, 100): "opacity:1"}, ease="linear")
        timer += f'<g opacity="{int(i == 0)}"{k}>' + text(t, L + 149, 42, 66, INK, "display") + "</g>"
    art += scene(39, 61, timer)
    # calendar
    cal = text("Today", L + 4, -34, 25, DIM)
    for i, (words, c) in enumerate((("Stand-up", lime), ("Demo day", "#FDA4AF"))):
        rise = s.at({(0, 65 + i * 2): "opacity:0;transform:translateX(-10px)", (69 + i * 2, 100): "opacity:1;transform:none"}, ease=spring)
        cal += (f'<g{rise}><rect x="{L}" y="{-16 + i * 42}" width="186" height="35" rx="10" fill="{c}" fill-opacity=".16"/>'
                f'<path d="M{L + 11} {-8 + i * 42}v19" stroke="{c}" stroke-width="5" stroke-linecap="round"/>' + text(words, L + 25, 9 + i * 42, 22, INK) + "</g>")
    for d in range(28):
        gx, gy = L + 232 + (d % 7) * 29, -40 + (d // 7) * 30
        today = d == 16
        cal += f'<circle cx="{gx}" cy="{gy}" r="{11 if today else 5}" fill="{lime if today else "#4B5563" if d % 7 < 5 else "#2F362A"}"/>'
    art += scene(64, 86, cal)
    # which widget is showing
    for i, (a, b) in enumerate(((9, 36), (39, 61), (64, 86))):
        x = cx + (i - 1) * 28
        shown = s.at({(0, 7): "opacity:0", (11, 86): "opacity:1", (89, 100): "opacity:0"})
        on = s.at({(0, a): "opacity:0", (a + 3, b): "opacity:1", (b + 3, 100): "opacity:0"})
        art += f'<g{shown}><circle cx="{x}" cy="{top + h - 22}" r="5" fill="#4B5563"/><circle cx="{x}" cy="{top + h - 22}" r="7" fill="{lime}" opacity="{int(i == 0)}"{on}/></g>'
    # the pointer that opens it
    point = s.at({0: "transform:translate(60px,120px)", (5, 86): "transform:none", (95, 100): "transform:translate(60px,120px)"})
    art += (f'<g{point}><path d="M{cx + 120} {top + h - 16}l0 50 12.500-11.500 9 20.500 9-4.500-9-19.500 17-1z" fill="{INK}" stroke="#000" stroke-width="3" stroke-linejoin="round"/></g>')
    defs = (f'<linearGradient id="wall" x2="0" y2="1"><stop stop-color="#1A2212"/><stop offset="1" stop-color="#0F1410"/></linearGradient>'
            f'<linearGradient id="art" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#ECFCCB"/><stop offset="1" stop-color="#65A30D"/></linearGradient>'
            f'<clipPath id="scr"><path d="M{x0} 500V{top + 1}H{x1}V500z"/></clipPath><clipPath id="bar"><rect x="{L + 135}" y="30" width="282" height="20" rx="10"/></clipPath>')
    return cover("Finotch: the MacBook notch opens into a music player, turns into a focus timer, then today's calendar, and closes", "#65A30D", bg, defs, art, s)


# ---- Dusk: three signals go in, one answer comes out ---------------------------------------------

def dusk():
    pale, blue, bg = "#BFDBFE", "#3B82F6", "#0A0D16"
    s = Story(14, 86)
    cx, cy, R = 786, 222, 146
    art = f'<circle cx="{cx}" cy="{cy}" r="300" fill="url(#gw)"/>'
    for k in range(60):  # a few stars, clear of everything else
        x, y = 450 + rnd(k, 1) * 740, 14 + rnd(k, 2) * 452
        if math.hypot(x - cx, y - cy) > R + 30 and (y < 70 or (y > 400 and abs(x - cx) > 170) or (x > 960 and abs(y - cy) > 90)):
            art += f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(1 + 1.2 * rnd(k, 3))}" fill="{pale}" opacity="{.25 + .5 * rnd(k, 4):.2f}"/>'
    # each signal repeats every 120 units, so sliding it by 120 loops cleanly
    shapes = (lambda x: -34 * math.exp(-(((x % 120) - 60) / 5) ** 2) + 13 * math.exp(-(((x % 120) - 74) / 6) ** 2),
              lambda x: 10 * math.sin(x * math.tau / 15) * (.7 + .3 * math.sin(x * math.tau / 120)),
              lambda x: 25 * math.sin(x * math.tau / 10) * math.sin(x * math.tau / 120) ** 2)
    art += '<g mask="url(#in)">'
    for i, (word, wave) in enumerate(zip(("reaction", "tremor", "speech"), shapes)):
        y = 132 + i * 100
        slide = s.at({0: "transform:translateX(-120px)", 100: "transform:none"}, dur=(4, 6, 5)[i], ease="linear")
        d = smooth([(x, y + wave(x)) for x in range(320, 800, 2)], 2)
        art += f'<path d="{d}" fill="none" stroke="{pale}" stroke-width="3" stroke-linejoin="round"{slide}/>'
    art += "</g>"
    for i, word in enumerate(("reaction", "tremor", "speech")):
        art += tag(word, 462, 132 + i * 100 - (44 if i == 0 else 34), halo=bg)
    # the moon, drawn as rows of ground so the craters show
    art += f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#moon)"/><g clip-path="url(#disc)"><g fill="none" stroke="url(#lit)">'
    craters = [(-55, -61, 35), (30, -88, 24), (69, -24, 41), (-17, 52, 46), (55, 77, 28), (-93, 17, 27), (100, 46, 19), (5, -28, 17)]
    for row in range(-19, 20):
        y0 = row * 7.6
        if abs(y0) >= R:
            continue
        half, pts = math.sqrt(R * R - y0 * y0), []
        for k in range(int(half * 2 / 4) + 1):
            x = -half + k * 4
            dz = 2.6 * noise(x / 22, y0 / 22, 31) + 1.2 * noise(x / 8, y0 / 8, 32)
            for ax, ay, ar in craters:  # raised rim, sunken floor
                q = math.hypot(x - ax, y0 - ay) / ar
                dz += -8 * math.exp(-((q - 1) / .22) ** 2) + (5 * (1 - q * q) if q < 1 else 0)
            pts.append((cx + x, cy + y0 + dz * min(1, (half - abs(x)) / 20)))
        art += f'<path d="{smooth(pts, 5)}" stroke-width="{2.2 if row % 2 else 1.6}"/>'
    # night slides off as the tests come in
    night = s.at({0: "transform:none", 7: "transform:translateX(150px)", 14: "transform:translateX(150px)", (56, 100): "transform:none"})
    art += f'</g><circle cx="{cx - 190}" cy="{cy - 12}" r="{R + 18}" fill="{bg}" opacity=".86"{night}/></g>'
    art += f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="url(#lit)" stroke-width="2.4"/>'
    # one answer leaves
    ox = 1084
    art += f'<path d="M{cx + R + 12} {cy}H{ox - 44}" stroke="{pale}" stroke-width="3" stroke-dasharray="2 9" stroke-linecap="round" opacity=".6"/>'
    art += s.run(f"M{cx + R + 12} {cy}H{ox - 44}", pale, 54, 64, width=4, tail=30)
    art += s.ring(ox, cy, 32, pale, 64, 78, 2.2)
    art += (f'<g transform="translate({ox} {cy})"><g{s.pop(62, 68)}><circle r="32" fill="{blue}"/>'
            f'<path d="M-13 1l9 9 17-19" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></g></g>')
    art += f"<g{s.show(64, 70)}>" + tag("fit for duty", ox, cy + 74, INK, "middle") + "</g>"
    art += tag("scores stay private", cx, 436, DIM, "middle", halo=bg)
    defs = (f'<radialGradient id="moon" cx=".72" cy=".3" r=".9"><stop stop-color="#1E3A8A"/><stop offset=".55" stop-color="#14213F"/>'
            f'<stop offset="1" stop-color="{bg}"/></radialGradient>'
            f'<radialGradient id="lit" gradientUnits="userSpaceOnUse" cx="{cx + 72}" cy="{cy - 66}" r="260"><stop stop-color="#F8FAFC"/>'
            f'<stop offset=".34" stop-color="{pale}"/><stop offset=".68" stop-color="{blue}"/><stop offset="1" stop-color="#172554"/></radialGradient>'
            '<linearGradient id="fd" gradientUnits="userSpaceOnUse" x1="440" y1="0" x2="680" y2="0"><stop stop-color="#fff" stop-opacity=".25"/>'
            '<stop offset=".3" stop-color="#fff"/><stop offset=".72" stop-color="#fff"/><stop offset=".94" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<mask id="in" maskUnits="userSpaceOnUse" x="440" y="0" width="260" height="480"><path fill="url(#fd)" d="M440 0h260v480h-260z"/></mask>'
            f'<clipPath id="disc"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath>')
    return cover("Dusk: reaction, tremor and speech signals enter a moon as its shadow clears. One answer comes out, fit for duty", blue, bg, defs, art, s)


# ---- Dropwise: a wide banner for the smaller slot ------------------------------------------------

def banner(name, lines, accent, alt, defs, art, base="#0B0F16"):
    y = 480 - 52 - 40 * (len(lines) - 1)
    copy = text(name, 52, y - 58, 100, INK, "display")
    copy += "".join(text(line, 56, y + 40 * i, 30, DIM) for i, line in enumerate(lines))
    frame = (f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{base}"/>'
             f'<stop offset="1" stop-color="{mix(base, accent, .13)}"/></linearGradient>'
             f'<radialGradient id="gw"><stop stop-color="{accent}" stop-opacity=".22"/>'
             f'<stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>'
             '<linearGradient id="fd"><stop offset=".3" stop-color="#fff" stop-opacity="0"/>'
             '<stop offset=".5" stop-color="#fff"/></linearGradient>'
             f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="1200" height="480">'
             f'<path fill="url(#fd)" d="M0 0H1200V480H0z"/></mask>'
             f'<clipPath id="c"><rect width="1200" height="480" rx="22"/></clipPath>')
    return svg(1200, 480, alt, f'{MOTION}<defs>{frame}{defs}</defs><g clip-path="url(#c)">'
               f'<path fill="url(#bg)" d="M0 0H1200V480H0z"/>{art}{copy}</g>'
               f'<rect x=".75" y=".75" width="1198.5" height="478.5" rx="21.5" fill="none" stroke="{EDGE}" stroke-width="1.5"/>')


def label(s, x, y, fill=DIM, anchor="start", size=19, halo=""):
    edge = f' stroke="{halo}" stroke-width="7" stroke-linejoin="round" paint-order="stroke"' if halo else ""
    return text(s, x, y, size, fill, "mono", anchor, extra=edge)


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
            f'<mask id="ds" maskUnits="userSpaceOnUse" x="0" y="0" width="1200" height="480"><path fill="url(#df)" d="M492 108H1200V480H492z"/>'
            f'<path fill="url(#dt)" d="M640 0H1200V109H640z"/></mask>'
            '<linearGradient id="dt" gradientUnits="userSpaceOnUse" x1="664" y1="0" x2="760" y2="0"><stop stop-color="#fff" stop-opacity=".15"/>'
            '<stop offset="1" stop-color="#fff"/></linearGradient>')
    art += text("45", 648, 64, 42, INK, "display", "end") + label("from cache", 648, 90, DIM, "end", 18)
    art += label("200 requests", 506, 458, DIM, size=18)
    return banner("Dropwise", ["AI requests, measured", "in water"], "#0891B2",
                 "Dropwise cover: of 200 requests, 45 are answered from cache, 72 go to a small model and 83 to a large one", defs, art)


COVERS = {"vantage": vantage, "yonder": yonder, "levee": levee, "kavrix": kavrix, "finotch": finotch, "dusk": dusk}
BANNERS = {"dropwise": dropwise}

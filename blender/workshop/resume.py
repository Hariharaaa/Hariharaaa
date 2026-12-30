"""The drafting table: a plotter draws the Intelligence Core on a sheet of paper.

When a drawing is done the roll moves on, a clean sheet comes, and the pen begins again. So the loop has no seam, and the first frame is a finished drawing.
"""
import math

import instruments as I
import materials as M
import numpy as np
import shapes as S
from animation import ease, film, hold, wave
from gears import outline

TAU = math.tau
W, H = 5.2, 3.0  # the sheet


def ring(x, y, r, a=0.0, b=TAU, n=72):
    return [(x + r * math.cos(v), y + r * math.sin(v)) for v in np.linspace(a, b, n)]


def drawing():
    """The strokes in the order they are drawn: (points, how thick the line is)."""
    x, y, out = -1.18, .10, []
    thick, thin = .0085, .0045
    for a, b in (((x - 1.30, y), (x + 1.30, y)), ((x, y - 1.22), (x, y + 1.22))):  # centre lines
        out += [([(a[0] + (b[0] - a[0]) * (k + .0) / 13, a[1] + (b[1] - a[1]) * k / 13), (a[0] + (b[0] - a[0]) * (k + .68) / 13, a[1] + (b[1] - a[1]) * (k + .68) / 13)], thin) for k in range(13)]
    out += [(ring(x, y, r), thick) for r in (1.10, 1.02)]
    teeth = [(x + p[0], y + p[1]) for p in outline(36, .90)]
    out += [(teeth + teeth[:1], thick)]
    out += [(ring(x, y, r), t) for r, t in ((.72, thin), (.60, thick), (.27, thick))]
    for k in range(6):  # blades of the iris, locks
        a = TAU * k / 6
        out.append(([(x + .27 * math.cos(a), y + .27 * math.sin(a)), (x + .60 * math.cos(a + 1.05), y + .60 * math.sin(a + 1.05))], thick))
        out.append((ring(x + 1.06 * math.cos(a), y + 1.06 * math.sin(a), .028, n=14), thin))
    # the side view
    u, v = 1.24, .40
    for x0, x1, h in ((0, .16, .88), (.16, .30, .72), (.30, .58, .88), (.58, .70, .48), (.70, .84, .22)):
        out.append(([(u + x0, v - h), (u + x1, v - h), (u + x1, v + h), (u + x0, v + h), (u + x0, v - h)], thick))
    out += [([(u + .30, v - .88 + .11 * k), (u + .58, v - .88 + .11 * k + .14)], thin) for k in range(15)]
    # dimensions with their arrows
    def size(a, b, off):
        (ax, ay), (bx, by) = a, b
        flat = abs(ay - by) < 1e-6
        o = (0, off) if flat else (off, 0)
        p, q = (ax + o[0], ay + o[1]), (bx + o[0], by + o[1])
        out.extend([([a, p], thin), ([b, q], thin), ([p, q], thin)])
        for (px, py), s in ((p, 1), (q, -1)):
            d = (.055 * s, 0) if flat else (0, .055 * s)
            e = (0, .020) if flat else (.020, 0)
            out.append(([(px + d[0] + e[0], py + d[1] + e[1]), (px, py), (px + d[0] - e[0], py + d[1] - e[1])], thin))
    size((x - 1.10, y - 1.02), (x + 1.10, y - 1.02), -.27)
    size((u, v - .88), (u + .84, v - .88), -.17)
    size((u + .84, v - .88), (u + .84, v + .88), .20)
    return out


@film((1200, 560), 12, 10, 40, ("dark", "light"))
def drafting(cut):
    theme, eye, light = I.stage(cut, -10, 34, 12.7, (.04, .02, .94), 62, stop=.24, focus=(0, -.1, 1.0), size=3.8, power=1.1, seed=196, deep=12)
    dark = theme == "dark"
    table = I.face(None, (0, .10, 1.02), 62)
    S.box("table", (W + 1.0, H + .60, .12), M.dark_steel("x"), table, (0, 0, -.075), .025, .06)
    S.annulus("table rim", S.rounded(W + 1.1, H + .70, .10), S.rounded(W + .86, H + .46, .05), .17, M.titanium("x"), table, (0, 0, -.06), .014)
    for s in (-1, 1):
        S.box("leg", (.14, .5, 1.3), M.titanium(), None, (s * 2.4, .75, .60), .02)
    paper, ink = ("#1B1E23", "#ECEAE4") if dark else ("#F3F1EB", "#23262B")
    S.box("paper", (W, H + .5, .006), M.plain(paper, .82, grain=.05), table, (0, 0, .002), 0)
    line = M.lamp("ink", ink, .62 if dark else 0) if dark else M.plain(ink, .6)
    faint = M.lamp("faint ink", ink, .10) if dark else M.plain("#C9C5BB", .7)
    moving = S.empty("printed", (0, 0, .0062), table)  # what is on the paper already: grid, frame, title block
    span = H + .5
    for y in (0, -span):
        S.many("grid", [S.block((.004, H - .16, .0006), (x, y, 0)) for x in np.arange(-W / 2 + .2, W / 2 - .1, .2)] + [S.block((W - .16, .004, .0006), (0, y + v, 0)) for v in np.arange(-H / 2 + .2, H / 2 - .1, .2)], faint, moving)
        S.annulus("frame", S.rounded(W - .16, H - .16, .01), S.rounded(W - .184, H - .184, .01), .001, line, moving, (0, y, 0), 0)
        x0, y0 = W / 2 - .09, y - H / 2 + .09
        S.many("title block", [S.block((1.30, .010, .001), (x0 - .65, y0 + .46, 0)), S.block((.010, .46, .001), (x0 - 1.30, y0 + .23, 0)), S.block((1.30, .006, .001), (x0 - .65, y0 + .20, 0))], line, moving)
        S.letters("HARIHARA SRINIVAS T", .092, line, moving, (x0 - 1.24, y0 + .295, 0), "strong", .001, .01, "start")
        S.letters("ENGINEERING BLUEPRINT", .062, line, moving, (x0 - 1.24, y0 + .075, 0), "mono", .001, 0, "start")
    # the strokes, and the moment each of them is made
    strokes = drawing()
    start, end, up = .15, .90, .10  # how much of a unit it takes to lift the pen and go on
    lengths = [sum(math.dist(a, b) for a, b in zip(p, p[1:])) for p, _ in strokes]
    gaps = [up + .35 * math.dist(a[0][-1], b[0][0]) for a, b in zip(strokes, strokes[1:])] + [0]
    rate = (end - start) / (sum(lengths) + sum(gaps))
    when, now, path = [], start, []
    for (points, _), length, gap in zip(strokes, lengths, gaps):
        when.append((now, length * rate))
        done = 0.0
        path.append((now, *points[0], 0.0))
        for a, b in zip(points, points[1:]):
            done += math.dist(a, b)
            path.append((now + done * rate, *b, 0.0))
        now += length * rate
        path.append((now + gap * rate * .5, *points[-1], 1.0) if gap else (now, *points[-1], 1.0))
        now += gap * rate
    body, light_ = (ink, .62) if dark else (ink, 0)
    drawn = S.empty("drawn", (0, 0, .0070), table)
    old = S.empty("old drawing", (0, 0, .0070), table)
    flat = [[(x, y, 0) for x, y in p] for p, _ in strokes]
    ink_live = ink_material("live ink", ink, light_)
    S.tubes("live", flat, [t for _, t in strokes], ink_live, drawn, 6, when)
    S.tubes("done", flat, [t for _, t in strokes], line, old, 6)
    # the plotter
    for s in (-1, 1):
        S.box("side rail", (.12, H + .34, .10), M.anodized(), table, (s * (W / 2 + .19), 0, .03), .012)
        S.rod("side rod", .026, -H / 2 - .1, H / 2 + .1, M.steel(), table, (s * (W / 2 + .19), 0, .11), (0, 1, 0))
        S.rod("roller", .075, -W / 2 - .05, W / 2 + .05, M.rubber(), table, (0, s * (H / 2 + .04), .075), (1, 0, 0))
        for x in np.linspace(-W / 2 + .3, W / 2 - .3, 6):
            S.ringed("roller ring", .070, .084, -.05, .05, M.titanium("turned"), S.turn(S.empty("r", (x, s * (H / 2 + .04), .075), table), (1, 0, 0)), c=.004, sides=48)
    bridge = S.empty("bridge", (0, 0, 0), table)
    S.box("beam", (W + .62, .16, .12), M.titanium("x"), bridge, (0, .13, .30), .014)
    S.box("beam line", (W + .624, .164, .012), M.signal_orange(), bridge, (0, .13, .275), .001)
    for s in (-1, 1):
        S.box("bridge foot", (.20, .30, .26), M.cast(), bridge, (s * (W / 2 + .19), .08, .20), .020)
    S.many("beam scale", [S.block((.006, .05 if k % 5 else .09, .002), (-W / 2 + k * W / 100, .16, .361)) for k in range(101)], M.void(), bridge)
    cart = S.empty("cart", (0, 0, 0), bridge)
    S.box("cart", (.30, .30, .13), M.cast(), cart, (0, .10, .42), .020)
    S.box("cart line", (.304, .304, .010), M.signal_orange(), cart, (0, .10, .45), .001)
    pen = S.empty("pen", (0, 0, 0), cart)
    S.turned("pen", [(.002, .008), (.010, .05), (.026, .11), (.040, .16), (.040, .52), (.034, .56), (.001, .56)], M.titanium("turned"), pen, sides=48)
    S.ringed("pen ring", .040, .044, .20, .23, M.signal_orange(), pen, c=.001, sides=48)
    tip = S.ringed("pen light", .012, .020, .055, .065, M.lamp("pen light", M.ORANGE, 0), pen, c=.001, sides=32)
    # things a draughtsman has on the table: a rule, a clip and a set square
    S.box("clip", (1.1, .24, .05), M.platinum("x"), table, (-1.4, H / 2 + .19, .06), .010)
    S.screws("clip screws", [(-1.4 + s * .42, H / 2 + .19, .085) for s in (-1, 1)], .036, M.steel(), M.void(), table)
    rule = S.empty("rule", (0, -H / 2 - .20, .02), table)
    S.box("rule", (W + .2, .20, .035), M.platinum("x"), rule, (0, 0, .0), .006)
    S.many("rule ticks", [S.block((.006, (.05, .03, .03, .03, .03)[k % 5] + (.03 if k % 10 == 0 else 0), .002), (-W / 2 + k * W / 130, .06, .018)) for k in range(131)], M.void(), rule)
    nodes = []
    for k, words in enumerate(("2024", "2025", "2026", "2027", "2028")):
        x = -W / 2 + .3 + k * (W - .6) / 4
        S.letters(words, .070, M.void(), rule, (x + .085, -.055, .018), "strong", .002, 0, "start")
        nodes.append(I.lens_lamp(rule, (x, -.03, .016), .026))

    def at(t):
        going = ease(.015, .125, t) if t < .5 else 0
        moving.location.y = old.location.y = span * going
        S.show(old, t < .13), S.show(drawn, t >= .13)
        ink_live.node_tree.nodes["now"].outputs[0].default_value = t
        if t <= start or t >= now - 1e-9:
            home = (W / 2 - .12, H / 2 - .28)
            k = ease(.90, .965, t) if t > .5 else 1 - ease(.10, start, t)
            begin = path[0] if t < .5 else path[-1]
            x, y, high = begin[1] + (home[0] - begin[1]) * k, begin[2] + (home[1] - begin[2]) * k, 1.0 if k > .02 else begin[3] * (t > .5)
        else:
            i = max(np.searchsorted([p[0] for p in path], t, "right") - 1, 0)
            a, b = path[i], path[min(i + 1, len(path) - 1)]
            k = (t - a[0]) / max(b[0] - a[0], 1e-9)
            x, y, high = (a[j] + (b[j] - a[j]) * k for j in (1, 2, 3))
        bridge.location.y, cart.location.x, pen.location.z = y, x, .006 + .10 * high
        M.glow(tip, 1.6 * (1 - high))
        for k, node in enumerate(nodes):  # the years light up while the sheet fills
            M.glow(node, .06 + 1.4 * (1 - hold(.02, .08, .24 + .15 * k, .27 + .15 * k, t)))
        eye.move(1.4 * wave(t), .5 * wave(t, 1, .25), 0)
    return at


def ink_material(name, color, light):
    """Ink that is there from the moment the pen has passed. Before that the paper shows through."""
    material, n, end = M.blank(name)
    now = n("ShaderNodeValue")
    now.node.name = "now"
    dry = n.math("GREATER_THAN", now, n("ShaderNodeAttribute", attribute_name="strand", out=2))
    return M.finish(material, n, end, Base_Color=M.rgb(color) if not light else (0, 0, 0, 1), Roughness=.6, Specular_IOR_Level=.2, Emission_Color=M.rgb(color), Emission_Strength=light, Alpha=dry)

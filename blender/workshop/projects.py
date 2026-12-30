"""Treadle, Dropwise, Sakshyam and Kavrix: one machine each, and each shows what its project does."""
import math
import random

import instruments as I
import lighting
import materials as M
import numpy as np
import shapes as S
from animation import ease, film, hold, route, wave
from gears import gear

TAU, CARD, CUTS = math.tau, (840, 560), ("dark", "light")


# ---- Treadle: a loom that listens ---------------------------------------------------------------------

def cloth(repeat):
    """Woven stripes and diamonds. The node called `roll` moves the pattern on."""
    material, n, end = M.blank("cloth")
    split = n("ShaderNodeSeparateXYZ", n("ShaderNodeTexCoord", out=2))
    roll = n("ShaderNodeValue")
    roll.node.name = "roll"
    u, v = split, n.math("FRACT", n.math("ADD", n.math("DIVIDE", split.node.outputs[1], repeat), roll))
    d = n.math("ADD", n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("MULTIPLY", u, 7.0)), .5)), n.math("MULTIPLY", n.math("ABSOLUTE", n.math("SUBTRACT", v, .5)), 1.9))
    base = n.ramp(v, (.0, M.rgb("#F0E8DA")), (.12, M.rgb("#FF5A1F")), (.17, M.rgb("#F0E8DA")), (.24, M.rgb("#2A2F36")), (.76, M.rgb("#F0E8DA")), (.83, M.rgb("#FF5A1F")), (.88, M.rgb("#F0E8DA")))
    base.node.color_ramp.interpolation = "CONSTANT"
    diamond = n.math("LESS_THAN", d, .42)
    inner = n.math("LESS_THAN", d, .20)
    tint = n.blend(inner, n.blend(diamond, base, M.rgb("#FFAC44")), M.rgb("#F0E8DA"))
    fine = n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", u, 560.0)), n.math("SINE", n.math("MULTIPLY", split.node.outputs[1], 300.0)))
    return M.finish(material, n, end, (fine, .35, .006), Base_Color=tint, Roughness=.85)


@film(CARD, 8, 10, 36, CUTS)
def treadle(cut):
    theme, eye, light = I.stage(cut, 17, 21, 9.9, (0, -.40, 1.02), 62, stop=.28, focus=(0, -.7, 1.2), size=2.8, seed=31)
    I.plinth(3.9, 3.7, .24, "TREADLE", at=(0, -.35, 0), size=.13)
    z0, high, fell, heddle, half = .30, 1.36, -.42, .30, 1.10
    metal, dark, steel = M.titanium("z"), M.anodized(), M.steel()
    for s in (-1, 1):
        S.plate("side", [(-1.12, 0), (1.12, 0), (1.12, .12), (.98, .22), (.98, 1.10), (.74, 1.34), (.56, 1.34), (.50, 1.90), (.10, 1.90), (.02, 1.34), (-.86, 1.34), (-1.0, 1.18), (-1.0, .22), (-1.12, .12)], .09, metal, holder := S.empty("side", (s * 1.36, 0, z0)), bevel=.014)
        holder.rotation_euler = (TAU / 4, 0, TAU / 4)
        S.screws("side screws", [(x, y, .045) for x, y in ((-.9, .3), (.9, .3), (-.9, 1.1), (.6, 1.2), (.15, 1.75), (.45, 1.75))], .035, steel, M.void(), holder)
        S.screws("side screws", [(-x, y, .045) for x, y in ((-.9, .3), (.9, .3), (-.9, 1.1), (.6, 1.2), (.15, 1.75), (.45, 1.75))], .035, steel, M.void(), I.face(None, (s * 1.36, 0, z0), 0, 90 * s))
    for y, z in ((.85, .5), (-.8, .5), (.30, 2.16)):
        S.rod("tie rod", .045, -1.33, 1.33, steel, None, (0, y, z), (1, 0, 0))
    # the warp: two sets of threads that change places
    xs = np.linspace(-half, half, 96)
    sets = []
    bend = lambda y: max(0, 1 - (y - heddle) / (.92 - heddle)) if y > heddle else max(0, (y - fell) / (heddle - fell))
    for k, color in enumerate(("#F4EDE0", "#E2C9A4")):
        paths = [[(x, y, high) for y in (.92, heddle + .01, heddle, heddle - .01, fell)] for x in xs[k::2]]
        warp = S.tubes("warp", paths, .0052, M.plain(color, .7), sides=5)
        warp.shape_key_add(name="rest")
        up = warp.shape_key_add(name="up")
        for v, p in zip(warp.data.vertices, up.data):
            p.co.z = v.co.z + .20 * bend(v.co.y)
        up.slider_min = -1
        shaft = S.empty("shaft", (0, heddle + (k - .5) * .10, high))
        frame = I.face(shaft)
        S.annulus("heddle frame", S.rounded(2.44, .92, .04), S.rounded(2.30, .78, .03), .04, dark, frame, bevel=.006)
        S.many("wires", [S.block((.004, .78, .004), (x, 0, 0)) for x in xs[k::2]], steel, frame)
        sets.append((up, shaft))
    beam = S.empty("warp beam", (0, .98, high - .14))
    S.turned("warp roll", [(.14, -half - .06), (.14, half + .06)], M.plain("#EFE6D6", .8, grain=.3), beam, axis=(1, 0, 0))
    for s in (-1, 1):
        S.rod("flange", .24, -.02, .02, metal, beam, (s * (half + .10), 0, 0), (1, 0, 0))
    reed = S.empty("reed", (0, .1, high))
    rf = I.face(reed)
    S.many("dents", [S.block((.004, .56, .022), (x, 0, 0)) for x in np.linspace(-half - .02, half + .02, 74)], steel, rf)
    for y in (-.31, .31):
        S.box("reed bar", (2.44, .07, .07), M.cast(), rf, (0, y, 0), .012)
    S.box("reed line", (2.444, .012, .074), M.signal_orange(), rf, (0, .30, 0), .001)
    # cloth: from the fell over the breast roller and down
    repeat, r = .44, .13
    middle = (-1.06, high - r)
    path = [(fell - i * .02, high) for i in range(int((-middle[0] + fell) / .02) + 1)] + [(middle[0] - r * math.sin(a), middle[1] + r * math.cos(a)) for a in np.linspace(0, TAU * .30, 26)]
    path += [(path[-1][0] + .012 * k, path[-1][1] - .035 * k) for k in range(1, 14)]
    far = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(path, path[1:])])])
    points = [(x, y, z + .004) for y, z in path for x in np.linspace(-half, half, 40)]
    uv = [((x + half) / (2 * half), f) for f in far for x in np.linspace(-half, half, 40)]
    faces = [(i * 40 + j, i * 40 + j + 1, (i + 1) * 40 + j + 1, (i + 1) * 40 + j) for i in range(len(path) - 1) for j in range(39)]
    web = S.mesh("cloth", points, faces, cloth(repeat), uv=uv, angle=60)
    breast = S.empty("breast", (0, middle[0], middle[1]))
    S.rod("breast roller", r - .004, -half - .12, half + .12, M.rubber(), breast, axis=(1, 0, 0))
    lower = S.empty("cloth beam", (0, -.86, .74))
    S.rod("cloth beam", .20, -half, half, web.data.materials[0], lower, axis=(1, 0, 0))
    turns = []
    for y, z, teeth, way in ((middle[0], middle[1], 24, 1), (-.80, .905, 36, -1)):
        wheel = gear(teeth, .0088 * teeth, .06, M.brass(), I.face(None, (1.47, y, z), 0, 90), hub=.36)
        turns.append((wheel, teeth, way))
    shuttle = S.empty("shuttle", (0, -.12, high + .02))
    S.plate("boat", [(-.34, 0), (-.20, .055), (.20, .055), (.34, 0), (.20, -.055), (-.20, -.055)], .07, M.plain("#9A5B2C", .4, coat=.6), shuttle, bevel=.014)
    S.rod("bobbin", .032, -.13, .13, M.signal_orange(), shuttle, (0, 0, .03), (1, 0, 0))
    for s in (-1, 1):
        S.rod("tip", .012, .30, .38, steel, shuttle, axis=(s, 0, 0))
    # in front: a voice as a row of sprung bars, the word for what happens now, and three equal stacks of pay
    panel = S.empty("panel", (0, -1.80, z0))
    S.box("panel", (3.3, .46, .07), dark, panel, (0, 0, .035), .012, .05)
    bars = []
    S.box("voice well", (.98, .20, .03), M.void(), panel, (-1.08, -.02, .065), .004, .03)
    for k in range(19):
        bars.append(S.box("voice", (.030, .06, .30), M.lamp(f"voice {k}", M.ORANGE, .2), panel, (-1.08 + (k - 9) * .048, -.02, .1), .004))
    show = I.Flaps(("ORDER", "PRICE", "PAY"), .17, I.face(panel, (0, -.10, .20), 16), colors=[M.lamp("word", M.PORCELAIN, .75)] * 3)
    coins = []
    for a in range(3):
        x = .82 + a * .27
        S.ringed("tray", .085, .112, .06, .10, M.titanium("turned"), panel, (x, -.02, 0), sides=48)
        for b in range(4):
            coins.append((S.rod("coin", .078, 0, .026, M.copper(), panel, (x, -.02, 0), sides=48, c=.004), a, b))
    picks = 6

    def at(t):
        beat = t * picks
        k, f = int(beat) % 2, beat % 1
        shed = (1 - 2 * k) * hold(.0, .22, .80, 1.0, f)
        for (up, shaft), side in zip(sets, (1, -1)):
            up.value = shed * side * .8
            shaft.location.z = high + shed * side * .16
        reed.location.y = .16 - .56 * hold(.72, .86, .88, 1.0, f)
        cross = ease(.20, .70, f)
        shuttle.location.x = (1 - 2 * k) * (-1.62 + 3.24 * cross)
        S.show(shuttle, .16 < f < .74)
        moved = t * 3
        web.data.materials[0].node_tree.nodes["roll"].outputs[0].default_value = -moved
        breast.rotation_euler.x = lower.rotation_euler.x = 0
        beam.rotation_euler.x = TAU * t * 2
        for wheel, teeth, way in turns:
            wheel.rotation_euler.z = way * TAU * 72 * t / teeth + (math.pi / teeth if way < 0 else 0)
        loud = hold(.02, .08, .26, .34, t)
        for i, bar in enumerate(bars):
            v = .10 + loud * .9 * abs(math.sin(TAU * (6 * t + i * .11)) * math.sin(TAU * (4 * t + i * .23))) * (1 - abs(i - 9) / 14)
            bar.scale.z, bar.location.z = v, .075 + .15 * v
            M.glow(bar, .25 + 1.35 * loud * v)
        show.at(ease(.34, .42, t) + ease(.60, .68, t) + 2 * ease(.92, .995, t))
        for coin, a, b in coins:
            start = .66 + b * .045 + a * .012
            k = ease(start, start + .045, t)
            coin.location.z = .062 + b * .029 + .30 * (1 - k)
            S.show(coin, start + .004 < t < .955)
        eye.move(2.0 * wave(t), .8 * wave(t, 1, .25), 0)
    return at


# ---- Dropwise: three ways for a question to go, and the water each one takes -----------------------------

def fluid():
    material, n, end = M.blank("water")
    return M.finish(material, n, end, Base_Color=M.rgb("#9ADBE8"), Transmission_Weight=1.0, Roughness=.0, IOR=1.33, Emission_Color=M.rgb("#2F9DB4"), Emission_Strength=.10)


@film(CARD, 8, 10, 36, CUTS)
def dropwise(cut):
    theme, eye, light = I.stage(cut, -9, 8, 10.9, (0, -.1, 1.66), 62, stop=.28, focus=(0, -.5, 1.5), size=2.9, seed=41)
    I.plinth(4.3, 1.9, .24, "DROPWISE", at=(0, -.1, 0), size=.13)
    z0, copper, brass = .30, M.copper(), M.brass()
    S.box("back plate", (3.9, .08, 2.55), M.anodized(), None, (0, .55, z0 + 1.30), .014)
    S.annulus("back rim", S.rounded(3.98, 2.63, .06), S.rounded(3.86, 2.51, .04), .11, M.titanium("x"), I.face(None, (0, .55, z0 + 1.30)), bevel=.008)
    S.screws("back screws", [(x * 1.82, y * 1.15, .05) for x in (-1, 1) for y in (-1, 0, 1)], .035, M.steel(), M.void(), I.face(None, (0, .55, z0 + 1.30)))
    # the supply on top
    S.ringed("tank", .36, .375, 2.72, 3.22, M.pane(.93), None, (0, 0, 0), sides=96)
    S.rod("tank water", .355, 2.72, 3.06, fluid(), None, sides=96, c=.004)
    for z in (2.70, 3.24):
        S.ringed("tank ring", .30 if z > 3 else .02, .41, z - .03, z + .03, M.titanium("turned"), None)
    S.tubes("feed", [S.bend([(0, 0, 2.70), (0, 0, 2.38)], .05)], .050, copper, sides=20)
    S.turned("nut", [(.085, 2.52), (.085, 2.62)], brass, None, sides=6)
    block = S.box("router", (.62, .40, .34), M.titanium("x"), None, (0, 0, 2.24), .02, .05)
    S.box("router line", (.624, .404, .014), M.signal_orange(), None, (0, 0, 2.15), .001, .05)
    S.screws("router screws", [(x, y, .20) for x in (-.24, .24) for y in (-.11, .11)], .024, M.steel(), M.void(), I.face(None, (0, 0, 2.24)))
    ways = []
    for i, (x, words, count, drops) in enumerate(((-1.35, "CACHE", 45, 5), (0, "SMALL", 72, 8), (1.35, "LARGE", 83, 9))):
        if x:
            pipe = S.bend([(math.copysign(.30, x), 0, 2.24), (x, 0, 2.24), (x, 0, 1.98)], .16, 10)
            S.tubes("branch", [pipe], .042, copper, sides=20)
            S.turned("nut", [(.07, .30), (.07, .38)], brass, None, (0, 0, 2.24), (math.copysign(1, x), 0, 0), sides=6)
        else:
            S.tubes("branch", [[(0, 0, 2.08), (0, 0, 1.98)]], .042, copper, sides=20)
        S.turned("coupling", [(.075, 1.93), (.085, 1.95), (.085, 2.02), (.075, 2.04)], brass, None, (x, 0, 0))
        S.ringed("tube", .078, .088, 1.18, 1.96, M.pane(.93), None, (x, 0, 0), sides=64)
        S.ringed("tube ring", .070, .104, 1.15, 1.21, M.titanium("turned"), None, (x, 0, 0), sides=64)
        # the vessel that fills, with its scale
        S.ringed("vessel", .335, .352, .42, 1.12, M.pane(.93), None, (x, 0, 0), sides=128)
        S.rod("vessel foot", .39, z0 + .02, .43, M.titanium("turned"), None, (x, 0, 0), sides=96)
        S.ringed("vessel rim", .33, .372, 1.10, 1.13, M.titanium("turned"), None, (x, 0, 0), c=.006)
        S.many("scale", [S.block((.10 if k % 2 == 0 else .06, .006, .002), (0, .46 + k * .058, .353)) for k in range(11)], M.lamp("scale", M.PORCELAIN, .8), I.face(None, (x, 0, 0)))
        water = S.rod("vessel water", .332, 0, 1, fluid(), None, (x, 0, .432), sides=96, c=.0005)
        needle = I.gauge(.235, I.face(None, (x + (.44, .40, -.36)[i], .50, 1.62)), words=words, marks=("0", "50", "100"), warm=2)
        S.box("label", (.98, .10, .20), M.anodized(), None, (x, -.74, .40), .010)
        S.letters(f"{words} {count}", .115, M.plain("#F1F0EB", .5), I.face(None, (x, -.791, .360)), style="strong", deep=.004, track=.05)
        valve = S.empty("valve", (x if x else -.44, -.02 if x else -.0, 2.24 if x else 1.99))
        if x:
            wheel = I.face(valve, (0, -.12, 0))
        else:
            valve.location = (0, -.10, 1.99)
            wheel = I.face(valve, (0, -.06, 0))
        S.ringed("hand wheel", .115, .140, -.014, .014, M.signal_orange(), wheel, sides=72)
        for a, *_ in S.around(3, 1):
            S.box("spoke", (.24, .020, .014), M.steel(), wheel, (0, 0, 0), .003).rotation_euler.z = a
        S.rod("spindle", .022, -.10, .03, M.steel(), wheel, sides=32)
        lamp = I.lens_lamp(I.face(None, (x - .42, .50, 1.30)), r=.035)
        balls = [S.ball("drop", .058, fluid(), None, (x, 0, 1.9), 4) for _ in range(drops)]
        ways.append((x, count, drops, water, needle, wheel, lamp, balls))
    behind = lighting.softbox("glow behind", (0, .42, 1.2), (0, -2, 1.1), (3.4, 1.6), 24 if theme == "dark" else 8, "#EAF4F6", seen=False)

    def at(t):
        for i, (x, count, drops, water, needle, wheel, lamp, balls) in enumerate(ways):
            full = count / 100
            level = 0
            for k, ball in enumerate(balls):
                start = .06 + (k + .5 * (i == 1) + .25 * (i == 2)) * .66 / drops
                f = (t - start) / .13
                S.show(ball, 0 < f < 1)
                fall = f * f
                bottom = .44 + .62 * full * (k / drops)
                ball.location = (x, 0, 1.90 - (1.90 - bottom) * fall)
                ball.scale = (1 - .16 * min(f, 1), 1 - .16 * min(f, 1), 1 + .45 * max(min(f, 1), 0))
                level += ease(start + .125, start + .16, t)
            level *= (1 - ease(.88, .975, t)) / drops
            water.scale.z = max(.62 * full * level, .004)
            I.point(needle, full * level)
            wheel.rotation_euler.z = TAU * (ease(.02, .10, t) + ease(.80, .88, t)) * (1, -1, 1)[i]
            M.glow(lamp, 1.5 * hold(.06, .09, .80, .86, t))
        eye.move(2.2 * wave(t), .6 * wave(t, 1, .25), 0)
    return at


# ---- Sakshyam: a city, a scanner, and a person who decides -------------------------------------------------

@film(CARD, 9, 10, 36, CUTS)
def sakshyam(cut):
    theme, eye, light = I.stage(cut, -16, 27, 10.3, (0, -.40, .78), 62, stop=.28, focus=(0, -.7, .8), size=2.9, seed=52)
    dice = random.Random(17)
    I.plinth(4.3, 3.7, .30, "SAKSHYAM", at=(0, -.35, 0), size=.15)
    top, cell, nx, ny = .36, .52, 6, 4
    y0 = .28
    S.box("board", (nx * cell + .24, ny * cell + .24, .07), M.anodized(), None, (0, y0, top + .035), .012, .04)
    top += .07
    roads = [S.block((.012, ny * cell, .004), ((i - nx / 2) * cell, y0, top + .002)) for i in range(nx + 1)] + [S.block((nx * cell, .012, .004), (0, y0 + (j - ny / 2) * cell, top + .002)) for j in range(ny + 1)]
    S.many("streets", roads, M.lamp("streets", M.AMBER, .55))
    walls, lit = {k: [] for k in range(3)}, []
    chosen = (3, 1)
    for i in range(nx):
        for j in range(ny):
            cx, cy = (i - (nx - 1) / 2) * cell, y0 + (j - (ny - 1) / 2) * cell
            for a in range(3):
                for b in range(3):
                    if dice.random() < .10:
                        continue
                    w, d = dice.uniform(.085, .130), dice.uniform(.085, .130)
                    h = dice.uniform(.10, .30) * (1 + 1.5 * math.exp(-((i - 2.6) ** 2 + (j - 2.2) ** 2) / 2.4))
                    if (i, j) == chosen:
                        h *= .42
                    x, y = cx + (a - 1) * .148, cy + (b - 1) * .148
                    walls[dice.randrange(3)].append(S.block((w, d, h), (x, y, top + h / 2)))
                    for z in np.arange(.035, h - .02, .034):
                        for s in range(3):
                            if dice.random() < .52:
                                lit.append(S.block((.014, .003, .014), (x + (s - 1) * w * .30, y - d / 2 - .001, top + z)))
                            if dice.random() < .40:
                                lit.append(S.block((.003, .014, .014), (x - w / 2 - .001, y + (s - 1) * d * .30, top + z)))
    for k, color in enumerate(("#8D949C", "#5C636B", "#B9BFC6")):
        S.many("blocks", walls[k], M.metal(color, .38, "fine", .04), None, .004)
    S.many("windows", lit, M.lamp("windows", "#FFC98A", 1.35))
    # the area it noticed: a frame of light and three pins, one for each piece of evidence
    ax, ay = (chosen[0] - (nx - 1) / 2) * cell, y0 + (chosen[1] - (ny - 1) / 2) * cell
    zone = S.annulus("area", S.rounded(cell - .02, cell - .02, .02), S.rounded(cell - .07, cell - .07, .01), .012, M.lamp("area", M.AMBER, 0), None, (ax, ay, top + .008), 0)
    column = S.mesh("area light", [(ax + a * .22, ay + b * .22, top + c) for c in (.01, .62) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], M.veil("area light", M.AMBER, .8, .20), smooth=False)
    pins = []
    for k in range(3):
        pin = S.empty("pin", (ax + (k - 1) * .14, ay, top))
        S.rod("pin rod", .010, 0, .42, M.steel(), pin, sides=20)
        S.ball("pin head", .045, M.signal_orange(), pin, (0, 0, .45))
        pins.append(pin)
    # the scanner: a bridge on two rails
    wide, deep = nx * cell / 2 + .20, ny * cell / 2 + .20
    for s in (-1, 1):
        S.rod("rail", .026, -wide, wide, M.steel(), None, (0, y0 + s * deep, top + .10), (1, 0, 0))
        for x in (-wide, wide):
            S.box("rail end", (.10, .10, .22), M.titanium(), None, (x, y0 + s * deep, top + .06), .01)
    bridge = S.empty("bridge", (0, y0, top))
    for s in (-1, 1):
        S.box("shoe", (.24, .13, .12), M.cast(), bridge, (0, s * deep, .12), .016)
        S.box("leg", (.12, .07, .92), M.cast(), bridge, (0, s * deep, .60), .014)
    S.box("bridge beam", (.16, 2 * deep + .12, .13), M.dark_steel("y"), bridge, (0, 0, 1.08), .016)
    S.box("bridge line", (.164, 2 * deep + .124, .012), M.signal_orange(), bridge, (0, 0, 1.06), .001)
    head = S.empty("head", (0, 0, .98), bridge)
    S.box("optics", (.24, .34, .18), M.anodized(), head, (0, 0, .02), .016, .03)
    S.turned("lens", [(.09, -.12), (.10, -.10), (.10, -.06), (.07, -.06), (.07, -.11)], M.steel(), head, closed=True)
    eye_ = S.rod("lens light", .068, -.11, -.10, M.lamp("lens light", M.ORANGE, 1.4), head)
    fan = S.mesh("fan", [(0, -.03, .87), (0, .03, .87), (0, deep - .16, .01), (0, -deep + .16, .01)], [(0, 1, 2, 3)], M.veil("fan", M.ORANGE, 1.0, .30), bridge, smooth=False)
    stripe = S.box("stripe", (.014, 2 * deep - .32, .006), M.lamp("stripe", M.ORANGE, 0), bridge, (0, 0, .012), 0)
    # the console: three checks, and then a person
    desk = S.empty("desk", (0, -1.72, .36))
    S.box("desk", (3.6, .58, .16), M.dark_steel("x"), desk, (0, 0, .08), .02, .05)
    levers = []
    plate = S.empty("desk top", (0, 0, .16), desk)
    for k in range(3):
        x = -1.45 + k * .52
        levers.append((I.toggle(plate, (x, .02, 0), .20), I.lens_lamp(plate, (x + .20, .02, 0), .038, M.GREEN)))
    S.box("approval plate", (1.42, .44, .014), M.anodized(), plate, (.92, 0, .006), .003, .03)
    cap, lit_cap = I.button(plate, (.44, 0, .012), .135, M.ORANGE, .15)
    S.letters("HUMAN", .125, M.plain("#F1F0EB", .5), plate, (.70, .03, .0145), "strong", .004, .04, "start")
    S.letters("APPROVAL", .125, M.plain("#F1F0EB", .5), plate, (.70, -.12, .0145), "strong", .004, .04, "start")

    def at(t):
        x = route([(0, -wide + .22), (.05, -wide + .22), (.40, wide - .22), (.62, wide - .22), (.93, -wide + .22), (1, -wide + .22)], t)[0]
        bridge.location.x = x
        head.location.y = .55 * wave(t, 4) * hold(.04, .10, .34, .40, t)
        on = hold(.04, .07, .36, .40, t)
        M.heat(fan, on), M.glow(stripe, 1.6 * on), M.glow(eye_, .2 + 1.4 * on)
        found = hold(.28, .33, .90, .96, t)
        M.glow(zone, 1.5 * found * (1 if t > .60 else .75 + .25 * wave(t, 8)))
        M.heat(column, found)
        for k, pin in enumerate(pins):
            pin.location.z = top - .56 + .56 * hold(.40 + .03 * k, .45 + .03 * k, .90, .96, t)
        for k, (lever, lamp) in enumerate(levers):
            v = hold(.46 + .06 * k, .49 + .06 * k, .92, .97, t)
            I.flip(lever, v)
            M.glow(lamp, 1.5 * (v > .9))
        press = hold(.735, .76, .775, .80, t)
        cap.location.z = .07 - .035 * press
        wait = hold(.64, .67, .735, .75, t)
        M.glow(lit_cap, .12 + wait * (.55 + .45 * wave(t, 18)) + 1.5 * hold(.75, .77, .91, .96, t))
        eye.move(1.8 * wave(t), .7 * wave(t, 1, .25), 0)
    return at


# ---- Kavrix: a drone over a crowd that has no faces ----------------------------------------------------------

def drone(parent):
    """A small quadcopter. Returns its propellers and the gimbal."""
    carbon, dark, orange = M.carbon(40), M.anodized(), M.signal_orange()
    S.plate("deck", S.rounded(.62, .34, .10), .05, carbon, parent, (0, 0, 0), .008)
    S.plate("shell", S.rounded(.50, .26, .09), .12, M.cast(), parent, (0, 0, .08), .035, 4)
    S.box("shell line", (.504, .264, .010), orange, parent, (0, 0, .045), .001, .09)
    S.box("battery", (.26, .16, .05), dark, parent, (-.04, 0, .155), .012, .03)
    lights, props = [], []
    for a, x, y in S.around(4, .62, TAU / 8):
        arm = S.box("arm", (.52, .055, .035), carbon, parent, (x * .58, y * .58, .01), .008)
        arm.rotation_euler.z = a
        S.turned("motor", [(.055, -.03), (.065, -.02), (.065, .055), (.05, .07), (.02, .075)], M.titanium("turned"), parent, (x, y, .02), sides=40)
        S.ringed("motor ring", .0655, .069, .03, .042, orange, parent, (x, y, .02), c=.001, sides=40)
        prop = S.empty("propeller", (x, y, .105), parent)
        for s in (0, math.pi):
            blade = S.plate("blade", [(.02, -.012), (.12, -.032), (.27, -.018), (.285, 0), (.27, .010), (.10, .016), (.02, .012)], .006, M.plain("#1A1C20", .35, coat=.4), prop, bevel=.001)
            blade.rotation_euler = (.16, 0, s)
        S.rod("spinner", .018, -.01, .025, M.steel(), prop, sides=24)
        S.ringed("sweep", .05, .285, -.001, .001, M.veil(f"sweep {a:.1f}", "#8D949C", .35, .16), prop, sides=64)
        lights.append(S.ball("light", .013, M.lamp("drone light", M.ORANGE if y < 0 else M.PORCELAIN, 1.5), parent, (x, y, -.022)))
        props.append(prop)
    for s in (-1, 1):
        S.tubes("skid", [S.bend([(-.20, s * .12, -.03), (-.23, s * .20, -.21), (.23, s * .20, -.21), (.20, s * .12, -.03)], .04)], .010, dark, parent, sides=12)
    yaw = S.empty("gimbal", (.0, 0, -.05), parent)
    S.rod("gimbal plate", .075, -.02, .02, M.steel(), yaw)
    for s in (-1, 1):
        S.box("gimbal arm", (.028, .018, .13), M.titanium(), yaw, (s * .085, 0, -.075), .004)
    S.box("gimbal bridge", (.19, .03, .02), M.titanium(), yaw, (0, 0, -.022), .004)
    pitch = S.empty("camera", (0, 0, -.12), yaw)
    S.ball("camera body", .066, dark, pitch, detail=4)
    S.turned("camera lens", [(.034, .048), (.044, .052), (.044, .078), (.036, .084), (.030, .078)], M.steel(), pitch, closed=True, sides=48, axis=(0, 0, -1))
    S.rod("camera glass", .033, .060, .068, M.plain("#1B0B06", .05, coat=1), pitch, axis=(0, 0, -1))
    return props, yaw, pitch


@film(CARD, 8, 10, 36, CUTS)
def kavrix(cut):
    theme, eye, light = I.stage(cut, 13, 27, 10.4, (0, -.15, 1.10), 62, stop=.28, focus=(0, -.4, 1.0), size=2.9, seed=63)
    I.plinth(4.2, 3.2, .24, "KAVRIX", at=(0, -.15, 0), size=.13)
    top, nx, ny, w, d = .30, 30, 20, 3.3, 2.2
    S.box("ground", (w + .16, d + .16, .06), M.anodized(), None, (0, .12, top + .03), .012, .04)
    top += .06
    # the floor glows with how many people stand on each square
    points, faces, tiles = [], [], []
    for j in range(ny):
        for i in range(nx):
            x, y, s = (i + .5) / nx * w - w / 2, (j + .5) / ny * d - d / 2 + .12, .046
            faces.append(tuple(len(points) + k for k in range(4)))
            points += [(x - s, y - s, top + .002), (x + s, y - s, top + .002), (x + s, y + s, top + .002), (x - s, y + s, top + .002)]
            tiles.append((x, y))
    material, n, end = M.blank("density")
    heat = n("ShaderNodeAttribute", attribute_name="strand", out=2)
    M.finish(material, n, end, Base_Color=M.rgb("#14171B"), Roughness=.4, Emission_Color=n.ramp(heat, (.0, M.rgb("#23272D")), (.30, M.rgb("#4A3A22")), (.55, M.rgb("#FFAC44")), (.95, M.rgb("#FF4210"))), Emission_Strength=n.ramp(heat, (.0, .12), (.55, .95), (1.0, 1.55)))
    floor = S.mesh("density", points, faces, material, strand=[0] * len(points), smooth=False)
    tiles = np.array(tiles)
    # barriers with one narrow gate
    for y0, y1 in ((-.98, -.16), (.40, 1.22)):
        S.box("barrier", (.035, y1 - y0, .10), M.titanium("y"), None, (.62, (y0 + y1) / 2, top + .09), .006)
        S.many("barrier feet", [S.block((.12, .02, .05), (.62, y0 + .06 + k * .2, top + .025)) for k in range(int((y1 - y0) / .2) + 1)], M.dark_steel(), None, .003)
    # people: pegs with round heads and nothing on them
    dice = np.random.default_rng(12)
    body = [S.turned("body", [(.030, 0), (.034, .01), (.030, .055), (.018, .080), (.010, .086)], M.plain(c, .5), None, (0, 0, -9), sides=20) for c in ("#D9DDE2", "#8D949C", "#5A616A")]
    skull = S.ball("head", .019, M.plain("#F1EDE6", .5), None, (0, 0, -9), 3)
    folk, count = [], 190
    for i in range(count):
        lane = (dice.random() + dice.random() + dice.random()) / 3 - .5
        me = S.empty("person")
        S.copy(body[i % 3], (0, 0, 0), me)
        S.copy(skull, (0, 0, .102), me)
        folk.append((me, i / count, lane, dice.random()))

    def walk(p, lane, own):
        """They come from the left, squeeze through the gate and spread out again."""
        x = -1.62 + 3.24 * p
        squeeze = 1 - .86 * math.exp(-((x - .60) / .34) ** 2)
        return x, .12 + lane * 2.6 * squeeze + .02 * math.sin(TAU * (own + p * 6))

    flyer = S.empty("drone", (0, 0, 2.25))
    flyer.scale = (1.35,) * 3
    props, yaw, pitch = drone(flyer)
    cone = S.mesh("view", [(.0, 0, 0), *[(.62 * a, .46 * b, -1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1)], M.veil("view", "#FFB070", .55, .055 if theme == "dark" else .16), None, smooth=False)
    M.heat(cone, 1)
    frame = S.annulus("seen", S.rounded(1.24, .92, .02), S.rounded(1.21, .89, .012), .006, M.lamp("seen", M.ORANGE, 1.4), None, bevel=0)
    # the risk, and what a face looks like to it
    desk = S.empty("desk", (0, -1.42, .30))
    needle = I.gauge(.30, I.face(desk, (1.40, .06, .32), 24), words="RISK", marks=("0", "50", "100"))
    S.box("gauge foot", (.34, .20, .10), M.titanium(), desk, (1.40, .10, .04), .012)
    shot = I.face(desk, (-1.36, .06, .31), 24)
    S.plate("picture frame", S.rounded(.60, .60, .05), .06, M.titanium(), shot, (0, 0, -.02), .010)
    S.plate("picture", S.rounded(.53, .53, .02), .01, M.void(), shot, (0, 0, .012), 0)
    S.box("picture foot", (.34, .20, .10), M.titanium(), desk, (-1.36, .10, .04), .012)
    squares = [[] for _ in range(4)]
    for i in range(13):
        for j in range(13):
            x, y = (i - 6) * .039, (j - 6) * .039
            head, chest = math.hypot(x / .115, (y - .07) / .140) < 1, math.hypot(x / .215, (y + .26) / .150) < 1
            squares[int(dice.integers(1, 4)) if head else 1 if chest else 0].append(S.block((.037, .037, .004), (x, y, .020)))
    for tone, color in enumerate(("#1A1D22", "#6D5A4B", "#A88A70", "#D6B697")):
        S.many("pixels", squares[tone], M.lamp(f"pixels {tone}", color, .85), shot)

    def at(t):
        spots = np.empty((count, 2))
        for i, (me, start, lane, own) in enumerate(folk):
            p = (start + t) % 1
            x, y = walk(p, lane, own)
            spots[i] = x, y
            small = min(p / .04, (1 - p) / .04, 1)
            me.location, me.scale = (x, y, top + .004 + .006 * abs(math.sin(TAU * (6 * t + own)))), (1.15 * max(small, .001),) * 3
        near = np.exp(-(((tiles[:, None] - spots[None]) / .13) ** 2).sum(2)).sum(1)
        level = np.clip((near - .3) / 3.6, 0, 1)
        floor.data.attributes["strand"].data.foreach_set("value", np.repeat(level, 4).astype(np.float32))
        floor.data.update()
        at_ = (.30 * wave(t, 1, .1) + .30, .12 + .14 * wave(t, 2), 2.30 + .035 * wave(t, 2, .2))
        flyer.location = at_
        flyer.rotation_euler = (.05 * wave(t, 2, .25), .07 * wave(t, 1, .35), .10 * wave(t, 1, .6) + math.pi)
        for k, prop in enumerate(props):
            prop.rotation_euler.z = TAU * (43 * t * (1 if k % 2 else -1) + k * .17)
        yaw.rotation_euler.z, pitch.rotation_euler = -flyer.rotation_euler.z, (.12 * wave(t), .12 * wave(t, 1, .3), 0)
        low = at_[2] - .22
        cone.location, cone.scale = (at_[0], at_[1], low), (1, 1, low - top - .01)
        frame.location = (at_[0], at_[1], top + .012)
        I.point(needle, .74 + .07 * wave(t, 2) + .02 * wave(t, 5))
        eye.move(2.0 * wave(t), .7 * wave(t, 1, .25), 0)
    return at

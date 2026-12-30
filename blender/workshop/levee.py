"""LEVee: a coast under glass with a storm coming in, and three gates between the forecast and the money."""
import math
import random

import instruments as I
import lighting
import materials as M
import numpy as np
import shapes as S
from animation import ease, film, hold, wave
from gears import gear

TAU = math.tau
W, D, BASE = 4.4, 2.5, .52  # the chamber, and how high its floor lies


def shore(x):
    """Where the sea ends, for each x."""
    return -.10 + .16 * math.sin(x * 1.7 + .6) + .07 * math.sin(x * 4.3)


def land(x, y):
    """The height of the ground: a beach, then low hills towards the front."""
    d = shore(x) - y  # how far inland
    return max(-.22, min(d * .42, .10) + .05 * max(d - .35, 0) * (1 + math.sin(x * 2.3 + 1.1) * .8)) if d > -.6 else -.22


def grid(w, d, nx, ny, high):
    points = [(-w / 2 + w * i / nx, -d / 2 + d * j / ny, 0) for j in range(ny + 1) for i in range(nx + 1)]
    return [(x, y, high(x, y)) for x, y, _ in points], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]


def house(x, y, z, size, turn, dice):
    """(walls, roof) of a small coastal house."""
    w, d, h = size, size * dice.uniform(.7, 1.0), size * dice.uniform(.6, 1.0)
    c, s = math.cos(turn), math.sin(turn)
    spot = lambda a, b, e: (x + a * c - b * s, y + a * s + b * c, z + e)
    r = .58
    roof = [spot(-w * r, -d * r, h), spot(w * r, -d * r, h), spot(w * r, d * r, h), spot(-w * r, d * r, h), spot(-w * r, 0, h + size * .42), spot(w * r, 0, h + size * .42)]
    return S.block((w, d, h + .05), (x, y, z + h / 2 - .025), turn), (roof, [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (3, 2, 1, 0)]), S.block((w * .20, .004, h * .30), spot(0, -d / 2 - .002, h * .50), turn)


def storm(count=1500, seed=5):
    """A hurricane made of cotton: two arms that wind round a clear eye. In x and y, about the origin."""
    dice = np.random.default_rng(seed)
    out = []
    for i in range(count):
        arm, k = i % 2, dice.random() ** .72
        a = arm * math.pi + k * 4.4 + dice.normal(0, .17 + .08 * k)
        r = .17 + .95 * k + dice.normal(0, .03)
        size = (.030 + .060 * dice.random()) * (1.15 - .55 * k)
        out.append((r * math.cos(a), r * math.sin(a), .20 * (1 - k) ** 1.6 + dice.normal(0, .018), size))
    return out


def cotton(spots, material, parent):
    """Many small balls as one mesh."""
    import bmesh
    import bpy
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=2, radius=1)
    unit, faces = np.array([v.co[:] for v in b.verts]), np.array([[v.index for v in f.verts] for f in b.faces])
    b.free()
    spots = np.array(spots)
    points = (unit[None] * spots[:, None, 3:] * (1, 1, .8) + spots[:, None, :3]).reshape(-1, 3)
    every = (faces[None] + np.arange(len(spots))[:, None, None] * len(unit)).reshape(-1, 3)
    return S.mesh("cotton", points, every, material, parent, angle=0)


def water(theme):
    material, n, end = M.blank("sea")
    place = n("ShaderNodeTexCoord", out=3)
    move = n("ShaderNodeMapping", named={"Vector": place})
    move.node.name = "swell"
    big = n("ShaderNodeTexNoise", named={"Vector": move, "Scale": 6.0, "Detail": 5.0, "Roughness": .6})
    return M.finish(material, n, end, (big, .5, .05), Base_Color=M.rgb("#0B3A44" if theme == "dark" else "#1B6673"), Roughness=.09, Specular_IOR_Level=.7, Coat_Weight=.5)


@film((840, 560), 10, 10, 36, ("dark", "light"))
def levee(cut):
    theme, eye, light = I.stage(cut, -12, 27, 11.6, (.05, -.30, .92), 62, stop=.25, focus=(0, -.9, .9), size=3.0, seed=12)
    I.plinth(5.0, 3.4, .34, "LEVEE", at=(0, -.35, 0), size=.17)
    dice = random.Random(8)
    room = S.empty("chamber", (0, .10, BASE))
    # the coast
    S.box("chamber floor", (W + .12, D + .12, .14), M.anodized(), room, (0, 0, -.06), .02, .08)
    ground = S.mesh("ground", *grid(W, D, 180, 100, lambda x, y: land(x, y) + .20 + .012 * math.sin(x * 13 + y * 9) * math.sin(y * 17)), M.plain("#7E8A6A" if theme == "light" else "#59634B", .85, grain=.4), room)
    sand = S.mesh("sand", *grid(W, D, 180, 100, lambda x, y: (.206 + land(x, y) + .010 * math.sin(x * 9)) if -.42 < y - shore(x) < .2 else -.02), M.plain("#C9B48A", .9, grain=.4), room)
    sea = S.mesh("sea", *grid(W, D, 2, 2, lambda x, y: .185), water(theme), room)
    walls, roofs, panes, trees = [], [], [], []
    for _ in range(420):
        x, y = dice.uniform(-W / 2 + .15, W / 2 - .15), dice.uniform(-D / 2 + .12, -.18)
        z = land(x, y) + .20
        if shore(x) - y < .24 or any(math.hypot(x - a, y - b) < .165 for a, b, *_ in trees):
            continue
        trees.append((x, y, z))
        if len(trees) > 84:
            break
    for k, (x, y, z) in enumerate(trees):
        a, b, c = house(x, y, z, dice.uniform(.075, .135), dice.uniform(-.6, .6), dice)
        walls.append(a), roofs.append(b), panes.append(c)
    S.many("walls", walls, M.plain("#E8E4DA", .6), room, .002)
    S.many("roofs", roofs, M.plain("#8C4A32", .7), room)
    lit = S.many("windows", panes, M.lamp("windows", "#FFC98A", 1.2), room)
    S.many("pier", [S.block((.05, .012, .012), (.9, -.05 + k * .05, .235)) for k in range(12)] + [S.block((.010, .010, .12), (.9 + s * .02, k * .13, .19)) for k in range(4) for s in (-1, 1)], M.plain("#6B5541", .8), room)
    lines = [S.sweep([(x, shore(x) + .06 + k * .07, .188) for x in np.linspace(-W / 2, W / 2, 90)], .004 - .001 * k, 6)[:2] for k in range(3)]
    foam = S.many("foam", lines, M.plain("#E9F2F2", .7), room)
    cloud = S.empty("cloud", (0, .55, .80), room)
    cotton(storm(), M.plain("#B9BEC4", .95), cloud)
    # glass round it, held by a frame
    for x, y, w, turn in ((0, -D / 2, W, 0), (0, D / 2, W, 0), (-W / 2, 0, D, 1), (W / 2, 0, D, 1)):
        S.box("wall", (.02, w, 1.30) if turn else (w, .02, 1.30), M.pane(.95, .01), room, (x, y, .66), 0)
    metal = M.titanium()
    for x in (-1, 1):
        for y in (-1, 1):
            S.box("post", (.07, .07, 1.36), metal, room, (x * W / 2, y * D / 2, .66), .012)
    for z in (1.33,):
        for y in (-1, 1):
            S.box("beam", (W + .07, .07, .06), metal, room, (0, y * D / 2, z), .012)
        for x in (-1, 1):
            S.box("beam", (.07, D + .07, .06), metal, room, (x * W / 2, 0, z), .012)
    # the instruments on the roof: a radar and a wind gauge
    mast = S.empty("mast", (-1.55, D / 2 - .2, 1.36), room)
    S.box("roof plate", (.62, .5, .05), M.anodized(), mast, (0, 0, .02), .01, .05)
    S.turned("radar foot", [(.14, .04), (.12, .12), (.06, .16), (.06, .34), (.09, .36)], M.cast(), mast)
    radar = S.empty("radar", (0, 0, .42), mast)
    dish = S.empty("dish", parent=radar)
    dish.rotation_euler = (math.radians(72), 0, 0)
    S.turned("bowl", [(.02, 0), (.12, .018), (.22, .055), (.30, .11), (.31, .11), (.23, .04), (.12, 0), (.02, -.02)], M.platinum(), dish, closed=True)
    S.rod("horn", .012, 0, .20, M.steel(), dish)
    S.ball("horn tip", .024, M.lamp("horn", M.ORANGE, 1.4), dish, (0, 0, .20))
    S.box("radar motor", (.16, .12, .10), M.anodized(), radar, (0, .05, -.02), .01)
    vane = S.empty("vane", (1.7, D / 2 - .2, 1.36), room)
    S.rod("vane mast", .016, 0, .42, M.steel(), vane)
    cups = S.empty("cups", (0, 0, .42), vane)
    for a, x, y in S.around(3, .15):
        S.rod("cup arm", .006, 0, .15, M.steel(), cups, (0, 0, 0), (math.cos(a), math.sin(a), 0), sides=16)
        S.ball("cup", .040, M.signal_orange() if a == 0 else M.platinum(), cups, (x, y, 0))
    # three gates in front, and the paths that lead through them to the people who help
    gates, z0 = [], .415
    xs = (-1.45, -.35, .75)
    for i, x in enumerate(xs):
        g = S.empty("gate", (x, -1.62, z0), None)
        S.box("gate foot", (.52, .40, .05), M.anodized(), g, (0, 0, .02), .01, .04)
        for s in (-1, 1):
            S.box("gate post", (.07, .16, .42), M.titanium("z"), g, (s * .20, 0, .23), .012)
        S.box("gate head", (.50, .20, .11), M.dark_steel("x"), g, (0, 0, .46), .014, .03)
        S.letters(str(i + 1), .085, M.lamp("gate number", M.PORCELAIN, .9), I.face(g, (.17, -.101, .43)), style="monob", deep=.003)
        leaf = S.empty("leaf", (0, 0, .21), g)
        S.box("gate leaf", (.33, .035, .30), M.signal_orange(), leaf, (0, 0, 0), .008)
        S.many("gate ribs", [S.block((.33, .02, .022), (0, -.024, -.09 + k * .09)) for k in range(3)], M.dark_steel(), leaf, .003)
        wheel = gear(16, .062, .03, M.brass(), I.face(g, (-.04, -.118, .46)), hub=.4)
        S.ringed("lamp collar", .030, .046, 0, .02, M.steel(), I.face(g, (-.16, -.10, .46)), sides=32)
        wait_ = S.rod("wait lamp", .029, 0, .024, M.lamp(f"wait {i}", M.AMBER, .9), I.face(g, (-.16, -.10, .46)), sides=32)
        done = S.rod("done lamp", .029, 0, .025, M.lamp(f"done {i}", M.GREEN, 0), I.face(g, (-.16, -.10, .46)), sides=32)
        gates.append((leaf, wheel, wait_, done))
    y0, z1 = -1.62, z0 + .012
    way = [(-2.22, y0, z1), (-1.45, y0, z1), (-.35, y0, z1), (.75, y0, z1), (1.30, y0, z1)]
    steps = (.30, .44, .58, .72)
    for i in range(4):
        S.tubes("path", [S.dense([way[i], way[i + 1]])], .020, M.pulse(f"path {i}", M.ORANGE, .06, 1.5, stay=.90), when=[(steps[i] - (.0 if i else .06), .06)])
    ends = [(2.12, y0 + d, z1) for d in (-.36, .0, .36)]
    S.tubes("branches", [S.dense(S.bend([way[4], (1.55, y0, z1), (1.72, e[1], z1), e], .08)) for e in ends], .016, M.pulse("branches", M.ORANGE, .06, 1.5, stay=.90), when=[(.745, .07)] * 3)
    homes = []
    for i, (x, y, z) in enumerate(ends):  # relief organisations
        S.box("depot", (.24, .22, .17), M.platinum(), None, (x + .10, y, z + .08), .012, .02)
        S.box("depot roof", (.27, .25, .03), M.anodized(), None, (x + .10, y, z + .18), .006, .02)
        homes.append(S.box("depot light", (.10, .008, .07), M.lamp(f"depot {i}", M.ORANGE, 0), None, (x + .10, y - .113, z + .075), 0))
    flash = lighting.softbox("storm light", (0, .7, 2.5), (0, .6, 1.0), (1.4, 1.0), 14 if theme == "dark" else 6, "#DCE8F4", seen=False)
    inside = lighting.softbox("chamber light", (0, -.4, 1.80), (0, -.3, .7), (3.6, 1.4), 20 if theme == "dark" else 14, "#FFE8CF", seen=False)

    def at(t):
        M.tell(t)
        near = hold(.06, .66, .90, 1.0, t)
        cloud.location = (1.05 - 1.35 * near, .62 - .22 * near, .84)
        cloud.rotation_euler.z = TAU * t  # two arms, so half a turn would do, but this is the speed that looks right
        sea.data.materials[0].node_tree.nodes["swell"].inputs["Location"].default_value = (.18 * wave(t), .18 * wave(t, 1, .25), .10 * wave(t, 2))
        for i, (leaf, wheel, wait_, done) in enumerate(gates):
            k = hold(steps[i], steps[i] + .07, .92, .985, t)
            leaf.location.z = .21 + .22 * k
            wheel.rotation_euler.z = -k * TAU * 14 / 16
            M.glow(done, 1.5 * hold(steps[i] + .05, steps[i] + .08, .90, .93, t))
            M.glow(wait_, .9)
            S.show(done, steps[i] + .05 < t < .93)
        for i, home in enumerate(homes):
            M.glow(home, 1.6 * hold(.80, .84, .90, .97, t))
        radar.rotation_euler.z, cups.rotation_euler.z = TAU * 2 * t, TAU * 5 * t
        eye.move(2.0 * wave(t), .7 * wave(t, 1, .2), 0)
    return at

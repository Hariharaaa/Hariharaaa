"""The room round the machines: the bench, trays of parts, a tool stand, displays, and the hall behind, out of focus."""
import math
import random

import materials as M
import shapes as S
from gears import gear


def bench(theme="dark", wide=22, deep=9, front=-3.4):
    """The assembly table. Its front edge is chamfered and has a strip of light under it."""
    color, rough = ("#43454A", .30) if theme == "dark" else ("#C4C8CD", .34)
    top = S.box("bench", (wide, deep, .16), M.bench(color, rough=rough), None, (0, front + deep / 2, -.08), .02)
    S.box("bench body", (wide - .1, deep - .1, 1.2), M.anodized() if theme == "dark" else M.porcelain(), None, (0, front + deep / 2 + .03, -.78), .02)
    return top


def tray(at, turn=0.0, seed=1, size=(1.5, 1.0), parent=None):
    """A machined tray with a soft lining and the parts that wait their turn: gears, bearings, rings and pins in rows."""
    dice, holder = random.Random(seed), S.empty("tray", at, parent)
    holder.rotation_euler.z = turn
    w, d = size
    S.box("tray", (w, d, .05), M.anodized(), holder, (0, 0, .025), .012, .06)
    S.annulus("tray rim", S.rounded(w, d, .06), S.rounded(w - .07, d - .07, .04), .10, M.titanium("x"), holder, (0, 0, .07), .008)
    S.box("lining", (w - .08, d - .08, .02), M.plain("#141518", .9, grain=.3), holder, (0, 0, .058), 0)
    cols, rows = max(int(w / .36), 1), max(int(d / .34), 1)
    for i in range(cols):
        for j in range(rows):
            x, y = (i - (cols - 1) / 2) * w / cols * .94, (j - (rows - 1) / 2) * d / rows * .92
            kind = dice.randrange(5)
            if kind == 0:
                gear(18, .12, .05, M.brass(), holder, (x, y, .105)).rotation_euler.z = dice.random()
            elif kind == 1:
                S.ringed("bearing", .06, .125, .068, .13, M.steel(), holder, (x, y, 0))
                S.ringed("bearing seal", .078, .108, .070, .134, M.plain("#0E1013", .5), holder, (x, y, 0))
            elif kind == 2:
                S.ringed("spacer", .085, .115, .068, .11, M.titanium("turned"), holder, (x, y, 0))
            elif kind == 3:
                for k in range(3):
                    S.rod("dowel", .022, -.09, .09, M.steel(), holder, (x + (k - 1) * .075, y, .092), (0, 1, 0), sides=20)
            else:
                S.screws("tray screws", [(x + a, y + b, .068) for a in (-.07, .07) for b in (-.06, .06)], .040, M.steel(), M.void(), holder, 1.1)
    return holder


def tool_stand(at, turn=0.0, parent=None):
    """Screwdrivers and gauges standing in a block."""
    holder = S.empty("stand", at, parent)
    holder.rotation_euler.z = turn
    S.box("stand", (1.15, .34, .30), M.titanium("x"), holder, (0, 0, .15), .014, .04)
    S.box("stand line", (1.16, .345, .014), M.signal_orange(), holder, (0, 0, .235), .002, .04)
    for i in range(6):
        x, long = (i - 2.5) * .175, .42 + .07 * math.sin(i * 2.1)
        S.rod("shank", .018, .25, .30 + long * .5, M.steel(), holder, (x, 0, 0), sides=20)
        S.turned("handle", [(.030, 0), (.045, .02), (.045, long * .55), (.036, long * .62), (.045, long * .70), (.045, long), (.034, long + .03)], M.rubber() if i % 2 else M.anodized(), holder, (x, 0, .30 + long * .25), sides=24)
        S.ringed("handle ring", .044, .048, 0, .02, M.signal_orange() if i in (1, 4) else M.titanium(), holder, (x, 0, .30 + long * .45), c=.002, sides=24)
    return holder


def display(at, turn, size, file=None, parent=None, tilt=8):
    """A small bench display on a stalk."""
    holder = S.empty("display", at, parent)
    holder.rotation_euler.z = turn
    w, h = size
    S.rod("stalk", .03, 0, .42, M.titanium(), holder, sides=24)
    S.rod("stalk foot", .17, 0, .03, M.anodized(), holder)
    head = S.empty("head", (0, 0, .42 + h / 2), holder)
    head.rotation_euler.x = math.radians(90 - tilt)
    S.plate("display body", S.rounded(w + .06, h + .06, .04), .05, M.anodized(), head, bevel=.008)
    if file:
        a, b = w / 2, h / 2
        S.mesh("glass", [(-a, -b, .0265), (a, -b, .0265), (a, b, .0265), (-a, b, .0265)], [(0, 1, 2, 3)], M.screen(f"screen {file}", file), head, uv=[(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False)
    return holder


def cabinet(at, theme, lit, w=3.3, h=3.5):
    """A closed machine tool with a window. Something glows inside."""
    dark = theme == "dark"
    holder = S.empty("cabinet", at)
    S.box("cabinet", (w, 1.7, h), M.dark_steel() if dark else M.porcelain(), holder, (0, 0, h / 2), .06, .12)
    S.box("window frame", (w * .62, .06, h * .46), M.anodized(), holder, (-w * .10, -.86, h * .58), .03)
    glow_ = S.box("window", (w * .56, .02, h * .40), M.lamp(f"window {at}", "#FFD7A6" if lit > .2 else "#BFD2E6", lit), holder, (-w * .10, -.90, h * .58), 0)
    S.box("spindle", (.30, .03, .55), M.void(), holder, (-w * .10, -.92, h * .66), 0)
    S.box("work", (.9, .03, .22), M.void(), holder, (-w * .10, -.92, h * .43), 0)
    S.box("panel", (w * .16, .05, h * .30), M.anodized(), holder, (w * .36, -.87, h * .60), .02)
    for k in range(3):
        S.box("panel lamp", (.07, .02, .07), M.lamp(f"panel {at} {k}", (M.ORANGE, M.PORCELAIN, M.AMBER)[k], .9), holder, (w * .36, -.90, h * (.52 + .06 * k)), 0)
    S.box("plinth", (w * .96, 1.6, .16), M.void(), holder, (0, 0, .02), 0)
    return glow_


def hall(theme="dark", far=8.0, seed=4, lamps=1.0, robots=True):
    """What stands behind the bench: machine tools, racks with parts, two more robots and rows of lamps. The lens blurs it. Returns the rows of lamps."""
    dice, dark = random.Random(seed), theme == "dark"
    wall, frame = (M.plain("#0D1013", .55), M.anodized()) if dark else (M.plain("#D4D7DB", .6), M.titanium())
    S.box("wall", (60, .2, 18), wall, None, (0, far + 5, 5), 0)
    S.many("ribs", [S.block((.10, .3, 18), (x * 1.5, far + 4.9, 5)) for x in range(-20, 21)], frame)
    for x, lit in ((-7.6, .03), (.2, .26), (3.9, .03), (7.6, .30)):
        cabinet((x, far + 1.6, -1.1), theme, lit * lamps)
    for k in range(46):  # pilot lamps all over the place. Out of focus they are soft discs
        S.box("pilot", (.05, .02, .05), M.lamp(f"pilot {k}", dice.choice((M.AMBER, M.PORCELAIN, M.AMBER, M.ORANGE)), dice.uniform(.5, 1.6) * lamps), None, (dice.uniform(-13, 13), far + dice.uniform(-.2, .3), dice.uniform(-.6, 5.6)), 0)
    for x in (-11.5, -3.9, 10.6):  # racks
        for z in (-.9, .5, 1.9, 3.3):
            S.box("shelf", (2.7, 1.0, .06), frame, None, (x, far + 1.4, z), 0)
            for k in range(5):
                w, h = dice.uniform(.25, .5), dice.uniform(.3, .95)
                if dice.random() < .4:
                    S.rod("part", w * .5, 0, h, dice.choice((M.titanium(), M.steel(), M.dark_steel())), None, (x - 1.0 + k * .5, far + 1.3, z + .03), sides=32)
                else:
                    S.box("part", (w, .6, h), dice.choice((M.dark_steel(), M.anodized(), M.titanium())), None, (x - 1.0 + k * .5, far + 1.3, z + .03 + h / 2), .02)
        for s in (-1.35, 1.35):
            S.box("post", (.09, .09, 6.6), frame, None, (x + s, far + .95, 1.6), 0)
    if robots:
        from robotic_arm import Arm
        for x, pose in ((-5.6, (-40, -22, 92, 0, 60, 0)), (5.2, (200 - 360, -10, 74, 0, 70, 0))):
            S.rod("robot stand", .5, -1.2, 0, M.anodized(), None, (x, far - 1.2, 0))
            Arm((x, far - 1.2, 0), 0, "gripper").pose(pose)
    import lighting
    for x in (-9, -2, 5, 12):  # light that climbs the wall
        lighting.softbox("wash", (x, far + 3.6, -1.2), (x, far + 4.9, 6), (3.5, .3), (1500 if dark else 420) * lamps, "#FFC890" if dark else "#FFFFFF", 120, seen=False)
    lighting.softbox("hall light", (0, far - 4, 7), (0, far + 1, 1), (14, 1.2), (1500 if dark else 900) * lamps, "#EDEBE8", seen=False)
    rows = []
    for k in range(4):
        y = 3.4 + k * 2.3
        S.box("lamp body", (8.6, .30, .10), M.anodized(), None, (.6, y, 5.36), 0)
        rows.append(S.box("lamp", (8.4, .16, .05), M.lamp(f"row {k}", "#FFF1DF", 1.3 * lamps), None, (.6, y, 5.29), 0))
    return rows

"""The rest of the workshop: the badge station, the test console, the archive, the computer that comes apart, and the parts of the CNC machine."""
import math
import random

import instruments as I
import lighting
import materials as M
import numpy as np
import shapes as S
from animation import ease, film, hold, route, wave
from gears import gear

TAU, CUTS = math.tau, ("dark", "light")
WHITE = "#F1F0EB"


@film((800, 760), 8, 10, 40, CUTS)
def ident(cut):
    """The badge on the wall of the workshop: an engraved plate that is checked by a line of light."""
    theme, eye, light = I.stage(cut, -11, 7, 7.5, (.02, -.2, 1.60), 62, stop=.24, focus=(0, -.5, 1.6), size=2.4, seed=140)
    I.plinth(3.1, 1.9, .24, None, at=(0, -.1, 0))
    z = 1.72
    frame = I.face(None, (0, .0, z), 6)
    S.plate("backing", S.rounded(2.86, 2.50, .14), .16, M.anodized(), frame, (0, 0, -.10), .02)
    S.annulus("border", S.rounded(2.98, 2.62, .18), S.rounded(2.74, 2.38, .10), .24, M.titanium("x"), frame, (0, 0, -.06), .02)
    S.screws("border screws", [(x * 1.36, y * 1.18, .058) for x in (-1, 1) for y in (-1, 1)], .045, M.steel(), M.void(), frame)
    # three gears run in a window above the plate
    S.box("gear well", (2.56, .74, .02), M.void(), frame, (0, .76, -.02), 0)
    train, x, sign, phase = [], -1.125, 1, 0  # 30 teeth pass in every gear, so all of them are back where they were
    for k, teeth in enumerate((20, 30, 15, 25)):
        r = teeth * .0125
        x += r
        rest = math.pi - TAU * (.5 - phase) / teeth if k else 0  # a gap faces the tooth of the gear before
        phase = -rest * teeth / TAU % 1
        wheel = gear(teeth, r, .06, (M.brass(), M.titanium("turned"), M.copper(), M.dark_steel("turned"))[k], frame, (x, .76, .045), hub=.30 if teeth > 18 else .4, spokes=5 if k else 4)
        train.append((wheel, rest, sign * TAU * 30 / teeth))
        x += r
        sign = -sign
    S.box("window glass", (2.56, .74, .01), M.pane(.96), frame, (0, .76, .10), 0)
    S.annulus("window rim", S.rounded(2.64, .82, .05), S.rounded(2.52, .70, .03), .05, M.titanium("x"), frame, (0, .76, .09), .01)
    # the plate
    S.plate("badge", S.rounded(2.50, 1.16, .06), .06, M.plain("#C9CDD2", .42, grain=.12), frame, (0, -.32, .02), .012)
    ink = M.plain("#0B0D10", .6)
    S.letters("HARIHARA", .305, ink, frame, (-1.12, -.17, .052), "display", .006, .015, "start")
    S.letters("SRINIVAS T", .305, ink, frame, (-1.12, -.47, .052), "display", .006, .005, "start")
    S.letters("AI SYSTEMS ENGINEER", .110, M.plain("#B5380C", .5), frame, (-1.12, -.72, .052), "monob", .004, .02, "start")
    S.screws("badge screws", [(x * 1.18, y * .50 - .32, .052) for x in (-1, 1) for y in (-1, 1)], .026, M.steel(), M.void(), frame)
    # a head on a rail that reads the plate
    S.rod("reader rail", .022, -1.36, 1.36, M.steel(), frame, (0, .30, .12), (1, 0, 0))
    head = S.empty("reader", (0, 0, 0), frame)
    S.box("reader body", (.20, .16, .14), M.cast(), head, (0, .30, .13), .014)
    S.box("reader arm", (.08, 1.30, .05), M.anodized(), head, (0, -.34, .17), .010)
    line = S.box("reader line", (.012, 1.12, .004), M.lamp("reader line", M.ORANGE, 0), head, (.0, -.32, .056), 0)
    sheet = S.box("reader sheet", (.16, 1.12, .001), M.veil("reader sheet", M.ORANGE, 1.0, .35), head, (0, -.32, .058), 0)
    # result
    show = I.Flaps(("READING", "WELCOME"), .19, I.face(None, (-.42, -.74, .56), 18), colors=[M.lamp("word", M.PORCELAIN, .75), M.lamp("welcome", M.ORANGE, 1.3)])
    S.box("result foot", (1.6, .30, .07), M.titanium("x"), None, (-.42, -.70, .335), .012, .04)
    post = I.face(None, (1.05, -.74, .56), 18)
    S.plate("lamp plate", S.rounded(.56, .30, .05), .05, M.anodized(), post, bevel=.008)
    amber, green = I.lens_lamp(post, (-.12, 0, .025), .06, M.AMBER), I.lens_lamp(post, (.12, 0, .025), .06, M.GREEN)

    def at(t):
        for wheel, rest, turn in train:
            wheel.rotation_euler.z = rest + turn * t
        x = route([(0, -1.26), (.05, -1.26), (.48, 1.26), (.62, 1.26), (.98, -1.26), (1, -1.26)], t)[0]
        head.location.x = x
        on = hold(.05, .09, .45, .49, t)
        M.glow(line, 1.6 * on), M.heat(sheet, on)
        M.glow(amber, .15 + 1.3 * hold(.05, .08, .48, .52, t))
        M.glow(green, 1.5 * hold(.51, .55, .90, .95, t))
        show.at(ease(.50, .62, t) + 3 * ease(.88, .995, t))
        eye.move(2.0 * wave(t), .6 * wave(t, 1, .25), 0)
    return at


@film((1200, 480), 10, 10, 40, CUTS)
def console(cut):
    """Five stations on one desk, one for each question. A probe goes along and tries them in turn."""
    theme, eye, light = I.stage(cut, 0, 27, 11.6, (0, -.35, .92), 62, stop=.30, focus=(0, -.6, .9), size=3.2, seed=150)
    desk = I.face(None, (0, -.35, .92), 52)
    w, h = 5.9, 1.86
    S.plate("desk", S.rounded(w, h, .10), .20, M.dark_steel("x"), desk, (0, 0, -.10), .02)
    S.annulus("desk rim", S.rounded(w + .12, h + .12, .14), S.rounded(w - .04, h - .04, .08), .26, M.titanium("x"), desk, (0, 0, -.08), .02)
    S.box("desk body", (w - .3, 1.5, .8), M.anodized(), None, (0, .35, .38), .03)
    S.screws("desk screws", [(x, y * (h / 2 - .10), 0) for x in np.linspace(-w / 2 + .10, w / 2 - .10, 7) for y in (-1, 1)], .030, M.steel(), M.void(), desk)
    stations = []
    for k in range(5):
        x = (k - 2) * 1.14
        S.plate("module", S.rounded(1.04, 1.50, .06), .03, M.anodized(), desk, (x, -.06, .012), .008)
        needle = I.gauge(.30, desk, (x, .32, .026), marks=("0", "", "", ""), warm=.70)
        lever = I.toggle(desk, (x - .24, -.40, .026), .19)
        amber, green = I.lens_lamp(desk, (x + .10, -.36, .026), .050, M.AMBER), I.lens_lamp(desk, (x + .33, -.36, .026), .050, M.GREEN)
        S.letters(f"0{k + 1}", .150, M.plain(WHITE, .5), desk, (x + .215, -.62, .0285), "strong", .003)
        S.many("ruling", [S.block((.92, .008, .002), (x, -.11, .028))], M.lamp("ruling", M.ORANGE, .9), desk)
        stations.append((x, needle, lever, amber, green))
    # the probe that visits them, on a rail along the top
    S.rod("rail", .030, -w / 2 + .1, w / 2 - .1, M.steel(), desk, (0, h / 2 + .02, .22), (1, 0, 0))
    for s in (-1, 1):
        S.box("rail post", (.10, .12, .30), M.titanium(), desk, (s * (w / 2 - .08), h / 2 + .02, .10), .012)
    probe = S.empty("probe", (0, h / 2 + .02, .22), desk)
    S.box("probe body", (.34, .20, .20), M.cast(), probe, (0, 0, .02), .018)
    S.box("probe line", (.344, .204, .012), M.signal_orange(), probe, (0, 0, .06), .001)
    S.box("probe arm", (.07, .46, .05), M.anodized(), probe, (0, -.26, .04), .008)
    S.rod("probe eye", .055, -.03, .03, M.steel(), probe, (0, -.48, .03))
    spot = S.rod("probe light", .040, -.036, -.03, M.lamp("probe light", M.ORANGE, 0), probe, (0, -.48, .03))
    pool = S.annulus("pool", S.circle(.40, 96), S.circle(.36, 96), .004, M.lamp("pool", M.ORANGE, 0), desk, (0, .32, .13), 0)

    def at(t):
        way, slot = [(0, -2.28), (.03, -2.28)], .16
        for k, (x, needle, lever, amber, green) in enumerate(stations):
            a = .05 + k * slot
            way += [(a + .03, x), (a + slot - .04, x)]
            test = hold(a + .03, a + .06, a + .10, a + .13, t)
            up = hold(a + .02, a + .045, .90 + .012 * k, .93 + .012 * k, t)
            I.flip(lever, up)
            I.point(needle, .12 + .02 * wave(t, 6, k * .2) + .74 * test + .28 * hold(a + .10, a + .13, .90, .96, t))
            M.glow(amber, .10 + 1.3 * test)
            M.glow(green, 1.5 * hold(a + .115, a + .13, .90 + .012 * k, .92 + .012 * k, t))
        way += [(.975, -2.28), (1, -2.28)]
        x = route(way, t)[0]
        probe.location.x = pool.location.x = x
        near = max(math.exp(-((x - s[0]) / .10) ** 2) for s in stations) * hold(.05, .08, .84, .87, t)
        M.glow(spot, 1.6 * near), M.glow(pool, 1.5 * near)
        eye.move(1.6 * wave(t), .5 * wave(t, 1, .25), 0)
    return at


@film((1200, 540), 8, 10, 40, CUTS)
def archive(cut):
    """A cabinet with a drawer for every project. One slides open, and its metal cards tip forward."""
    theme, eye, light = I.stage(cut, -22, 17, 10.2, (.0, -.35, 1.02), 62, stop=.26, focus=(0, -.9, 1.0), size=3.0, seed=161)
    names = (("CARBON", "PULMIRA", "DRY RUN"), ("PREPAREVIEW", "VALTER.AI", "TAXTRUST"), ("FULLMOON", "SAPPHIRE", "NIGHTLINE"))
    w, h, d = 1.62, .56, 2.0
    S.box("case", (3 * w + .22, d, 3 * h + .24), M.dark_steel("x"), None, (0, .55, (3 * h + .24) / 2 + .02), .03)
    S.box("case line", (3 * w + .224, d + .004, .014), M.signal_orange(), None, (0, .55, .09), .001)
    front, chosen = .55 - d / 2, None
    for j, row in enumerate(names):
        for i, words in enumerate(row):
            x, z = (i - 1) * w, .16 + (2 - j) * h + h / 2 - .02
            drawer = S.empty("drawer", (x, front, z))
            S.box("drawer front", (w - .04, .07, h - .04), M.titanium("x"), drawer, (0, -.03, 0), .014)
            S.box("label holder", (.86, .02, .20), M.anodized(), drawer, (0, -.072, .10), .005)
            S.letters(words, .098, M.plain(WHITE, .5), I.face(drawer, (0, -.0830, .066)), style="strong", deep=.003, track=.03)
            S.tubes("handle", [S.bend([(-.26, -.065, -.13), (-.26, -.16, -.13), (.26, -.16, -.13), (.26, -.065, -.13)], .05)], .020, M.steel(), drawer, sides=16)
            lamp = I.lens_lamp(I.face(drawer, (.66, -.066, .10)), r=.026)
            if (i, j) == (1, 1):
                chosen = drawer, lamp
            else:
                M.glow(lamp, .25)
    drawer, lamp = chosen
    long = 1.45
    for s in (-1, 1):
        S.box("side", (.03, long, .36), M.dark_steel(), drawer, (s * (w / 2 - .07), long / 2, -.04), .004)
        S.rod("runner", .018, 0, long, M.steel(), drawer, (s * (w / 2 - .035), 0, -.10), (0, 1, 0), sides=20)
    S.box("bottom", (w - .14, long, .03), M.anodized(), drawer, (0, long / 2, -.21), .004)
    S.box("inside light", (w - .3, .02, .02), M.lamp("inside light", "#FFE2BE", 1.4), drawer, (0, .03, .17), 0)
    cards = []
    for k in range(15):
        card = S.empty("card", (0, .13 + k * .082, -.19), drawer)
        S.box("card", (w - .22, .014, .40), M.platinum("x") if k % 3 else M.titanium("x"), card, (0, 0, .20), .004)
        S.box("tab", (.26, .015, .07), M.signal_orange() if k == 5 else M.anodized(), card, (-.46 + (k * 5 % 9) * .115, 0, .42), .004)
        S.many("lines", [S.block(((.9, .7, .8, .5)[q], .002, .014), (-.06, -.008, .33 - q * .05)) for q in range(4)], M.void(), card)
        cards.append(card)

    def at(t):
        out = hold(.05, .28, .74, .94, t)
        drawer.location.y = front - 1.22 * out
        M.glow(lamp, .25 + 1.3 * hold(.02, .06, .92, .97, t))
        for k, card in enumerate(cards):
            tip = hold(.26 + k * .012, .34 + k * .012, .60 + (14 - k) * .006, .70 + (14 - k) * .006, t) if k < 5 else 0
            card.rotation_euler.x = math.radians(4 + 34 * tip) - math.radians(8) * out * (k >= 5)
            card.location.z = -.19 + (.30 * hold(.42, .52, .58, .66, t) if k == 5 else 0)
        eye.move(1.8 * wave(t), .5 * wave(t, 1, .25), -.4 * out)
    return at


# ---- the computer that comes apart ---------------------------------------------------------------------------

STACK = dict(yaw=33, pitch=23, far=15.4, look=(0, 0, 2.78), lens=62)
GAP, CLOSED = .700, .150


def layer(k, theme):
    """One plate of the computer, and what sits on it."""
    holder = S.empty(f"layer {k}")
    w, d = 3.0, 2.1
    body = (M.titanium("x"), M.pane(.80), M.anodized(), M.titanium("x"), M.anodized(), M.titanium("x"), M.anodized(), M.dark_steel("x"))[k]
    S.plate("plate", S.rounded(w, d, .14), .055, body, holder, (0, 0, 0), .010)
    S.annulus("edge", S.rounded(w + .03, d + .03, .155), S.rounded(w - .05, d - .05, .12), .075, M.titanium("x") if k != 7 else M.titanium(), holder, (0, 0, 0), .010)
    for x in (-1, 1):
        for y in (-1, 1):
            S.ringed("bush", .040, .070, -.045, .050, M.brass(), holder, (x * 1.34, y * .89, 0), sides=40)
    top = .030
    trace = lambda paths, r=.011: S.tubes("traces", [S.dense([(x, y, top + .004) for x, y in S.bend([(*p, 0) for p in path], .06)[:, :2]]) for path in paths], r, M.pulse(f"trace {k}", M.ORANGE, .06, 1.5, stay=.80), holder, when=[(.30 + (7 - k) * .025, .10)] * len(paths))
    dark, steel, copper = M.anodized(), M.steel(), M.copper()
    if k == 0:  # languages: a key for each
        for i, c in enumerate(("Py", "JS", "TS", "Jv", "Sw", "Dt", "Rs")):
            x, y = ((i - 1.5) * .56, .30) if i < 4 else ((i - 5) * .56, -.30)
            S.plate("key", S.rounded(.44, .44, .07), .10, dark if i != 0 else M.signal_orange(), holder, (x, y, top + .055), .022, 4)
            S.letters(c, .20, M.plain(WHITE, .5), holder, (x, y - .068, top + .106), "strong", .003)
    elif k == 1:  # frontend: a page made of light
        line = M.lamp("page", "#FFE4CC", 1.0)
        S.many("page", [S.block((2.1, .020, .006), (0, y, top + .004)) for y in (.62, .40, -.62)] + [S.block((.020, 1.24, .006), (x, 0, top + .004)) for x in (-1.05, 1.05)] + [S.block((.62, .015, .006), ((i - 1) * .70, y, top + .004)) for i in range(3) for y in (.24, -.44)] + [S.block((.015, .68, .006), ((i - 1) * .70 + s * .31, -.10, top + .004)) for i in range(3) for s in (-1, 1)], line, holder)
        S.many("dots", [S.block((.05, .05, .008), (-.92 + i * .11, .51, top + .004)) for i in range(3)], M.lamp("dots", M.ORANGE, 1.4), holder)
        trace([[(1.05, .0), (1.34, .0), (1.34, .6)]])
    elif k == 2:  # backend: four plug-in boards
        for i in range(4):
            x = (i - 1.5) * .62
            S.box("board", (.48, 1.30, .05), M.plain("#2B2F35", .6, grain=.1), holder, (x, 0, top + .06), .006)
            S.many("chips", [S.block((.30, .20, .06), (x, y, top + .105)) for y in (-.42, -.12, .18)], M.void(), holder, .004)
            S.many("contacts", [S.block((.022, .10, .012), (x - .18 + j * .052, .56, top + .09)) for j in range(8)], M.brass(), holder)
            S.box("led", (.05, .04, .02), M.lamp(f"led {i}", M.ORANGE, 1.3), holder, (x + .16, -.58, top + .09), 0)
        trace([[(-1.2, -.80), (1.2, -.80)]])
    elif k == 3:  # phone and laptop
        S.plate("phone", S.rounded(.42, .84, .07), .05, dark, holder, (-.85, 0, top + .03), .012)
        S.plate("phone light", S.rounded(.36, .76, .05), .004, M.lamp("phone light", "#FFD0A4", .85), holder, (-.85, 0, top + .058), 0)
        S.plate("laptop", S.rounded(1.40, .92, .06), .04, dark, holder, (.45, 0, top + .025), .010)
        S.plate("laptop light", S.rounded(1.30, .80, .03), .004, M.lamp("laptop light", "#FFD0A4", .55), holder, (.45, .02, top + .048), 0)
        S.many("app", [S.block((.16, .16, .006), (.05 + i * .27, .16 - j * .28, top + .052)) for i in range(4) for j in range(2)], M.signal_orange(), holder)
        S.many("app", [S.block((.10, .10, .006), (-.95 + i * .10 * 2 - 0, .22 - j * .20, top + .062)) for i in range(2) for j in range(3)], dark, holder)
    elif k == 4:  # AI: one large chip and its nerves
        S.plate("chip", S.rounded(.78, .78, .05), .09, M.titanium("fine"), holder, (0, 0, top + .05), .012)
        S.plate("die", S.rounded(.46, .46, .03), .012, M.lamp("die", M.ORANGE, 1.25), holder, (0, 0, top + .10), 0)
        paths = []
        for i in range(7):
            o = (i - 3) * .105
            for s in (-1, 1):
                paths.append([(s * .40, o), (s * (.62 + abs(o) * .5), o), (s * (.80 + abs(o) * .4), o * 2.1), (s * 1.18, o * 2.1)])
                paths.append([(o, s * .40), (o, s * .56), (o * 2.4, s * .74), (o * 2.4, s * .84)])
        trace(paths, .009)
        S.many("pads", [S.block((.05, .05, .02), (*p[-1], top + .008)) for p in paths], copper, holder, .003)
    elif k == 5:  # databases: stacks of discs
        for i in range(5):
            x = (i - 2) * .50
            for j in range(3):
                S.rod("disc", .19, 0, .050, M.steel() if j % 2 == 0 else M.dark_steel("turned"), holder, (x, .0, top + .005 + j * .062), sides=64)
            S.ringed("disc line", .191, .196, .035, .050, M.signal_orange(), holder, (x, 0, top + .005 + .062), c=.001, sides=64)
        trace([[(-1.15, -.55), (1.15, -.55)], [(-1.15, .55), (1.15, .55)]])
    elif k == 6:  # blocks in a chain
        for i in range(5):
            x, y = (i - 2) * .52, .17 * (-1) ** i
            S.plate("block", [(.23 * math.cos(TAU * j / 6), .23 * math.sin(TAU * j / 6)) for j in range(6)], .10, M.titanium("turned") if i % 2 else M.gold("fine"), holder, (x, y, top + .055), .016)
            S.ringed("seal", .08, .11, .105, .112, M.void(), holder, (x, y, top), c=.001, sides=40)
        trace([[(-1.25, -.17 + 0), *[((i - 2) * .52, .17 * (-1) ** i) for i in range(5)], (1.28, .17)]], .020)
    else:  # tools: gears and a fan
        for teeth, x, y, m in ((26, -.80, .10, M.brass()), (18, -.205, .10, M.steel()), (30, .55, .10, M.titanium("turned"))):
            gear(teeth, teeth * .0135, .07, m, holder, (x, y, top + .055), hub=.32, spokes=5).rotation_euler.z = 0 if teeth != 18 else math.pi / 18
        S.many("vents", [S.block((.04, .30, .01), (-1.1 + i * .075, -.68, top)) for i in range(30)], M.void(), holder)
    return holder


@film((820, 1040), 10, 10, 40, CUTS)
def stack(cut):
    theme, eye, light = I.stage(cut, STACK["yaw"], STACK["pitch"], STACK["far"], STACK["look"], STACK["lens"], stop=.5, size=3.6, power=1.9, seed=172, focus=(0, -.6, 2.5))
    I.plinth(3.5, 2.6, .20, None, at=(0, 0, 0))
    layers = [layer(k, theme) for k in range(8)]
    posts = [S.rod("guide", .024, 0, 1, M.steel(), None, (x * 1.34, y * .89, .26), sides=32, c=.0) for x in (-1, 1) for y in (-1, 1)]
    beams = [S.rod("guide light", .006, 0, 1, M.lamp("guide light", M.ORANGE, 0), None, (x * 1.56, y * 1.10, .27), sides=12, c=.0) for x in (-1, 1) for y in (-1, 1)]

    def at(t):
        M.tell(t)
        for k, holder in enumerate(layers):
            n = 7 - k  # the lowest starts last and comes home first
            open_ = hold(.06 + .012 * k, .28 + .012 * k, .80 + .008 * n, .96 + .004 * n, t)
            holder.location.z = .36 + n * (CLOSED + (GAP - CLOSED) * open_)
        high = layers[0].location.z
        for post in posts:
            post.scale.z = high - .26 + .10
        lit = hold(.12, .24, .80, .90, t)
        for beam in beams:
            beam.scale.z = max((high - .27) * lit, .001)
            M.glow(beam, 1.4 * lit)
    return at


# ---- parts of the CNC machine. Stills: scripts/draw_activity.py moves them ----------------------------------------

def above(theme, w, h):
    """A camera that looks straight down. One unit is 100 units of the drawing."""
    dark = theme == "dark"
    scene = lighting.studio(theme, .1 if dark else 0)
    scene.render.film_transparent, scene.render.image_settings.color_mode = True, "RGBA"
    data = M.bpy.data.cameras.new("above")
    data.type, data.ortho_scale = "ORTHO", max(w, h)
    eye = M.bpy.data.objects.new("above", data)
    eye.location = (0, 0, 20)
    scene.collection.objects.link(eye)
    scene.camera = eye
    k = 1.0 if dark else .55
    lighting.softbox("key", (-7, 6, 9), (0, 0, 0), (4, 7), 1500 * k, "#FFE9D2")
    lighting.softbox("top", (2, 1.5, 11), (0, 0, 0), (13, 1.4), 900 * k)
    lighting.softbox("rim", (9, -4, 5), (0, 0, 0), (1.5, 6), 700 * k, "#E6ECF3")
    lighting.softbox("fill", (0, -4, 12), (0, 0, 0), (12, 6), 420 * k, "#F3F1EE", seen=False)


def workplate(w, h, well):
    """The bed: a dark plate, a frame with rails, belts and rollers, cable, screws, and the sunk field where the days are engraved.

    well: (left, top, right, bottom) of that field, in units, from the middle."""
    x0, y1, x1, y0 = well
    S.box("bed", (w - .10, h - .10, .20), M.dark_steel("x"), None, (0, 0, -.10), .04, .18)
    S.annulus("bed rim", S.rounded(w - .06, h - .06, .20), S.rounded(w - .34, h - .34, .10), .30, M.titanium("x"), None, (0, 0, -.07), .03)
    S.annulus("well rim", S.rounded(x1 - x0 + .16, y1 - y0 + .16, .10), S.rounded(x1 - x0, y1 - y0, .05), .05, M.titanium("x"), None, ((x0 + x1) / 2, (y0 + y1) / 2, .015), .014)
    S.box("well", (x1 - x0, y1 - y0, .02), M.plain("#0E1013", .55, grain=.25), None, ((x0 + x1) / 2, (y0 + y1) / 2, -.004), 0)
    top = y1 + .36  # the rail the carriage runs on
    S.box("rail bed", (x1 - x0 + .36, .30, .10), M.anodized(), None, ((x0 + x1) / 2, top, .05), .012)
    for s in (-.085, .085):
        S.rod("rail", .028, x0 - .10, x1 + .10, M.steel(), None, (0, top + s, .13), (1, 0, 0))
    S.many("belt", [S.block((.030, .055, .02), (x, top, .12)) for x in np.arange(x0 - .05, x1 + .05, .05)], M.rubber())
    S.box("belt", (x1 - x0 + .1, .045, .02), M.rubber(), None, ((x0 + x1) / 2, top, .11), 0)
    for x in (x0 - .17, x1 + .17):
        S.box("end block", (.24, .40, .22), M.cast(), None, (x, top, .11), .024, .04)
        S.turned("pulley", [(.085, .22), (.095, .23), (.095, .25), (.06, .27), (.001, .27)], M.titanium("turned"), None, (x, top, 0), sides=64)
        S.screws("block screws", [(x + a * .08, top + b * .15, .22) for a in (-1, 1) for b in (-1, 1)], .020, M.steel(), M.void())
    for x in np.linspace(-w / 2 + .17, w / 2 - .17, 9 if w > 8 else 5):
        S.screws("rim screws", [(x, y, .08) for y in (-h / 2 + .11, h / 2 - .11)], .034, M.steel(), M.void())
    S.many("scale", [S.block((.007, .06 if k % 5 else .11, .004), (x0 + k * (x1 - x0) / 106, y0 - .15, .004)) for k in range(107)], M.lamp("scale", M.PORCELAIN, .5))


def carriage():
    """The engraving head on its ram, seen from above. The tool sits at the origin and the ram reaches up out of the picture."""
    S.box("ram", (.17, 6, .10), M.titanium("y"), None, (0, 3.02, .55), .016)
    S.box("ram groove", (.045, 5.8, .02), M.void(), None, (0, 3.1, .60), 0)
    S.many("ram scale", [S.block((.03, .006, .004), (.062, .36 + k * .06, .602)) for k in range(94)], M.void())
    S.box("head", (.40, .46, .22), M.cast(), None, (0, .06, .70), .035, .07)
    S.box("head line", (.404, .464, .014), M.signal_orange(), None, (0, .06, .74), .001, .07)
    S.turned("spindle", [(.145, .80), (.145, .86), (.120, .885), (.065, .885), (.060, .87), (.001, .87)], M.titanium("turned"), None, sides=96)
    S.rod("spindle light", .040, .87, .876, M.lamp("spindle light", M.ORANGE, 1.4), None, sides=48)
    S.screws("head screws", [(a * .15, .06 + b * .18, .81) for a in (-1, 1) for b in (-1, 1)], .024, M.steel(), M.void())
    S.tubes("cable", [S.curve((.17, .22, .74), (.42, .40, .80), (.30, .85, .75), (.11, 1.2, .62))], .024, M.rubber(), sides=12)


BED = {"wide": (11.4, 3.10, (-5.28, .74, 5.28, -.94)), "tall": (6.8, 5.40, (-3.02, 1.86, 3.02, -2.12))}


@film({f"{a}-{b}": (round(BED[a][0] * 200), round(BED[a][1] * 200)) for a in BED for b in CUTS}, .1, 10, 96, [f"{a}-{b}" for a in BED for b in CUTS])
def bed(cut):
    shape, theme = cut.split("-")
    w, h, well = BED[shape]
    above(theme, w, h)
    workplate(w, h, well)
    return lambda t: None


@film((240, 1200), .1, 10, 128, CUTS)
def ram(cut):
    above(cut, 1.2, 6)
    carriage()
    M.bpy.context.scene.camera.location.y = 2.6  # the tool is 40 pixels above the lower edge
    return lambda t: None

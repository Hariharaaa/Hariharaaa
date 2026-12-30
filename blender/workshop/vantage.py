"""Vantage: three funds as glass discs. A scanner reads them, they line up, and what all three hold lies on top of one another."""
import math

import instruments as I
import lighting
import materials as M
import shapes as S
from animation import ease, film, hold, route, wave

TAU, HIGH = math.tau, 1.86
FUNDS = (((34, 22, 18, 14, 12), 0), ((28, 26, 20, 16, 10), 2), ((30, 24, 20, 14, 12), 1))  # an example: slices in percent, and which one they share


def sector(r1, r2, a, b, z, steps=40):
    points = [(q * math.cos(a + (b - a) * i / steps), q * math.sin(a + (b - a) * i / steps), z) for i in range(steps + 1) for q in (r1, r2)]
    return points, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(steps)]


def disc(parent, slices, shared, tone):
    """One fund: a glass disc with its holdings engraved as a ring chart, and copper paths from the hub to each of them."""
    spin = S.empty("spin", parent=parent)
    S.ringed("glass", .15, 1.18, -.018, .018, M.pane(.93, .02), spin, c=.004, sides=160)
    S.ringed("rim", 1.18, 1.27, -.05, .05, M.titanium("turned"), spin, c=.012, sides=160)
    S.ringed("rim line", 1.271, 1.277, -.012, .012, M.signal_orange(), spin, c=.001, sides=160)
    S.many("ticks", [S.block((.028 if k % 5 else .05, .006, .004), (1.222 * math.cos(a), 1.222 * math.sin(a), .051), a) for k, (a, *_) in enumerate(S.around(100, 1))], M.void(), spin)
    S.ringed("hub", .07, .17, -.07, .07, M.steel(), spin, c=.012, sides=72)
    S.screws("hub screws", [(x, y, .07) for _, x, y in S.around(6, .125)], .014, M.steel(), M.void(), spin)
    a, lit = 0, None
    sizes = [v / sum(slices) * TAU for v in slices]
    middle = sum(sizes[:shared]) + sizes[shared] / 2
    for i, wide in enumerate(sizes):
        b, gap = a + wide, .028
        light = (.78, .50, .34, .24, .16)[i]
        S.many("holding", [sector(.98, 1.10, a + gap - middle, b - gap - middle, .021)], M.lamp(f"holding {tone} {i}", M.PLATINUM, light), spin)
        S.many("lines", [S.block((.62, .007, .003), (.66 * math.cos(a - middle), .66 * math.sin(a - middle), .021), a - middle)], M.lamp("etched", M.PORCELAIN, .45), spin)
        m = (a + b) / 2 - middle
        q = [(.18 * math.cos(m), .18 * math.sin(m), .024), (.46 * math.cos(m), .46 * math.sin(m), .024), (.62 * math.cos(m + .10), .62 * math.sin(m + .10), .024), (.96 * math.cos(m + .10), .96 * math.sin(m + .10), .024)]
        S.tubes("copper", [S.bend(q, .06)], .009, M.copper(), spin)
        S.rod("pad", .026, .018, .032, M.copper(), spin, q[1])
        if i == shared:
            lit = S.many("shared holding", [sector(.22, .96, a + gap - middle, b - gap - middle, .023)], M.veil(f"shared {tone}", M.ORANGE, 1.25, .56), spin)
        a = b
    S.many("circles", [sector(q, q + .006, 0, TAU, .021, 120) for q in (.30, .52, .74, .96)], M.lamp("etched", M.PORCELAIN, .30), spin)
    return spin, lit


def award(parent, at):
    """The medal of the SEBI TechSprint, on its stand."""
    S.box("stand", (.66, .34, .09), M.anodized(), parent, (at[0], at[1], .105), .012, .05)
    S.box("stand line", (.664, .344, .010), M.signal_orange(), parent, (at[0], at[1], .085), .001, .05)
    coin = I.face(parent, (at[0], at[1], .15 + .44), 10, at[2])
    S.turned("medal", [(.40, -.035), (.43, -.02), (.43, .02), (.40, .035), (.36, .035), (.35, .02), (.001, .02)], M.gold(), coin, sides=160)
    S.many("beads", [S.block((.020, .012, .010), (.392 * math.cos(a), .392 * math.sin(a), .037), a) for a, *_ in S.around(72, 1)], M.gold("fine"), coin)
    star = [(q * math.cos(TAU * k / 10 + TAU / 4), q * math.sin(TAU * k / 10 + TAU / 4)) for k in range(10) for q in [.085 if k % 2 == 0 else .036]]
    S.plate("star", star, .016, M.gold("fine"), coin, (0, .235, .028), .003)
    dark = M.plain("#241603", .6)
    for words, size, y in (("SEBI", .190, .000), ("TECHSPRINT", .070, -.090), ("2026", .083, -.195), ("JURY AWARD", .050, -.265)):
        S.letters(words, size, dark, coin, (0, y, .021), "strong", .006, .01)
    for s in (-1, 1):  # laurel
        leaves = []
        for k in range(9):
            a = -TAU / 4 + s * (.42 + k * .27)
            leaves.append(S.block((.052, .017, .008), (.312 * math.cos(a), .312 * math.sin(a), .024), a + s * (TAU / 4 - .45)))
        S.many("laurel", leaves, M.gold("fine"), coin)
    return coin


@film((1200, 760), 10, 10, 40, ("dark", "light"))
def vantage(cut):
    theme, eye, light = I.stage(cut, 6, 9, 13.6, (0, -.2, 1.52), 62, stop=.22, focus=(.1, -1.0, 1.8), size=3.1, seed=7)
    S.box("bed", (5.6, 3.1, .10), M.anodized(), None, (0, -.35, .05), .02, .14)
    rig = S.empty("rig", (.1, .15, 0))
    rig.rotation_euler.z = math.radians(-58)
    for y in (-.62, .62):  # the rail the discs ride on
        S.rod("rail", .055, -1.95, 1.95, M.steel(), rig, (0, y, .28), (1, 0, 0))
        for x in (-1.9, 1.9):
            S.box("rail foot", (.18, .24, .30), M.titanium(), rig, (x, y, .22), .02)
    discs = []
    for i, (slices, shared) in enumerate(FUNDS):
        slide = S.empty("slide", parent=rig)
        S.box("carriage", (.30, 1.56, .16), M.dark_steel("y"), slide, (0, 0, .34), .02, .04)
        S.box("carriage line", (.304, 1.564, .012), M.signal_orange(), slide, (0, 0, .30), .001, .04)
        for s in (-1, 1):
            a = -TAU / 4 + s * .46
            S.rod("roller", .10, -.05, .05, M.steel(), slide, (0, 1.37 * math.cos(a), HIGH + 1.37 * math.sin(a)), (1, 0, 0))
            fork = S.box("fork", (.14, .12, .42), M.cast(), slide, (0, 1.37 * math.cos(a) * 1.02, .52), .02)
            fork.rotation_euler.x = s * .12
        axis = S.empty("axis", (0, 0, HIGH), slide)
        axis.rotation_euler = (TAU / 4, 0, TAU / 4)  # +z of the disc looks along the rail, towards us
        discs.append((slide, *disc(axis, slices, shared, i)))
    # the scanner: a ring that rides along the rail, with a line of light inside it
    scan = S.empty("scanner", parent=rig)
    ring = S.empty("scanner ring", (0, 0, HIGH), scan)
    ring.rotation_euler = (TAU / 4, 0, TAU / 4)
    S.ringed("scanner body", 1.44, 1.60, -.07, .07, M.anodized(), ring, c=.02, sides=160)
    S.ringed("scanner edge", 1.425, 1.44, -.03, .03, M.titanium("turned"), ring, c=.004, sides=160)
    beam = S.ringed("scanner light", 1.415, 1.426, -.014, .014, M.lamp("scanner light", M.ORANGE, 0), ring, c=.002, sides=160)
    S.screws("scanner screws", [(x, y, .07) for _, x, y in S.around(24, 1.52)], .018, M.steel(), M.void(), ring)
    sheet = S.many("sheet of light", [sector(1.28, 1.42, 0, TAU, 0, 120)], M.veil("sheet", M.ORANGE, 1.1, .35), ring)
    for s in (-1, 1):
        S.box("scanner leg", (.12, .10, .5), M.anodized(), scan, (0, s * .92, .50), .02)
        S.box("scanner shoe", (.24, .34, .14), M.titanium(), scan, (0, s * .76, .29), .02)
    shaft = S.rod("axis light", .022, -.42, .42, M.lamp("axis light", M.ORANGE, 0), rig, (0, 0, HIGH), (1, 0, 0))
    # result and medal in front
    S.box("result stand", (1.72, .42, .10), M.titanium("x"), None, (-1.62, -1.52, .15), .015, .05)
    show = I.Flaps(("READING", "OVERLAP"), .27, I.face(None, (-1.62, -1.55, .42), 14), colors=[M.lamp("word", M.PORCELAIN, .7), M.lamp("found", M.ORANGE, 1.4)])
    award(None, (1.92, -1.40, -8))
    flash = lighting.softbox("overlap light", (.6, -2.2, HIGH), (0, .4, HIGH), (.6, .6), 0, "#FF5A1E", seen=False)
    turns, starts = (1, -1, 1), (-140, 150, 75)

    def at(t):
        together = hold(.46, .58, .86, .97, t)
        for i, (slide, spin, lit) in enumerate(discs):
            slide.location.x = (i - 1) * (1.05 - .93 * together)
            # each turns its own way until the shared slice is on top, waits, and turns on to where it began
            to = 90
            first = starts[i]
            a = first + ((to - first) % 360 if turns[i] > 0 else -((first - to) % 360)) * ease(.0, .46, t) + ((first - to) % 360 if turns[i] > 0 else -((to - first) % 360)) * ease(.84, 1.0, t)
            spin.rotation_euler.z = math.radians(a)
            seen = .16 + i * .10
            M.heat(lit, .62 * hold(seen, seen + .04, .88, .96, t) + .38 * hold(.55, .62, .84, .90, t))
        x = route([(0, -1.75), (.08, -1.75), (.44, 1.75), (.60, 1.75), (.62, 1.75), (.97, -1.75), (1, -1.75)], t)[0]
        scan.location.x = x
        on = hold(.08, .12, .40, .44, t)
        M.glow(beam, 1.6 * on)
        M.heat(sheet, on)
        M.glow(shaft, 1.6 * hold(.57, .63, .84, .90, t))
        flash.data.energy = 26 * hold(.56, .64, .84, .90, t)
        show.at(ease(.56, .66, t) if t < .8 else 1 + 3 * ease(.86, .98, t))
        eye.move(2.2 * wave(t), .8 * wave(t, 1, .25), -.35 * hold(.4, .6, .8, 1, t))
    return at

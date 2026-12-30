"""The trophy workshop: a robot on a rail sets five medals on their shelf, one after another.

They are only equal in size. The one that was won is gold and lies in the middle; the others show what they are for: six finished levels, a place
in the top 100, a place in a final, a language test. Between two rounds the medals go down through the shelf and come up again in the magazine.
"""
import math

import instruments as I
import lighting
import materials as M
import numpy as np
import shapes as S
from animation import ease, film, hold, mix, wave
from gears import gear
from mathutils import Vector
from robotic_arm import Arm

TAU = math.tau
TOP, R, STEP = 1.02, .56, 1.42  # how high the shelf is, the size of a medal, and the way from one to the next
NAMES = ("MIDNIGHT", "NIGHTLINE", "SEBI TECHSPRINT", "DEFY 26", "JLPT N5")
STORE = 4.02  # where the magazine stands


def ray(count, r1, r2, width, high, z, start=0.0):
    """Thin blocks around a circle, for engraved rims."""
    return [S.block((r2 - r1, width, high), ((r1 + r2) / 2 * math.cos(a), (r1 + r2) / 2 * math.sin(a), z), a) for a, *_ in S.around(count, 1, start)]


def polygon(sides, r, start=math.pi / 2):
    return [(r * math.cos(start + TAU * k / sides), r * math.sin(start + TAU * k / sides)) for k in range(sides)]


def medal(kind, parent=None):
    """A medal that stands upright and faces the front. Its middle is the origin, and a tab on top is what the robot holds."""
    holder = S.empty(f"medal {kind}", parent=parent)
    face = I.face(holder, (0, 0, 0))
    white, black, orange = M.plain("#F4F2EC", .5), M.void(), M.signal_orange()
    text = lambda words, size, y, color=black, style="strong", z=.052, track=.04: S.letters(words, size, color, face, (0, y - size * .36, z), style, .004, track)
    S.box("tab", (.10, .07, .16), M.steel(), holder, (0, 0, R + .06), .008)
    if kind == "sebi":  # columns that rise inside a wreath. Gold
        gold = M.gold("turned")
        S.ringed("body", .001, R, -.05, .046, gold, face, c=.012)
        S.ringed("rim", R - .05, R, .04, .066, M.gold("fine"), face, c=.006)
        S.many("wreath", [S.block((.085, .030, .016), (.425 * math.cos(a), .425 * math.sin(a), .052), a + math.pi / 2 + s * .55) for s in (-1, 1) for a in [math.pi / 2 + s * (.62 + .19 * k) for k in range(12)]], M.gold("fine"), face, .004)
        S.many("columns", [S.block((.075, h, .034), (-.165 + k * .110, -.10 + h / 2, .055)) for k, h in enumerate((.10, .17, .24, .33))], black, face, .004)
        S.tubes("rise", [[(-.20, .04, .076), (-.06, .11, .076), (.05, .17, .076), (.17, .29, .076)]], .012, orange, face, sides=12)
        text("JURY AWARD", .092, -.190, black, track=.01)
        text("2026", .092, -.312, black)
    elif kind == "midnight":  # six levels, all of them done
        S.plate("body", polygon(6, R * 1.06), .10, M.metal("#2B2F3A", .28, "turned"), face, bevel=.016)
        S.annulus("rim", polygon(6, R * 1.06), polygon(6, R * .96), .03, M.titanium(), face, (0, 0, .052), .005)
        S.ringed("moon", .001, .150, .045, .062, M.platinum("fine"), face, c=.004)
        S.ringed("shade", .001, .125, .061, .066, M.metal("#2B2F3A", .28, "turned"), face, (.060, .035, 0), c=.001)
        for a, x, y in S.around(6, .355, math.pi / 2):
            S.ringed("level collar", .060, .078, .045, .066, M.titanium("turned"), face, (x, y, 0), c=.004, sides=6)
            S.ringed("level", .001, .058, .045, .062, M.lamp("level", M.ORANGE, 1.35), face, (x, y, 0), c=.003, sides=6)
        S.many("path", ray(6, .150, .275, .010, .006, .050, math.pi / 2), M.titanium(), face)
    elif kind == "nightline":  # a line on a city map
        S.plate("body", S.rounded(R * 1.86, R * 1.86, .14), .10, M.titanium("x"), face, bevel=.016)
        S.annulus("rim", S.rounded(R * 1.86, R * 1.86, .14), S.rounded(R * 1.72, R * 1.72, .10), .03, M.anodized(), face, (0, 0, .052), .005)
        z = .058
        for path, color in (([(-.44, -.06, z), (-.20, -.06, z), (.02, .16, z), (.44, .16, z)], orange), ([(-.44, .28, z), (-.12, .28, z), (.20, -.04, z), (.44, -.04, z)], black)):
            S.tubes("line", [S.bend(path, .06)], .022, color, face, sides=12)
        for x, y in ((-.34, -.06), (-.09, .05), (.12, .16), (.33, .16)):
            S.ringed("station", .001, .046, z - .01, z + .026, white, face, (x, y, 0), c=.004, sides=40)
            S.ringed("station ring", .040, .056, z - .01, z + .022, black, face, (x, y, 0), c=.003, sides=40)
        text("TOP 100", .160, -.285, black, "display", track=.02)
    elif kind == "defy":  # a shield that reached the final
        half = [(0, -.62), (.20, -.50), (.38, -.30), (.47, -.05), (.49, .22), (.49, .44), (.24, .47), (0, .55)]
        shape = half + [(-x, y) for x, y in half[-2:0:-1]]
        S.plate("body", shape, .10, M.copper(), face, bevel=.018)
        S.annulus("rim", shape, [(x * .88, y * .88) for x, y in shape], .03, M.metal("#5C2B16", .34), face, (0, 0, .052), .004)
        wheel = gear(18, .20, .05, M.metal("#5C2B16", .34), face, (0, .16, .058), hub=.30)
        wheel.rotation_euler.z = math.pi / 18
        text("FINALIST", .112, -.165, black, track=.02)
        text("50+ TEAMS", .070, -.300, black)
    else:  # a gate, and the level that was passed
        S.ringed("body", .001, R, -.05, .046, M.plain("#ECE9E2", .28, .6), face, c=.014)
        S.ringed("rim", R - .045, R, .04, .066, M.titanium("turned"), face, c=.006)
        S.ringed("disc", .001, .285, .045, .052, orange, face, (0, .12, 0), c=.001)
        top = [(-.30, .30), (.30, .30), (.335, .365), (-.335, .365)]
        S.plate("lintel", top, .030, black, face, (0, 0, .066), .004)
        S.many("gate", [S.block((.44, .040, .030), (0, .215, .066)), S.block((.045, .40, .030), (-.17, .085, .066)), S.block((.045, .40, .030), (.17, .085, .066)), S.block((.035, .07, .030), (0, .26, .066))], black, face, .003)
        text("N5", .230, -.285, black, "display", track=.0)
    return holder


@film((1200, 560), 12, 10, 40, ("dark", "light"))
def trophies(cut):
    theme, eye, light = I.stage(cut, 9, 7.5, 14.7, (.42, 0, 1.70), 62, stop=.18, focus=(0, -.15, 1.6), size=4.4, power=1.35, seed=184, deep=12)
    lighting.softbox("front", (-2.6, -13, 2.8), (0, 0, 1.6), (10, 3.0), 520 if theme == "dark" else 160, "#FFF0DC")  # polished medals need something to reflect
    w, d = 5 * STEP + .36, .86
    # the shelf, with a slot for each medal
    S.box("shelf", (w, d, TOP - .06), M.dark_steel("x"), None, (0, 0, (TOP - .06) / 2), .03, .06)
    S.box("shelf top", (w + .06, d + .06, .06), M.titanium("x"), None, (0, 0, TOP - .03), .014, .07)
    S.box("shelf line", (w + .008, d + .008, .018), M.signal_orange(), None, (0, 0, TOP - .14), .002, .064)
    kinds = ("midnight", "nightline", "sebi", "defy", "jlpt")
    stands, medals = [], []
    for k, kind in enumerate(kinds):
        x = (k - 2) * STEP
        S.box("slot", (1.24, .15, .006), M.void(), None, (x, 0, TOP + .001), 0)
        S.annulus("slot rim", S.rounded(1.34, .27, .05), S.rounded(1.23, .15, .03), .05, M.brass() if kind == "sebi" else M.titanium("x"), None, (x, 0, TOP + .012), .010)
        S.box("name plate", (1.22, .02, .24), M.anodized(), None, (x, -d / 2 - .008, TOP - .42), .006)
        S.letters(NAMES[k], .112, M.plain("#F1F0EB", .5), I.face(None, (x, -d / 2 - .0185, TOP - .458)), style="strong", deep=.003, track=.03)
        lamp = I.lens_lamp(I.face(None, (x, -d / 2, TOP - .70)), r=.030)
        spot = None
        if theme == "dark":
            spot = lighting.softbox("spot", (x, -1.7, 5.4), (x, 0, 1.6), (.5, .5), 130, "#FFE2C0", 60, seen=False)
        stands.append((x, lamp, spot))
        medals.append(medal(kind))
    # the magazine they come from, at the end of the shelf
    S.box("magazine", (1.36, .62, TOP - .10), M.anodized(), None, (STORE, 0, (TOP - .10) / 2), .03, .05)
    S.box("magazine line", (1.364, .624, .016), M.signal_orange(), None, (STORE, 0, TOP - .22), .002, .054)
    S.box("magazine slot", (1.24, .15, .006), M.void(), None, (STORE, 0, TOP - .099), 0)
    S.annulus("magazine rim", S.rounded(1.32, .26, .05), S.rounded(1.23, .15, .03), .06, M.titanium("x"), None, (STORE, 0, TOP - .09), .010)
    # the robot, on a rail behind the shelf
    back = 2.0
    S.box("rail bed", (w + 2.6, .62, .10), M.anodized(), None, (.6, back, .05), .02)
    for s in (-.20, .20):
        S.rod("rail", .036, -w / 2 - .5, w / 2 + 1.7, M.steel(), None, (0, back + s, .14), (1, 0, 0))
    car = S.box("car", (.86, .70, .12), M.dark_steel("x"), None, (0, back, .21), .02, .05)
    arm = Arm((0, back, .27), -math.pi / 2, "gripper")
    stand, out = TOP + R - .05, TOP - .10 + R - .05  # the middle of a medal on the shelf, and in the magazine
    grip = R + .10  # from the middle of a medal to where it is held
    order, first, each = (2, 0, 4, 1, 3), .115, .150
    aside = Vector((2.13, .30, 2.75))

    def journey(t):
        """Where the fingers are, how far apart, and which medal they hold."""
        if t < first or t >= first + 5 * each + .035:
            return aside, .11, None
        n = min(int((t - first) / each), 5)
        u = (t - first) / each - n
        store = Vector((STORE, 0, out + grip))
        over = lambda k, y, z: Vector((0, y * hold(.0, .30, .62, .86, k), z * hold(0, .22, .78, 1, k)))  # behind the medals that stand there
        if n == 5:
            x = (order[4] - 2) * STEP
            k = ease(0, .035 / each, u)
            return Vector((x, 0, stand + grip)).lerp(aside, k) + over(k, .30, .30), .11, None
        x = (order[n] - 2) * STEP
        there = Vector((x, 0, stand + grip))
        before = aside if n == 0 else Vector(((order[n - 1] - 2) * STEP, 0, stand + grip))
        if u < .36:  # over to the magazine
            k = ease(0, .36, u)
            at = before.lerp(store, k) + over(k, .30, .34)
        elif u < .46:
            at = store
        elif u < .90:
            k = ease(.46, .90, u)
            at = store.lerp(there, k) + over(k, .42, .34)
        else:
            at = there
        wide = .11 - .058 * hold(.37, .43, .92, .98, u)
        return at, wide, order[n] if .43 <= u < .93 else None

    def at(t):
        at_, wide, held = journey(t)
        x = max(min(at_.x, w / 2 + .75), -w / 2)
        arm.root.location.x = car.location.x = x * .93 + .05
        arm.reach(at_, (0, 0, -1), (0, 1, 0))
        arm.grip(wide)
        for k, thing in enumerate(medals):
            n = order.index(k)
            took, put = first + (n + .43) * each, first + (n + .93) * each
            rise = first + (n - .40) * each if n else first - .035
            if t < .10 or t >= put:
                z = stand - (stand + R + .2) * ease(.012 + .008 * abs(k - 2), .072 + .008 * abs(k - 2), t) * (t < .10)
                thing.location = ((k - 2) * STEP, 0, z)
            elif t < took:
                thing.location = (STORE, 0, out - 1.5 * (1 - ease(rise, rise + .055, t)))
            else:
                thing.location = at_ - Vector((0, 0, grip))
            S.show(thing, not .10 <= t < rise)
            x_, lamp, spot = stands[k]
            on = 1 - hold(.0, .05, put - .01, put + .02, t)
            M.glow(lamp, .1 + 1.3 * on)
            if spot:
                spot.data.energy = 30 + 110 * on
        eye.move(1.2 * wave(t), .4 * wave(t, 1, .25), 0)
    return at

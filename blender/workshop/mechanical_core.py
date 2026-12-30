"""The Intelligence Core: the machine every part of the profile comes back to.

It lies in x and y and faces +z. From the middle outwards: a glowing heart in copper windings, a nine-blade iris, a planetary gear
under glass, a race of ceramic balls, two calibration rings that turn against each other, and a housing with six locks.
"""
import math

import numpy as np

import materials as M
import shapes as S
from gears import Planetary
from iris import Iris

R = 1.62  # the whole device
PORT = math.radians(132)  # where on the housing the calibration key goes in
HEART = -.36  # how deep the heart sits behind the iris


class Core:
    TURNS = 18  # teeth of the sun in one loop: a planet goes round once, and every part ends where it began

    def __init__(self, parent=None, at=(0, 0, 0), locks_open=0):
        self.body = body = S.empty("core", at, parent)
        self.layers = {name: S.empty(name, parent=body) for name in ("housing", "traces", "heart", "iris", "gears", "bearing", "ring a", "ring b", "glass", "locks")}
        L = self.layers
        titan, dark, black = M.titanium("turned"), M.dark_steel("turned"), M.anodized()

        # housing: a deep turned ring with a step, vents round its side and screws on its face
        h = L["housing"]
        S.turned("housing", [(1.40, -.34), (1.56, -.34), (1.60, -.30), (1.60, -.12), (1.62, -.10), (1.62, .10), (1.58, .15), (1.47, .15), (1.44, .12), (1.44, .02), (1.40, .02)], titan, h, sides=192, closed=True)
        S.ringed("back", .30, 1.42, -.36, -.26, black, h, c=.02)
        S.turned("back cap", [(.42, -.36), (.42, -.70), (.36, -.76), (.001, -.76)], black, h, sides=96)
        S.many("vents", [S.block((.05, .035, .11), (1.598 * math.cos(a), 1.598 * math.sin(a), -.21), a) for a, *_ in S.around(96, 1)], M.void(), h)
        S.screws("housing screws", [(x, y, .148) for a, x, y in S.around(24, 1.527, math.tau / 48)], .026, M.steel(), M.void(), h)
        S.ringed("orange line", 1.6185, 1.6225, -.012, .012, M.signal_orange(), h, c=.001, sides=192)

        # copper on a black board, under everything
        t = L["traces"]
        S.ringed("board", .60, 1.42, -.24, -.20, M.plain("#0A0C0E", .42, .3), t)
        paths, when = [], []
        for i, (a, *_ ) in enumerate(S.around(36, 1)):
            bend, r1, r2 = (.10, .045, 0, -.05)[i % 4], (1.39, 1.30, 1.38, 1.24)[i % 4], (.62, .66, .70, .64)[i % 4]
            middle = (.98, 1.06, .90, 1.12)[i % 4]
            p = [(r1, a), (middle + .05, a), (middle - .05, a + bend), (r2, a + bend)]
            paths.append(S.dense([(r * math.cos(q), r * math.sin(q), -.192) for r, q in p]))
            when.append((.42 + .06 * (i % 6) / 6, .10))
        self.signal = S.tubes("traces", paths, .0062, M.pulse("core signal", M.ORANGE, .0, 1.5, .10, stay=.86), t, 6, when)
        S.many("pads", [S.block((.03, .03, .012), (r * math.cos(a + d), r * math.sin(a + d), -.192), a) for i, (a, *_) in enumerate(S.around(36, 1)) for r, d in (((1.39, 1.30, 1.38, 1.24)[i % 4], 0),)], M.gold("fine"), t)

        # the heart: a fluted glass-smooth ember with copper wound round it
        e = L["heart"]
        S.ringed("cup", .40, .56, -.25, -.04, black, e)
        self.ember = S.ball("ember", .265, M.ember(), e, (0, 0, HEART), 4)
        for k in range(5):
            z = HEART + .070 * (k - 2)
            r = math.sqrt(max(.272 ** 2 - (z - HEART) ** 2, .001))
            S.ringed("cage", r - .004, r + .010, z - .007, z + .007, M.metal("#8A5A3A", .3, "turned"), e, c=.002, sides=96)
        for a, *_ in S.around(9, 1):
            q = np.linspace(-1.15, 1.15, 24)
            S.tubes("cage rib", [[(.277 * math.cos(b) * math.cos(a), .277 * math.cos(b) * math.sin(a), HEART + .277 * math.sin(b)) for b in q]], .006, M.metal("#8A5A3A", .3, "turned"), e, 6)
        wound = np.linspace(0, math.tau, 2600)
        S.tubes("windings", [[((.365 + .034 * math.cos(110 * a)) * math.cos(a), (.365 + .034 * math.cos(110 * a)) * math.sin(a), -.10 + .034 * math.sin(110 * a)) for a in wound]], .0075, M.copper(), e, 5)

        # iris and its bezel
        i = L["iris"]
        self.iris = Iris(.335, .545, i, (0, 0, .018))
        S.turned("iris bezel", [(.500, .058), (.512, .046), (.600, .046), (.606, .052), (.606, .080), (.590, .098), (.530, .098)], M.platinum("turned"), i, sides=144, closed=True)
        S.screws("iris screws", [(x, y, .096) for a, x, y in S.around(9, .562, math.tau / 36)], .013, M.steel(), M.void(), i)
        S.many("iris marks", [S.block((.018, .004, .002), (.590 * math.cos(a), .590 * math.sin(a), .0985), a) for a, *_ in S.around(72, 1)], M.void(), i)

        # planetary gear: 72, 18 and 108 teeth
        self.gears = Planetary(72, 18, 6, .66, .07, L["gears"])
        L["gears"].location.z = -.03
        S.ringed("carrier", .73, .92, -.115, -.085, black, L["gears"])

        # ceramic balls between two races
        b = L["bearing"]
        S.ringed("race in", 1.066, 1.088, -.08, .035, M.steel(), b)
        S.ringed("race out", 1.142, 1.164, -.08, .035, M.steel(), b)
        self.balls = S.empty("balls", parent=b)
        one = S.ball("ball", .0265, M.ceramic(), self.balls, (1.115, 0, .0), 3)
        for a, x, y in S.around(72, 1.115)[1:]:
            S.copy(one, (x, y, 0), self.balls)

        # two calibration rings, engraved
        ink, figures = M.void(), [str(v) for v in range(0, 360, 30)]
        a_ = L["ring a"]
        S.turned("ring a", [(1.172, -.06), (1.286, -.06), (1.292, -.054), (1.292, .056), (1.284, .066), (1.180, .080), (1.172, .072)], M.platinum("turned"), a_, sides=192, closed=True)
        S.many("ring a marks", [S.block((.044 if k % 15 == 0 else .030 if k % 5 == 0 else .018, .0042, .003), ((1.276 - (.022 if k % 15 == 0 else .015 if k % 5 == 0 else .009)) * math.cos(a), (1.276 - (.022 if k % 15 == 0 else .015 if k % 5 == 0 else .009)) * math.sin(a), .0685), a) for k, (a, *_) in enumerate(S.around(180, 1))], ink, a_)
        for a, x, y in S.around(6, 1.235):
            S.box("ring a index", (.07, .016, .008), M.signal_orange(), a_, (x, y, .073), .002).rotation_euler.z = a
        b_ = L["ring b"]
        S.turned("ring b", [(1.300, -.07), (1.424, -.07), (1.430, -.064), (1.430, .088), (1.422, .096), (1.308, .096), (1.300, .088)], black, b_, sides=192, closed=True)
        S.many("ring b marks", [S.block((.034 if k % 10 == 0 else .018, .0042, .003), ((1.418 - (.017 if k % 10 == 0 else .009)) * math.cos(a), (1.418 - (.017 if k % 10 == 0 else .009)) * math.sin(a), .0965), a) for k, (a, *_) in enumerate(S.around(120, 1))], M.plain("#E8EAEC", .5), b_)
        for word, (a, x, y) in zip(figures, S.around(12, 1.352)):
            S.letters(word, .046, M.plain("#E8EAEC", .5), b_, (1.336 * math.cos(a), 1.336 * math.sin(a), .0965), "monob", .003).rotation_euler.z = a - math.pi / 2

        # glass over the gears, held by a thin ring
        g = L["glass"]
        S.ringed("window", .600, 1.070, .062, .074, M.pane(.93, .02), g, c=.004)
        S.ringed("window rim", 1.052, 1.082, .050, .086, dark, g, c=.006)
        self.lens = S.turned("lens", [(.500, .070), (.44, .088), (.34, .106), (.22, .118), (.10, .1235), (.001, .1245)], M.pane(.95, .015), g, sides=96)

        # a port on the housing where the calibration key goes in
        self.port = (1.527 * math.cos(PORT), 1.527 * math.sin(PORT), .15)
        S.ringed("port", .098, .150, -.05, .085, black, h, self.port, c=.012, sides=72)
        S.ringed("port ring", .100, .112, .080, .092, M.brass(), h, self.port, c=.003, sides=72)
        S.rod("port floor", .10, -.06, -.03, M.void(), h, self.port)
        self.ready = S.ringed("port light", .150, .162, .02, .034, M.lamp("port light", M.ORANGE, 0), h, self.port, c=.003, sides=72)

        # six locks that swing over the rings
        self.locks = []
        for a, x, y in S.around(6, 1.527, math.tau / 12):
            pivot = S.empty("lock", (x, y, .15), L["locks"])
            pivot.rotation_euler.z = a + math.pi
            arm = S.plate("lock arm", S.capsule(.058, .034, .165, 12), .042, M.titanium(), pivot, (0, 0, .024), .008)
            S.rod("lock pin", .036, .0, .066, M.steel(), pivot, sides=32)
            light = S.box("lock light", (.034, .020, .006), M.lamp("lock light", M.ORANGE, 0), pivot, (.082, 0, .047), .002)
            self.locks.append((pivot, a + math.pi, light, arm))
        self.at(0)

    def at(self, moved=0.0, iris=1.0, heart=1.0, turn_a=0.0, turn_b=0.0, locks=(1,) * 6, port=0.0):
        """moved: teeth of the sun gear. turn_a, turn_b: the calibration rings, in radians. locks: 0 swung away, 1 closed."""
        self.gears.at(moved)
        self.iris.at(iris)
        M.heat(self.ember, heart)
        self.layers["ring a"].rotation_euler.z, self.layers["ring b"].rotation_euler.z = turn_a, turn_b
        self.balls.rotation_euler.z = turn_a / 2
        for (pivot, rest, light, _), k in zip(self.locks, locks):
            pivot.rotation_euler.z = rest + math.radians(100) * (1 - k)
            M.glow(light, 1.5 * max(k * 2 - 1, 0))
        M.glow(self.ready, 1.5 * port)

    def explode(self, k):
        """Pulls the layers apart along the axis, for the closing view and the website."""
        for name, far in (("housing", -1.0), ("traces", -.72), ("heart", -.50), ("gears", -.10), ("bearing", .16), ("ring b", .40), ("ring a", .64), ("iris", .98), ("glass", 1.34), ("locks", -.86)):
            self.layers[name].location.z = far * k + (-.03 if name == "gears" else 0)


def key(parent=None, at=(0, 0, 0)):
    """The calibration key: a cartridge with a knurled grip. It points along -z, and its middle is where a gripper holds it."""
    k = S.empty("key", at, parent)
    S.turned("key body", [(.060, -.30), (.080, -.28), (.080, -.06), (.092, -.05), (.092, .10), (.084, .12), (.060, .12)], M.titanium("turned"), k, sides=64)
    S.many("knurl", [S.block((.010, .009, .13), (.0925 * math.cos(a), .0925 * math.sin(a), .025), a) for a, *_ in S.around(36, 1)], M.dark_steel(), k)
    S.ringed("key band", .080, .083, -.16, -.12, M.signal_orange(), k, c=.001, sides=64)
    S.ringed("key contact", .030, .062, -.325, -.30, M.brass(), k, c=.004, sides=48)
    return k


def cradle(parent=None, words="HARIHARA SRINIVAS T"):
    """The base the core stands in: a machined saddle on a block, with an engraved plate. The core's middle is at z = 2.02."""
    base = S.empty("cradle", parent=parent)
    grey, black = M.titanium("x"), M.anodized()
    S.box("foot", (2.9, 1.5, .10), black, base, (0, 0, .05), .02, .12)
    S.box("block", (2.5, 1.12, .22), grey, base, (0, 0, .21), .022, .07)
    S.box("groove", (2.52, 1.14, .018), M.signal_orange(), base, (0, 0, .145), .002, .07)
    r = R + .012
    saddle = [(1.06 - .02 * 0, -2.02 + .31)] + [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(math.radians(-41), math.radians(-139), 40)] + [(-1.06, -2.02 + .31)]
    saddle = [(-1.22, -1.71), (1.22, -1.71)] + [(1.26, -1.06)] + [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(math.radians(-40), math.radians(-140), 48)] + [(-1.26, -1.06)]
    for y, thick in ((.17, .10), (-.13, .10)):
        cheek = S.plate("saddle", saddle, thick, grey, base, (0, y, 2.02), .012)
        cheek.rotation_euler = (math.pi / 2, 0, 0)
    middle = S.plate("saddle core", [(x * .97, y - .03) for x, y in saddle], .24, black, base, (0, .02, 2.02), .01)
    middle.rotation_euler = (math.pi / 2, 0, 0)
    for x in (-1.12, 1.12):
        for z in (.40, .86):
            S.screws("saddle screws", [(0, 0, 0)], .034, M.steel(), M.void(), S.turn(S.empty("s", (x, -.182, z), base), (0, -1, 0)))
    for x in (-1.33, 1.33):
        for y in (-.62, .62):
            S.screws("foot screws", [(x, y, .10)], .04, M.steel(), M.void(), base)
    if words:
        sign(words, 1.62, .25, base, (0, -.60, .235), .105)
    return base


def sign(words, w, h, parent, at, size, tilt=0.0, metal=None, style="strong", track=.09):
    """An engraved identification plate, facing the front."""
    holder = S.empty("sign", at, parent)
    holder.rotation_euler = (math.pi / 2 - tilt, 0, 0)
    S.plate("sign", S.rounded(w, h, .03), .03, metal or M.platinum("x"), holder, bevel=.006)
    S.letters(words, size, M.void(), holder, (0, -size * .36, .0155), style, .002, track)
    S.screws("sign screws", [(x, 0, .014) for x in (-w / 2 + .06, w / 2 - .06)], .017, M.steel(), M.void(), holder)
    return holder

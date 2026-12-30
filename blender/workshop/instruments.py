"""Dials, switches, lamps and mechanical displays. Each one is built in x and y and faces +z."""
import math

import materials as M
import shapes as S


def face(parent=None, at=(0, 0, 0), tilt=0.0, turn=0.0):
    """A holder whose +z looks at the front of the bench, leaning back by `tilt` degrees."""
    holder = S.empty("face", at, parent)
    holder.rotation_mode = "ZXY"
    holder.rotation_euler = (math.radians(90 - tilt), 0, math.radians(turn))
    return holder


class Flaps:
    """A display made of square drums, one for each character. Every drum has a letter on each of its four sides and turns a quarter at a time."""

    def __init__(self, words, size, parent, at=(0, 0, 0), colors=None, name="flaps"):
        self.long, self.drums = max(map(len, words)), []
        base, step = S.empty(name, at, parent), size * .74
        w, h = step * self.long, size
        black = M.anodized()
        S.annulus("frame", S.rounded(w + size * .56, h + size * .62, size * .14), S.rounded(w + size * .02, h * .96, size * .03), size * .30, black, base, (0, 0, h * .42), size * .03)
        S.annulus("frame line", S.rounded(w + size * .14, h * 1.08, size * .05), S.rounded(w + size * .06, h * 1.0, size * .04), size * .03, M.titanium(), base, (0, 0, h * .575), size * .008)
        S.screws("frame screws", [(x * (w + size * .30) / 2, y * (h + size * .32) / 2, h * .57) for x in (-1, 1) for y in (-1, 1)], size * .06, M.steel(), M.void(), base)
        colors = colors or [M.plain("#ECEBE6", .55)] * len(words)
        for i in range(self.long):
            drum = S.empty("drum", ((i - (self.long - 1) / 2) * step, 0, 0), base)
            S.box("drum body", (step * .95, h * .94, h * .94), M.plain("#15171A", .5, grain=.1), drum, bevel=size * .03)
            for k, word in enumerate(words):
                c = word.center(self.long)[i]
                if c != " ":
                    side = S.empty("side", parent=drum)
                    side.rotation_euler.x = math.tau * k / 4
                    S.letters(c, size * .72, colors[k], side, (0, -size * .255, h * .472), "strong", size * .012)
            self.drums.append(drum)

    def at(self, which, spread=.12):
        """which: 0 shows the first word, 1 the second. In between, the drums follow one another."""
        for i, drum in enumerate(self.drums):
            low = math.floor(which + 1e-9)
            k = min(max(((which - low) * (1 + spread * self.long) - i * spread), 0), 1)
            drum.rotation_euler.x = -math.tau / 4 * (low + k * k * (3 - 2 * k))


def gauge(r, parent, at=(0, 0, 0), words=None, marks=(), warm=.72, sweep=240):
    """A pressure gauge. Returns the needle; point(needle, k) moves it, k from 0 to 1."""
    base = S.empty("gauge", at, parent)
    S.turned("bezel", [(r * .92, 0), (r * 1.08, 0), (r * 1.10, r * .06), (r * 1.10, r * .22), (r * 1.02, r * .30), (r * .94, r * .30), (r * .92, r * .24)], M.titanium("turned"), base, closed=True, sides=96)
    S.rod("dial", r * .94, 0, r * .06, M.plain("#0D0F12", .5), base, sides=96)
    first = math.radians(90 + sweep / 2)
    turn = lambda k: first - math.radians(sweep) * k
    ticks, hot = [], []
    for i in range(41):
        a, long = turn(i / 40), r * (.16 if i % 5 == 0 else .08)
        q = r * .84 - long / 2
        (hot if i / 40 >= warm else ticks).append(S.block((long, r * (.026 if i % 5 == 0 else .014), r * .01), (q * math.cos(a), q * math.sin(a), r * .066), a))
    S.many("ticks", ticks, M.lamp("ticks", M.PORCELAIN, .85), base)
    if hot:
        S.many("warm ticks", hot, M.lamp("warm ticks", M.ORANGE, 1.1), base)
    if words:
        S.letters(words, r * .17, M.lamp("dial words", M.PORCELAIN, .7), base, (0, -r * .52, r * .066), "monob", r * .01)
    for i, mark in enumerate(marks):
        a = turn(i / (len(marks) - 1))
        S.letters(mark, r * .19, M.lamp("dial marks", M.PORCELAIN, .8), base, (r * .52 * math.cos(a), r * .52 * math.sin(a) - r * .06, r * .066), "monob", r * .01)
    needle = S.empty("needle", (0, 0, r * .12), base)
    S.plate("pointer", [(-r * .16, -r * .03), (r * .74, -r * .010), (r * .74, r * .010), (-r * .16, r * .03)], r * .02, M.signal_orange(), needle, bevel=0)
    S.rod("cap", r * .10, -r * .04, r * .07, M.steel(), needle)
    S.rod("dial glass", r * .93, r * .245, r * .25, M.pane(.94), base, sides=72)
    needle["first"], needle["sweep"] = first, math.radians(sweep)
    return needle


def point(needle, k):
    needle.rotation_euler.z = needle["first"] - needle["sweep"] * k


def toggle(parent, at=(0, 0, 0), size=.2, tip=None):
    """A lever switch. Returns the lever; flip(lever, k) moves it, 0 down and 1 up."""
    base = S.empty("toggle", at, parent)
    S.turned("nut", [(size * .52, 0), (size * .52, size * .14), (size * .46, size * .18), (size * .30, size * .18)], M.titanium("turned"), base, sides=6)
    S.turned("collar", [(size * .32, size * .1), (size * .32, size * .30), (size * .24, size * .36)], M.steel(), base)
    lever = S.empty("lever", (0, 0, size * .28), base)
    S.turned("handle", [(size * .10, 0), (size * .16, size * .9), (size * .19, size * 1.05), (size * .15, size * 1.18), (size * .05, size * 1.22)], M.platinum(), lever, sides=40)
    S.ringed("handle ring", size * .165, size * .20, size * .72, size * .84, tip or M.signal_orange(), lever, c=.002, sides=40)
    flip(lever, 0)
    return lever


def flip(lever, k):
    lever.rotation_euler.x = math.radians(27 - 54 * k)


def button(parent, at=(0, 0, 0), r=.16, color=M.ORANGE, strength=.2):
    """A push button with a lit cap. Returns (cap, lamp)."""
    base = S.empty("button", at, parent)
    S.ringed("collar", r * 1.02, r * 1.32, 0, r * .42, M.titanium("turned"), base, c=r * .06, sides=72)
    cap = S.empty("cap", (0, 0, r * .52), base)
    lit = S.turned("cap light", [(r * .96, -r * .5), (r * .96, r * .02), (r * .86, r * .12), (r * .001, r * .16)], M.lamp("cap light", color, strength), cap, sides=72)
    return cap, lit


def lens_lamp(parent, at=(0, 0, 0), r=.05, color=M.ORANGE, strength=0.0):
    """A pilot lamp in a metal collar."""
    S.ringed("collar", r, r * 1.5, 0, r * .7, M.titanium("turned"), parent, at, c=r * .12, sides=40)
    return S.turned("lamp", [(r * .98, 0), (r * .98, r * .4), (r * .7, r * .9), (r * .001, r * 1.1)], M.lamp("pilot", color, strength), parent, at, sides=40)


def plinth(w, d, h=.22, words=None, parent=None, at=(0, 0, 0), size=None):
    """The base a machine stands on: a dark foot, a brushed body with an orange line, and its engraved name."""
    base = S.empty("plinth", at, parent)
    S.box("foot", (w + .16, d + .16, .06), M.anodized(), base, (0, 0, .03), .012, .10)
    S.box("body", (w, d, h), M.dark_steel("x"), base, (0, 0, .06 + h / 2), .02, .08)
    S.box("line", (w + .008, d + .008, .016), M.signal_orange(), base, (0, 0, .06 + h * .16), .002, .084)
    if words:
        high = size or h * .42
        S.letters(words, high, M.plain("#F1F0EB", .5), face(base, (0, -d / 2 - .001, .06 + h * .58 - high * .34)), style="strong", deep=.006, track=.10)
    S.screws("foot bolts", [(x * (w / 2 + .01), y * (d / 2 + .01), .06) for x in (-1, 1) for y in (-1, 1)], .028, M.steel(), M.void(), base)
    return base


def stage(cut, yaw=12, pitch=9, far=12, look=(0, 0, 1.2), lens=62, shift=(0, 0), stop=.2, focus=None, size=2.8, power=1.0, seed=4, only=None, deep=9):
    """Bench, hall, camera and lamps for one machine. Returns (theme, camera, lamps)."""
    import camera
    import lighting
    from build_workshop import bench, hall
    theme = "light" if "light" in cut else "dark"
    lighting.studio(theme, .15 if theme == "dark" else 0)
    top = bench(theme, deep=deep)
    hall(theme, seed=seed, robots=False)
    eye = camera.Camera(yaw, pitch, far, look, lens, shift, stop, focus)
    lamps = lighting.product(look, size, power, theme)
    for name in ("edge", "low", "rim"):  # they are for the machine. On the bench they would only be a stain
        lighting.spare(lamps[name], top)
    lighting.softbox("bench sheen", (-3.5, 3.0, 4.4), (-1.5, -.5, 0), (9, 1.6), 420 if theme == "dark" else 0, "#F2EEE8", seen=False)
    return theme, eye, lamps

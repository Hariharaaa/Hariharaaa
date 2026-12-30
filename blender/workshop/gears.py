"""Gears that really mesh: same module, teeth that fit into gaps, and turns in the right proportion."""
import math

import materials as M
import shapes as S

TAU = math.tau


def outline(teeth, r, deep=None, inside=False, fine=3):
    """The toothed edge of a gear with pitch radius r. `inside`: teeth point inward, as on a ring gear."""
    module = 2 * r / teeth
    high, low = (deep or 1.0) * module, 1.18 * module
    out = []
    for k in range(teeth):
        for at, h in ((-.27, -low), (-.235, -low * .55), (-.165, high * .35), (-.10, high), (.10, high), (.165, high * .35), (.235, -low * .55), (.27, -low)):
            a = TAU * (k + at) / teeth
            q = r + (-h if inside else h)
            out.append((q * math.cos(a), q * math.sin(a)))
    return out


def gear(teeth, r, thick, material, parent=None, at=(0, 0, 0), hub=.34, spokes=5, rim=.76, hub_material=None, bevel=.004):
    """A spur gear: toothed rim, spokes and a turned hub on a ceramic bearing."""
    holder = S.empty("gear", at, parent)
    edge = outline(teeth, r)
    k = len(edge)
    S.annulus("rim", edge, S.circle(r * rim, k, math.atan2(edge[0][1], edge[0][0])), thick, material, holder, bevel=bevel)
    S.ringed("rim step", r * rim * .985, r * (rim + .07), -thick * .62, thick * .62, material, holder, c=thick * .08, sides=96)
    for a, x, y in S.around(spokes, r * (rim + hub) / 2):
        arm = S.box("spoke", (r * (rim - hub) * 1.12, r * .17, thick * .55), material, holder, (x, y, 0), bevel * 1.2)
        arm.rotation_euler = (0, 0, a)
    S.ringed("hub", r * hub * .52, r * hub, -thick * .75, thick * .75, hub_material or material, holder, c=thick * .1, sides=64)
    S.ringed("bearing", r * hub * .26, r * hub * .50, -thick * .66, thick * .70, M.ceramic(), holder, c=thick * .08, sides=48)
    S.rod("pin", r * hub * .27, -thick * .9, thick * .82, M.steel(), holder, sides=32)
    return holder


def ring_gear(teeth, r, outer, thick, material, parent=None, at=(0, 0, 0)):
    """Teeth on the inside."""
    edge = outline(teeth, r, inside=True)
    return S.annulus("ring gear", S.circle(outer, len(edge), math.atan2(edge[0][1], edge[0][0])), edge, thick, material, parent, at, bevel=.004)


class Planetary:
    """A sun, some planets and a ring round them. The carrier stands still, so everything follows from how many teeth have gone past."""

    def __init__(self, sun, planet, count, r, thick, parent, metals=None, sun_hub=True):
        self.teeth = sun, planet, sun + 2 * planet
        if (sun + self.teeth[2]) % count:
            raise ValueError("the planets can't be spaced evenly with these teeth")
        module = 2 * r / sun
        self.r = r, module * planet / 2, module * self.teeth[2] / 2
        a, b, c = metals or (M.titanium("turned"), M.brass(), M.dark_steel("turned"))
        edge = outline(sun, r)
        self.sun = S.empty("sun", parent=parent)
        S.annulus("sun gear", edge, S.circle(r * .86, len(edge), math.atan2(edge[0][1], edge[0][0])), thick, a, self.sun, bevel=.004)
        self.planets, self.start = [], []
        for angle, x, y in S.around(count, r + self.r[1], TAU / 4):
            wheel = gear(planet, self.r[1], thick * .9, b, parent, (x, y, 0), spokes=5, hub=.40)
            self.planets.append(wheel)
            # a gap has to face the sun's tooth: how far into its pitch the sun's tooth is here, passed on to the planet
            self.start.append(angle + math.pi + math.pi / planet + (angle * sun % TAU) / planet)
        self.ring = S.empty("ring", parent=parent)
        ring_gear(self.teeth[2], self.r[2], self.r[2] + .075, thick, c, self.ring)
        self.lead = TAU / 4 * (1 + sun / self.teeth[2]) + (math.pi / self.teeth[2] if planet % 2 else 0)
        self.at(0)

    def at(self, moved):
        """`moved`: teeth of the sun that have gone past. Whole teeth bring it back to where it began."""
        self.sun.rotation_euler.z = TAU * moved / self.teeth[0]
        for wheel, start in zip(self.planets, self.start):
            wheel.rotation_euler.z = start - TAU * moved / self.teeth[1]
        self.ring.rotation_euler.z = self.lead - TAU * moved / self.teeth[2]


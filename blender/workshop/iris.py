"""A nine-blade iris, built like the one in a camera lens: every blade is an arc on its own pin, and they all turn together."""
import math

import numpy as np

import materials as M
import shapes as S


class Iris:
    def __init__(self, hole, r, parent=None, at=(0, 0, 0), blades=9, thick=.006):
        self.pin, self.hole, self.holders = (r + hole) / 2 + (r - hole) * .30, hole, []
        self.base = S.empty("iris", at, parent)
        metal = M.metal("#59616B", .26, "fine", .06)
        first, last, steps = math.radians(-13), math.radians(152), 44
        step = math.tau / blades
        rise = thick * 2.6 / step  # each blade climbs, so neighbours lie on top of one another without touching
        for k in range(blades):
            pivot = S.empty("blade pivot", (self.pin * math.cos(k * step), self.pin * math.sin(k * step), 0), self.base)
            points = []
            for z in (0, thick):
                for a in np.linspace(first, last, steps):
                    end = min((a - first) / .16, (last - a) / .34, 1)
                    half = (r - hole) / 2 * math.sqrt(max(1 - (1 - max(end, 0)) ** 2, .02))
                    middle = (r + hole) / 2
                    for q in (middle - half, middle + half):
                        points.append((q * math.cos(a) - self.pin, q * math.sin(a), z - a * rise))
            row = steps * 2
            faces = []
            for i in range(steps - 1):
                a, b, c, d = 2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2
                faces += [(d, c, b, a), (row + a, row + b, row + c, row + d), (a, row + a, row + d, d), (b, c, row + c, row + b)]
            faces += [(0, 1, row + 1, row), (row - 2, 2 * row - 2, 2 * row - 1, row - 1)]
            leaf = S.mesh("blade", points, faces, metal, pivot)
            S.rod("pin", thick * 3.2, -.004, thick * 2.6, M.steel(), pivot, sides=24)
            self.holders.append((pivot, k * step))
        self.shut = 2 * math.asin(min((hole * 1.16) / (2 * self.pin), 1))
        self.at(1)

    def at(self, open):
        """0 is shut, 1 is wide open."""
        for pivot, a in self.holders:
            pivot.rotation_euler.z = a + self.shut * (1 - open)

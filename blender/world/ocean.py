"""The sea, a piece of glass with a rippled top, and what floats on it."""
import math
import random

import numpy as np

import materials
import shapes
from materials import rgb
from terrain import R, height, inland, place, smooth, solid


def water(dark):
    material, n, end = materials.blank("sea")
    spot = n("ShaderNodeTexCoord", out=3)
    swell = n("ShaderNodeTexNoise", named={"Vector": n("ShaderNodeMapping", named={"Vector": spot, "Rotation": (0, 0, .45), "Scale": (1, 2.6, 1)}), "Scale": 9.0, "Detail": 6.0, "Roughness": .55})
    chop = n("ShaderNodeTexNoise", named={"Vector": spot, "Scale": 55.0, "Detail": 3.0})
    return materials.finish(material, n, end, (n.math("MULTIPLY_ADD", chop, .16, swell), .34, .022), Base_Color=rgb("#23394C" if dark else "#9DB2C3"), Roughness=.13, Transmission_Weight=.45, IOR=1.33)


def sea(dark, spokes=420, floor=-.268):
    """Closed on every side, so light bends in it. It runs under the land, where nobody sees it."""
    r = R * .985
    top = [(0, 0, 0)] + [(r * q * math.cos(a), r * q * math.sin(a), 0) for q in np.linspace(.04, 1, 24) for a in np.linspace(0, math.tau, spokes, endpoint=False)]
    dry = lambda p: inland(p[0], p[1]) > .12
    faces = [(0, 1 + k, 1 + (k + 1) % spokes) for k in range(spokes)] + [(1 + i * spokes + k, 1 + (i + 1) * spokes + k, 1 + (i + 1) * spokes + (k + 1) % spokes, 1 + i * spokes + (k + 1) % spokes) for i in range(23) for k in range(spokes)]
    faces = [f for f in faces if not all(dry(top[q]) for q in f)]
    m = len(top)
    points = top + [(x, y, floor) for x, y, _ in top]
    edge = 1 + 23 * spokes
    faces += [tuple(q + m for q in f[::-1]) for f in faces]
    faces += [(edge + k, edge + k + m, edge + (k + 1) % spokes + m, edge + (k + 1) % spokes) for k in range(spokes) if not (dry(top[edge + k]) and dry(top[edge + (k + 1) % spokes]))]
    used = sorted({q for f in faces for q in f})
    new = {q: i for i, q in enumerate(used)}
    thing = shapes.mesh("sea", [points[q] for q in used], [tuple(new[q] for q in f) for f in faces], water(dark))
    shapes.sharpen(thing, 50)
    return thing


def foam(dark):
    """A thin pale line where the sea meets the land."""
    runs, run = [], []
    for w in np.linspace(-1.9, 1.9, 900):
        lo, hi = -.6, 1.2
        for _ in range(26):  # where the ground crosses the waterline
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if inland(*place(mid, w)) > 0 else (lo, mid)
        x, y = place(lo + .004, w)
        if math.hypot(x, y) < R * .975 and solid(x, y) > 0:
            run.append((x, y, .0015))
        elif len(run) > 3:
            runs.append(run)
            run = []
    return shapes.tubes("foam", runs + ([run] if len(run) > 3 else []), .0036, materials.lamp("foam", "#DCE6F2", .42 if dark else .7), 5)


def boats(dark, count=13, seed=5):
    dice, hull = random.Random(seed), materials.principled("hull", Base_Color=rgb("#D8DADF" if dark else "#FFFFFF"), Roughness=.4)
    spots = []
    while len(spots) < count:
        x, y = place(dice.uniform(.1, .9), dice.uniform(-1.5, .1))
        if -.55 < inland(x, y) < -.06 and math.hypot(x, y) < 1.75:
            spots.append((x, y, dice.uniform(0, math.tau), dice.uniform(.7, 1.3)))
    for x, y, a, k in spots:
        points = [(-.018, -.006, .010), (.012, -.006, .010), (.022, 0, .012), (.012, .006, .010), (-.018, .006, .010), (-.014, -.004, -.004), (.010, -.004, -.004), (.017, 0, -.004), (.010, .004, -.004), (-.014, .004, -.004)]
        boat = shapes.mesh("boat", points, [(0, 1, 2, 3, 4), (5, 9, 8, 7, 6)] + [(i, 5 + i, 5 + (i + 1) % 5, (i + 1) % 5) for i in range(5)], hull, smooth=False)
        cabin = shapes.box("cabin", (.012, .007, .010), hull, (-.005, 0, .014), 0)
        cabin.parent = boat
        boat.location, boat.rotation_euler, boat.scale = (x, y, 0), (0, 0, a), (k, k, k)

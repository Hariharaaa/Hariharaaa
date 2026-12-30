"""The land: a coast, a plain for the city, and mountains worn down by the water that runs off them.

The mountains aren't sculpted. The ground is pushed up, and at every step each point is cut by the stream that crosses it, which grows with
the area that drains into it. That is where the branching valleys come from. On the left the land is still bare grid: Yonder's idea, that ground is worked out, not stored.
"""
import math
import random
from functools import lru_cache

import numpy as np
from mathutils import Vector, noise

import materials
import shapes
from materials import rgb

R = 2.0  # radius of the world
SEAWARD, ALONG = (.9, -.436), (.436, .9)  # the coast runs from the front left to the back right
SIDE = 360
GRID = np.linspace(-R, R, SIDE)
TREE = [(0, .003), (.006, .003), (.0061, .0095), (.016, .0055), (.0161, .0075), (.026, .003), (.034, .0002)]


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def place(s, w):
    """From coast terms (s out to sea, w along the shore) to x, y."""
    return s * SEAWARD[0] + w * ALONG[0], s * SEAWARD[1] + w * ALONG[1]


def shore(w):
    """How far out the land reaches, for each point along the coast. One headland, for the lighthouse, and a harbour."""
    return .15 + .07 * np.sin(w * 3.1 + .4) + .035 * np.sin(w * 7.7) + .018 * np.sin(w * 17 + 2) + .40 * np.exp(-((w - .30) / .105) ** 2) - .13 * np.exp(-((w + .98) / .13) ** 2)


def inland(x, y):
    return shore(x * ALONG[0] + y * ALONG[1]) - (x * SEAWARD[0] + y * SEAWARD[1])


@lru_cache
def ground():
    """Heights on a square grid, rows along y."""
    x, y = np.meshgrid(GRID, GRID)
    w, land, r = x * ALONG[0] + y * ALONG[1], inland(x, y), np.hypot(x, y)
    rough = np.array([[noise.fractal((a * 1.7, b * 1.7, 3.3), 1.0, 2.0, 5) for a in GRID] for b in GRID])
    lift = smooth(.34, 1.45, land + .22 * rough) ** 1.15 * (.07 + .93 * smooth(-.75, .55, w + .25 * rough)) * (.30 + .70 * smooth(2.05, 1.25, r))
    lift *= 1 + .5 * rough
    z = np.maximum(land, 0) * .10 + .004 * rough + np.random.default_rng(4).random(x.shape) * .002
    fixed = (land < .03) | (lift < .004)
    dx, k = GRID[1] - GRID[0], np.arange(SIDE * SIDE).reshape(SIDE, SIDE)
    around = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 2 ** .5), (1, -1, 2 ** .5), (-1, 1, 2 ** .5), (-1, -1, 2 ** .5)]
    for step in range(26):
        steepest, to, far = np.zeros_like(z), k.copy(), np.ones_like(z)
        for a, b, d in around:
            near = np.roll(z, (-a, -b), (0, 1))
            if a:
                near[-1 if a > 0 else 0] = 9
            if b:
                near[:, -1 if b > 0 else 0] = 9
            fall = (z - near) / d
            better = fall > steepest
            steepest[better], to[better], far[better] = fall[better], np.roll(k, (-a, -b), (0, 1))[better], d
        order = np.argsort(z.ravel())
        down, area = to.ravel().tolist(), [1.0] * z.size
        for i in order[::-1].tolist():
            if down[i] != i:
                area[down[i]] += area[i]
        cut = (.050 * np.power(np.array(area), .47) / far.ravel()).tolist()
        flat, up, still = (z + lift * .07 * (~fixed)).ravel().tolist(), None, fixed.ravel().tolist()
        for i in order.tolist():  # from the sea up, so each point knows how low its stream already is
            j = down[i]
            if j != i and not still[i] and flat[i] > flat[j]:
                flat[i] = (flat[i] + cut[i] * flat[j]) / (1 + cut[i])
        z = np.array(flat).reshape(z.shape)
        z = z * .90 + .10 * (np.roll(z, 1, 0) + np.roll(z, -1, 0) + np.roll(z, 1, 1) + np.roll(z, -1, 1)) / 4 if step < 24 else z
    high = np.where(land > .3, z, 0).max()
    z = np.where(lift > .004, z * (.86 / high), z)
    plain = np.clip(land, 0, 1) * .05 + .012 * smooth(0, .05, land)
    z = np.maximum(plain, z * smooth(.30, .75, land))
    bed = np.maximum(land * .42, -.24) + .02 * rough
    return np.where(land > 0, z, np.minimum(bed, -.004))


def height(x, y):
    """The ground at one point or at many."""
    z, at = ground(), lambda v: np.clip((np.asarray(v, float) + R) / (2 * R) * (SIDE - 1), 0, SIDE - 1.001)
    i, j = at(x), at(y)
    a, b = i.astype(int), j.astype(int)
    f, g = i - a, j - b
    return (z[b, a] * (1 - f) + z[b, a + 1] * f) * (1 - g) + (z[b + 1, a] * (1 - f) + z[b + 1, a + 1] * f) * g


def solid(x, y):
    """Above 0 where the land has been worked out, below where it is still a grid."""
    return x + 1.16 + .10 * np.sin(y * 5.3) + .05 * np.sin(y * 13 + 1) + .55 * smooth(-.05, -.6, y)


def rock(dark):
    material, n, end = materials.blank("land")
    spot = n("ShaderNodeTexCoord", out=3)
    high = n("ShaderNodeSeparateXYZ", spot, out=2)
    flat = n("ShaderNodeSeparateXYZ", n("ShaderNodeNewGeometry", out=1), out=2)
    fine = n("ShaderNodeTexNoise", named={"Vector": spot, "Scale": 42.0, "Detail": 9.0, "Roughness": .68})
    broad = n("ShaderNodeTexNoise", named={"Vector": spot, "Scale": 5.0, "Detail": 5.0})
    level = n.math("ADD", high, n.math("ADD", n.math("MULTIPLY_ADD", fine, .16, -.08), n.math("MULTIPLY_ADD", broad, .16, -.08)))
    base = n.ramp(level, (.0, rgb("#5C5B57" if dark else "#B9B7B1")), (.03, rgb("#33382F" if dark else "#8D9188")), (.20, rgb("#3C3E3A" if dark else "#96988F")), (.36, rgb("#55565A" if dark else "#A3A4A8")), (.60, rgb("#7B7D83" if dark else "#B9BABF")))
    steep = n("ShaderNodeMapRange", named={"Value": flat, "From Min": .45, "From Max": .80}, interpolation_type="SMOOTHSTEP")
    bare = n("ShaderNodeMix", named={0: steep, 6: rgb("#3A3B40" if dark else "#8B8C92"), 7: base}, out=2, data_type="RGBA")
    snow = n.math("MULTIPLY", n("ShaderNodeMapRange", named={"Value": level, "From Min": .40, "From Max": .56}, interpolation_type="SMOOTHSTEP"), n("ShaderNodeMapRange", named={"Value": flat, "From Min": .40, "From Max": .68}, interpolation_type="SMOOTHSTEP"))
    color = n("ShaderNodeMix", named={0: snow, 6: bare, 7: rgb("#E9EDF4")}, out=2, data_type="RGBA")
    return materials.finish(material, n, end, (fine, .55, .012), Base_Color=color, Roughness=n.math("MULTIPLY_ADD", snow, -.28, .86))


def land(dark, rings=300, spokes=900, floor=-.27):
    """The worked-out part, as a round block with a cut edge."""
    points, faces, keep = [], [], {}
    for i in range(rings + 1):
        r = R * .985 * i / rings
        a = np.linspace(0, math.tau, spokes, endpoint=False)
        x, y = r * np.cos(a), r * np.sin(a)
        points += zip(x, y, height(x, y))
    p = np.array(points)
    here = solid(p[:, 0], p[:, 1])
    at = lambda i, k: i * spokes + k % spokes
    for i in range(rings):
        for k in range(spokes):
            quad = (at(i, k), at(i + 1, k), at(i + 1, k + 1), at(i, k + 1))
            if min(here[q] for q in quad) > 0:
                faces.append(quad)
    edges = {}
    for f in faces:
        for a, b in zip(f, f[1:] + f[:1]):
            edges[(a, b)] = (b, a) not in edges and edges.get((a, b), True)
            if (b, a) in edges:
                edges[(a, b)] = edges[(b, a)] = False
    below = {}
    for a, b in [e for e, open_ in edges.items() if open_]:  # a wall down from every open edge, so the land is a solid piece
        for q in (a, b):
            if q not in below:
                below[q] = len(points)
                points.append((points[q][0], points[q][1], floor))
        faces.append((b, a, below[a], below[b]))
    used = sorted({q for f in faces for q in f})
    new = {q: i for i, q in enumerate(used)}
    thing = shapes.mesh("land", [points[q] for q in used], [tuple(new[q] for q in f) for f in faces], rock(dark))
    shapes.sharpen(thing, 65)
    return thing


def wires(dark, step=.085, fine=160, thick=.0016):
    """The part that is still numbers: the same heights, as lines."""
    line = materials.lamp("grid", "#C9D2E0", .55) if dark else materials.matte("grid", "#4A4D55", .5)
    runs, t = [], np.linspace(-R, R, fine * 2)
    for across in (False, True):
        for k in np.arange(-R, R + .01, step):
            x, y = (t, np.full_like(t, k)) if across else (np.full_like(t, k), t)
            z, here = height(x, y), (solid(x, y) < .012) & (np.hypot(x, y) < R * .975)
            run = []
            for p in range(len(t)):
                if here[p]:
                    run.append((x[p], y[p], max(z[p], 0) + .001))
                if (not here[p] or p == len(t) - 1) and run:
                    if len(run) > 2:
                        runs.append(run)
                    run = []
    return shapes.tubes("grid", runs, thick, line, 5)


def trees(dark, count=5200, seed=8):
    """Woods on the lower slopes, thinning out as the ground gets steep or high."""
    dice, spots, sizes = random.Random(seed), [], []
    while count:
        count -= 1
        x, y = dice.uniform(-R, R), dice.uniform(-R, R)
        z, e = float(height(x, y)), .015
        slope = math.hypot(height(x + e, y) - z, height(x, y + e) - z) / e
        wood = noise.noise((x * 2.6, y * 2.6, 9)) + .12
        if math.hypot(x, y) < R * .95 and inland(x, y) > .58 and solid(x, y) > .05 and .02 < z < .40 + .1 * wood and slope < 1.3 and wood > dice.random() * .35:
            spots.append((x, y, z - .002))
            sizes.append(dice.uniform(.6, 1.25))
    tree = shapes.turned("tree", TREE, materials.matte("tree", "#23291F" if dark else "#6B7365", .9), (0, 0, -90), sides=7)
    return shapes.copies("tree", tree, spots, sizes)
